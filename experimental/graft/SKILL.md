---
name: graft
description: >-
  Zero-downtime database schema migrations, chunked keyset data backfills, API
  contract versioning, and breaking framework or ORM upgrades using the
  Expand-DualWrite-Verify-Contract pattern. Use when altering production tables,
  migrating data, versioning APIs, swapping ORMs/vendors, or running /graft.
---

# Graft (`/graft`) — *Experimental*

Join new schemas, data models, API contracts, or major framework versions onto a living system without severing active traffic or locking production tables. Like botanical grafting—where vascular flow through the existing rootstock continues uninterrupted until the new scion union is verified healthy—`/graft` forbids single-step destructive renames/drops and enforces a 4-stage **Expand → Dual-Write & Backfill → Parity Check → Contract** pipeline.

Read [`MIGRATION-LAWS.md`](MIGRATION-LAWS.md) for the **6 Zero-Downtime Migration Laws**, database lock-physics tables (PostgreSQL, MySQL, SQLite), chunked keyset backfill patterns, and primary-source citations. Reference [`../../skills/greenfield-architecture/PILLARS.md`](../../skills/greenfield-architecture/PILLARS.md) for **8-Pillar** repository/gateway boundaries and [`../../skills/greenfield-architecture/DASHBOARD-STYLE.md`](../../skills/greenfield-architecture/DASHBOARD-STYLE.md) for HTML dashboard formatting.

```mermaid
graph TD
    Audit["Phase 1: Blast-Radius, Lock-Hazard & Rolling-Deploy Audit"] --> Plan["Phase 2: 4-Stage Graft Plan & Pause Gate"]
    Plan --> Expand["Phase 3A: Stage 1 — Expand (Additive DDL + lock_timeout)"]
    Expand --> Backfill["Phase 3B: Stage 2 — Dual-Write & Chunked Keyset Backfill"]
    Backfill --> Parity["Phase 3C: Stage 3 — Dark-Read Parity Proof & Read Cutover"]
    Parity --> Contract["Phase 4: Stage 4 — Deferred Contract Script + Rollback Rehearsal"]
    Contract --> Dash["Phase 5: Render & Auto-Open graft-dashboard.html"]
```

---

## Phase 1: Vascular Blast-Radius & Lock-Hazard Audit

1. **Inventory Live Consumers & Persistence Topology**:
   - Inspect database engine & version (`PostgreSQL`, `MySQL`, `SQLite`, etc.), migration tooling (`Prisma`, `Drizzle`, `Alembic`, `Flyway`, `golang-migrate`, raw SQL), ORM/Repository seams (Pillar 2), and external API/webhook/queue consumers (Pillar 3).
   - If `GLOSSARY.md` or `docs/specs/` exist, preserve canonical domain entity names in all target columns, types, and DTOs.
   - Identify **Rolling-Deploy Exposure**: during a rolling deploy or background worker drain, release `N` (old code) and release `N+1` (new code) execute against the **exact same database state simultaneously**.
2. **Flag Destructive or Table-Locking Anti-Patterns**:
   - Check candidate changes against the **DDL Lock-Hazard Matrix** in [`MIGRATION-LAWS.md`](MIGRATION-LAWS.md):
     - Direct `RENAME COLUMN`, `DROP COLUMN`, `DROP TABLE`, or narrowing `ALTER COLUMN TYPE` while `N` code still reads/writes the old symbol.
     - Unbounded DDL without `SET LOCAL lock_timeout` (where a pending `ACCESS EXCLUSIVE` lock queues behind one slow `SELECT` and freezes the entire connection pool).
     - Blocking index creation (`CREATE INDEX` instead of `CREATE INDEX CONCURRENTLY`), validated `FOREIGN KEY` / `CHECK` additions without `NOT VALID`, direct `SET NOT NULL` scans without pre-validated `CHECK (...) NOT VALID` (PostgreSQL 12+), or volatile column defaults triggering full-table rewrites.

---

## Phase 2: 4-Stage Graft Blueprint & Human Pause Gate

