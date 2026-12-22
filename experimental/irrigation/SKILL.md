---
name: irrigation
description: >-
  Evidence-driven runtime performance profiling, N+1 query and async waterfall
  elimination, composite index and keyset pagination tuning, Core Web Vitals
  optimization, and Before/After statistical benchmarking. Use when fixing slow
  endpoints, queries, UI interactions, memory bottlenecks, or running /irrigation.
---

# Irrigation (`/irrigation`) — *Experimental*

Unclog runtime bottlenecks, eliminate database N+1 loops and serial async waterfalls, and route data cleanly through high-throughput projections—backed by **measured Before vs. After benchmark numbers**. While `/bonsai` trims *static source lines and bundle weight*, `/irrigation` optimizes **runtime latency (`p50`/`p95`), query counts, memory pressure, and Core Web Vitals (`LCP`, `INP`, `CLS`)**, forbidding speculative "optimizations" that lack an empirical baseline measurement.

Read [`PERFORMANCE-BENCHMARKS.md`](PERFORMANCE-BENCHMARKS.md) for the **6 Irrigation Performance Laws**, PostgreSQL/SQLite `EXPLAIN` & composite index rules, Google Core Web Vitals thresholds, and statistical benchmark harnesses. Reference [`../../skills/greenfield-architecture/PILLARS.md`](../../skills/greenfield-architecture/PILLARS.md) (**Pillar 7: Projections & Caching**) and [`../../skills/greenfield-architecture/DASHBOARD-STYLE.md`](../../skills/greenfield-architecture/DASHBOARD-STYLE.md) for visual reporting.

```mermaid
graph TD
    Measure["Phase 1: Capture Deterministic Baseline Benchmark (Latency, Query Count, Memory / CWV)"] --> Profile["Phase 2: Bottleneck Diagnosis (N+1, EXPLAIN BUFFERS, Waterfalls, Main-Thread / Heap)"]
    Profile --> Optimize["Phase 3: Deep-Seam Optimization (Batch Projections, Indexes, Parallel I/O, Keyset Cursors)"]
    Optimize --> Anchor["Phase 4: Re-Run Identical Benchmark + Lock O(1) Query / Budget Anchor Test"]
    Anchor --> Dash["Phase 5: Render & Auto-Open irrigation-dashboard.html"]
```

---

## Phase 1: Baseline Measurement First (Zero Blind Optimization)

Never edit code on a hunch before recording a reproducible baseline on identical hardware and dataset size:
1. **Build or Run a Deterministic Repro Benchmark**:
   - Seed a realistic dataset size (e.g., `50–500` parent records with child relations—never test list performance on a 2-row toy fixture where $O(N^2)$ and $O(1)$ look identical!).
   - Run a warmup pass first, then record **multi-sample distributions** (`>= 10–30` iterations):
     - **Backend / CLI / Data Pipelines**: `p50` (median) and `p95` wall-clock latency (`ms`), **exact SQL/RPC call count per request**, rows scanned (`EXPLAIN (ANALYZE, BUFFERS)` / `EXPLAIN QUERY PLAN`), and peak heap/RSS allocation delta (`MB`).
     - **Web / UI Surfaces**: Network waterfall depth, bundle/payload bytes transferred, **LCP** (`<= 2.5s`), **INP** (`<= 200ms`), and **CLS** (`<= 0.1`), plus React/DOM re-render or long-task (`>50ms`) counts.

---

## Phase 2: Bottleneck Diagnosis Across the 5 Channels

