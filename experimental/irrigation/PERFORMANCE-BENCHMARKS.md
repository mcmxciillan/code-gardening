# Irrigation Runtime Performance Laws, Benchmarks & Primary-Source Reference

Disclosed performance engineering reference for [`SKILL.md`](SKILL.md).

---

## 1. Primary Sources & Hard Empirical Thresholds

1. **Systems Performance & The USE Method**: Brendan Gregg (*Systems Performance: Enterprise and the Cloud*, 2nd Ed.; `brendangregg.com/usemethod.html`): inspect **Utilization, Saturation, and Errors** and profile actual hot paths (Flame Graphs / query traces) before changing code; guided by **Amdahl's Law** ($S_{\text{total}} = \frac{1}{(1 - p) + p/s}$), speeding up a function responsible for 2% of runtime yields at most a 1.02x improvement.
2. **Google Core Web Vitals (p75 Field & Lab Thresholds)** (`web.dev/articles/vitals`):
   - **LCP (Largest Contentful Paint)**: Good $\le 2.5\text{s}$ | Needs Improvement $2.5\text{s}–4.0\text{s}$ | Poor $> 4.0\text{s}$.
   - **INP (Interaction to Next Paint — replaced FID in March 2024)**: Good $\le 200\text{ms}$ | Needs Improvement $200\text{ms}–500\text{ms}$ | Poor $> 500\text{ms}$.
   - **CLS (Cumulative Layout Shift)**: Good $\le 0.1$ | Needs Improvement $0.1–0.25$ | Poor $> 0.25$.
3. **PostgreSQL Query Execution & Buffer Physics** (`postgresql.org/docs/current/sql-explain.html`) & **Markus Winand (*Use The Index, Luke*, `use-the-index-luke.com`)**:
   - Plain `EXPLAIN` shows planner *estimates* only; `EXPLAIN (ANALYZE, BUFFERS)` records true execution time, loop multipliers, `shared hit` (RAM buffer cache) vs. `shared read` (disk/OS I/O), `Rows Removed by Filter`, and ` external merge Disk` sort spills.
   - `OFFSET N` pagination forces the database engine to fetch and discard $N$ index/heap rows ($O(N)$ degradation), whereas **Keyset Pagination** seeks directly into B-Tree leaf pages in $O(\log N)$ time.

---

## 2. The 6 Laws of High-Throughput Code Irrigation

### Law 1: Measure Warmed Distributions (`p50` / `p95` + Operation Counts), Never Single Cold Runs
Single `time` invocations suffer from JIT compilation, cold connection pools, and OS scheduler noise:
- Discard `1–3` warmup iterations, then execute `N >= 15` timed iterations on a representative dataset (`>= 100` rows) and report **median (`p50`)**, **`p95`**, **SQL/HTTP call count**, and **bytes/allocations**.
- **Anti-Complexity Revert Rule**: If an optimization adds code complexity without delivering a clear, reproducible improvement ($\ge 15\%$ latency/memory drop or strict big-$O$ reduction), **delete it and keep the simpler code**.

### Law 2: Enforce $O(1)$ Query Count Invariance (Zero N+1 Loops)
Rendering or processing $K$ entities must execute a **constant** number of database/RPC round-trips regardless of whether $K = 5$ or $K = 500$:
- **Forbidden**: `for (const order of orders) { order.items = await itemRepo.findByOrder(order.id); }` (`1 + K` queries).
- **Enforced**: Batch-load in **1 Pillar 7 Composite Projection** (`WHERE order_id = ANY($1)` / single `JOIN` / `json_agg`) and group in memory in $O(K)$ time using a `Map<OrderId, Item[]>`.
- **CI-Safe Regression Anchor**: Assert query-count invariance in unit/integration tests (wrap the test DB client with a query counter, run with `K=3` and `K=20`, and assert `queryCount === 2` for both—`0%` CI timing flakiness!).

### Law 3: Order Composite B-Tree Indexes by `Equality -> Sort/Range -> Covering INCLUDE`
A composite index `(created_at, tenant_id)` cannot efficiently satisfy `WHERE tenant_id = $1 AND status = 'open' ORDER BY created_at DESC`:
- **Column Order Rule (Markus Winand)**:
  1. **Exact Equality columns first** (`tenant_id`, `status`) — narrows the B-Tree search to a contiguous slice.
  2. **ORDER BY or single Range column next** (`created_at DESC, id DESC`) — delivers rows pre-sorted with zero in-memory/disk sort step!
  3. **Covering payload columns via `INCLUDE (...)`** (when hot list projections read 2–3 extra scalar fields, unlocking **Index-Only Scans** with `Heap Fetches: 0`).
- **Foreign Key Index Rule**: Relational engines (including PostgreSQL and SQLite) do **not** automatically index foreign-key columns; unindexed child FKs turn parent `DELETE` cascades and `JOIN`s into full sequential table scans.

### Law 4: Eliminate Serial Async Waterfalls With Bounded Concurrency
When operations `A`, `B`, and `C` do not depend on each other's outputs, sequential `await` sums their latencies ($T_A + T_B + T_C$) instead of taking $\max(T_A, T_B, T_C)$:
- Group independent reads via `Promise.all([a(), b(), c()])` / `asyncio.gather()`.
- For large fan-out arrays ($100+$ external HTTP or DB calls), bound concurrency with a small semaphore/worker pool (e.g., concurrency `5–10`) so parallelization never exhausts downstream connection pools or triggers rate-limit `429` cascades.

### Law 5: Replace $O(N^2)$ In-Memory Scans With $O(N)$ Hash Indexing & Streaming
- Pre-index lookup arrays once (`const byId = new Map(items.map(i => [i.id, i]))`) before joining or filtering collections ($1,000 \times 1,000 = 1,000,000$ comparisons drops to $2,000$ hash operations).
- Stream large exports, CSV/NDJSON parses, and file uploads iteratively (generators / Node ` Readable` / Web `ReadableStream`) rather than buffering entire multi-hundred-MB payloads into heap strings.

### Law 6: Keep the UI Main Thread Under `50ms` Tasks & Hero Resources Waterfall-Free
- **LCP (`<= 2.5s`)**: Initiate data + hero media loading at route entry (SSR / parallel route loader), set `fetchpriority="high"` (and never `loading="lazy"`) on the single above-the-fold LCP image, and avoid client-render → `useEffect` fetch → child-mount → second `useEffect` fetch cascades.
- **INP (`<= 200ms`)**: Keep synchronous click/input handlers `< 50ms`; decouple optimistic feedback from heavy filtering/chart recalculations (`useDeferredValue` / `startTransition` / web workers) and virtualize or apply `content-visibility: auto` to lists exceeding `~100` complex rows.
- **CLS (`<= 0.1`)**: Reserve explicit `width`/`height` or `aspect-ratio` boxes for images, embeds, banners, and loading skeletons so asynchronous arrivals shift `0` pixels.