Before mutating migration histories or production repositories:
1. Write `${OUT_DIR}/graft-plan.md` (`OUT_DIR="$HOME/private/tmp/$(basename "$(git rev-parse --show-toplevel 2>/dev/null || pwd)")"`) specifying:
   - **Stage 1 (Expand — Safe While `N` Runs)**: Additive nullable columns, new tables, non-blocking indexes, or v2 adapter fields behind Pillar 2/3 seams.
   - **Stage 2 (Dual-Write & Idempotent Keyset Backfill)**: Repository/Gateway writes both old and new representations atomically; historical rows backfill in bounded keyset batches (`WHERE id > :cursor ORDER BY id LIMIT :batch`).
   - **Stage 3 (Dark-Read Parity & Read Cutover)**: Assert `0` mismatches between old and new projections, switch primary reads to the new representation, and keep backward-compatible writes alive until `N` instances drain.
   - **Stage 4 (Contract — Separate Release Artifact)**: Deferred migration/PR removing legacy writes, dropping obsolete columns/constraints, or retiring v1 adapters **only after** Stage 3 is verified in production.
   - **Instant Rollback Procedure**: Exact non-destructive revert path at every stage prior to Stage 4.
2. Render `${OUT_DIR}/graft-dashboard.html`, open it, and **pause for human confirmation** when the migration alters persistent schemas, public API contracts, or production upgrade sequencing.

---

## Phase 3: Expand, Dual-Write, Backfill & Parity Execution

Execute the approved stages strictly behind **Pillar 2 Repositories** and **Pillar 3 Anti-Corruption Gateways** (never leaking dual-read/dual-write branches into UI views or HTTP route adapters):

1. **Author Lock-Safe Additive Migrations (`Stage 1: Expand`)**:
   - Prepend `SET LOCAL lock_timeout = '2s';` and `SET LOCAL statement_timeout = '15s';` (or engine equivalent) with bounded retry wrappers.
   - Isolate `CREATE INDEX CONCURRENTLY` outside explicit `BEGIN ... COMMIT` blocks, add `FOREIGN KEY` / `CHECK` constraints with `NOT VALID` followed by separate `VALIDATE CONSTRAINT`, and use the 4-step `CHECK (...) NOT VALID` → `VALIDATE` → `SET NOT NULL` → `DROP CONSTRAINT` sequence on PostgreSQL 12+.
2. **Encapsulate Dual-Write & Chunked Keyset Backfill (`Stage 2`)**:
   - Implement dual-writing inside a single Pillar 2 Repository transaction so callers see one clean domain method.
   - Write an idempotent, resumable keyset backfill script (`ORDER BY id ASC LIMIT 1000`, zero `OFFSET`, per-batch commit) so dead-tuple bloat and replication lag stay bounded.
3. **Prove Deterministic Parity (`Stage 3`)**:
   - Write an automated parity verification test/query comparing `old_projection` vs. `new_projection` across empty, null, boundary, Unicode, and concurrent dual-write cases (`0` divergence rows).
   - Switch Repository reads to the new scion once parity is `100%` proven.

---

## Phase 4: Rehearsal & Deferred Contract Packaging

1. **Up -> Backfill -> Parity -> Rollback Rehearsal**:
   - Execute the migration sequence against an ephemeral local/test database seeded with representative legacy data: verify **Old-Code Compatibility** against Stage 1 schema, run the Stage 2 backfill twice (proving idempotency), assert `0` Stage 3 parity diffs, and test rollback prior to contraction.
2. **Stage 4 Contract Isolation Rule**:
   - Unless executing a purely local pre-release schema refactor with zero deployed consumers, package Stage 4 (`DROP COLUMN`, old-field removal) as a clearly marked **follow-up migration / separate release step** gated on production Stage 3 soak verification—never bundle `ADD new_col` and `DROP old_col` in the same rolling-deploy commit!

---

## Phase 5: Visual HTML Graft Dashboard (`graft-dashboard.html`)

Update and auto-open `${OUT_DIR}/graft-dashboard.html` following [`../../skills/greenfield-architecture/DASHBOARD-STYLE.md`](../../skills/greenfield-architecture/DASHBOARD-STYLE.md):
1. **Executive Migration Safety Scorecard**: Target engine/framework, lock-safety status (`max lock <= 2s`, `0` unguarded full-table scans), backfill idempotency proof, parity diff (`0` mismatches), and rollback readiness.
2. **4-Stage Vascular Flow Diagram (`<pre class="mermaid">`)**: Visual timeline showing `Rootstock (Old Schema/API)` → `Expand` → `Dual-Write + Keyset Backfill` → `Parity Verified Read Cutover` → `Deferred Contract`.
3. **Per-Stage Safety & Rehearsal Cards**: Plain-English summary of each migration file, lock mode acquired, old-vs-new code compatibility matrix, and exact verification commands run.

```bash
open "${OUT_DIR}/graft-dashboard.html" 2>/dev/null || xdg-open "${OUT_DIR}/graft-dashboard.html" 2>/dev/null || true
```