Locate the dominant bottleneck (Amdahl's Law—always attack the largest contributor to total wall-clock time first) using [`PERFORMANCE-BENCHMARKS.md`](PERFORMANCE-BENCHMARKS.md):

1. **Channel 1 — Database N+1 Loops & Over-Fetching (Pillar 7)**:
   - Queries executed inside `for` / `.map()` loops or per-row GraphQL/ORM resolvers; `SELECT *` pulling multi-megabyte JSON/text blobs when a list view needs 4 scalar columns; `OFFSET 10000` pagination scanning and discarding prefix rows.
2. **Channel 2 — Missing / Misordered Indexes & Query Plans**:
   - Inspect `EXPLAIN (ANALYZE, BUFFERS)` (`PostgreSQL`) or `EXPLAIN QUERY PLAN` (`SQLite`) for sequential table scans with high `Rows Removed by Filter`, unindexed foreign keys, external disk sorts, or composite indexes whose column order puts range predicates ahead of equality predicates.
3. **Channel 3 — Serial Async Waterfalls (Server & Client)**:
   - Independent `await fetchA(); await fetchB(); await fetchC();` chains running sequentially instead of concurrently (`Promise.all` / `asyncio.gather` / `errgroup`), or client components waiting to mount before fetching data the server route already knew needed loading.
4. **Channel 4 — Algorithmic Complexity & Memory Churn ($O(N^2) \rightarrow O(N)$)**:
   - Nested `.find()` / `.includes()` inside outer array loops (replace with `Map` / `Set` pre-indexing), repeated regex/JSON parsing inside tight loops, or buffering entire large files/streams in RAM instead of streaming chunks.
5. **Channel 5 — UI Main-Thread Blocking & Core Web Vitals**:
   - Unvirtualized `1,000+` row DOM tables (`content-visibility: auto` or windowing), hero LCP images lacking `fetchpriority="high"` or blocked behind client JS bundles, synchronous `>50ms` event handlers degrading **INP**, or unsized media causing **CLS** jumps.

---

## Phase 3: Deep-Seam Optimization Execution

Apply optimizations cleanly inside **Pillar 7 Projections**, **Pillar 2 Repositories**, and **Pillar 5 Headless State Models** (preserving behavior and readability):
1. Collapse N+1 query loops into a single composite JOIN, `WHERE id = ANY($1)` batch projection, or DataLoader inside the Repository.
2. Add targeted composite/covering indexes (using `CREATE INDEX CONCURRENTLY` for live production PostgreSQL migrations; cross-reference `/graft`) and convert deep `OFFSET` lists to **Keyset Cursor Pagination** (`WHERE (created_at, id) < ($1, $2) ORDER BY created_at DESC, id DESC LIMIT $3`).
3. Parallelize independent I/O calls with bounded concurrency and add explicit cache/memoization boundaries with deterministic invalidation keys where read-to-write ratios justify caching.
4. Replace $O(N^2)$ nested scans with $O(N)$ `Map`/`Set` lookups—and **revert any micro-change whose re-measured benchmark shows `<15%` improvement without a strict big-$O$ query/complexity reduction** (never trade code clarity for noise-level gains!).

---

## Phase 4: Identical Re-Benchmark & Regression Anchor

1. **Re-Run the Exact Phase 1 Benchmark Harness**:
   - Measure `After` `p50`, `p95`, query count, buffer reads, and memory/CWV under the **exact same dataset and iteration count** to calculate true speedup (`e.g., 420ms -> 18ms p95, 23.3x faster; 52 queries -> 2 queries`).
2. **Lock an $O(1)$ Query-Count / Complexity Anchor Test**:
   - Because raw millisecond assertions flake on shared CI runners, write a deterministic **structural performance anchor test** (e.g., seeding `5` items vs. `25` items and asserting total SQL queries executed `== 2` in both runs, or asserting `EXPLAIN QUERY PLAN` uses `USING INDEX` rather than `SCAN TABLE`) alongside `100% GREEN` functional regression tests.

---

## Phase 5: Visual HTML Irrigation Dashboard (`irrigation-dashboard.html`)

Set `PROJECT_NAME` (`basename "$(git rev-parse --show-toplevel 2>/dev/null || pwd)"`) and `OUT_DIR="$HOME/private/tmp/${PROJECT_NAME}"`.

Compile `${OUT_DIR}/irrigation-dashboard.html` following [`../../skills/greenfield-architecture/DASHBOARD-STYLE.md`](../../skills/greenfield-architecture/DASHBOARD-STYLE.md):
1. **Executive Speedup Scorecard**: `Before -> After` `p50` & `p95` latency (`ms` & speedup multiplier), `Before -> After` SQL/network call count per operation, memory/payload reduction, and `100% GREEN` functional & $O(1)$ query-anchor tests.
2. **Waterfall vs. Parallel Flow Diagram (`<pre class="mermaid">`)**: Visual comparison of the prior bottlenecked flow (`1 + N` sequential calls / full scan) vs. the irrigated parallel/batched flow.
3. **Measured Bottleneck Cards**: Plain-English cards (*Why was it slow?*, *What changed?*, *Exact Before vs. After benchmark table & `EXPLAIN` plan proof*).

```bash
open "${OUT_DIR}/irrigation-dashboard.html" 2>/dev/null || xdg-open "${OUT_DIR}/irrigation-dashboard.html" 2>/dev/null || true
```
