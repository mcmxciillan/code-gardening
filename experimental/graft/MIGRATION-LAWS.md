# Graft Zero-Downtime Migration Laws & Primary-Source Reference

Disclosed engineering reference for [`SKILL.md`](SKILL.md). Grounded in official database locking specifications and evolutionary deployment literature.

---

## 1. Primary Sources & Hard Empirical Facts

1. **Parallel Change (Expand and Contract)**: Danilo Sato & Martin Fowler (*ParallelChange*, `martinfowler.com/bliki/ParallelChange.html`) and Pramod Sadalage & Martin Fowler (*Evolutionary Database Design*): during rolling or blue-green deployments, release `N` and release `N+1` share live persistence simultaneously; destructive renames or drops in a single deployment deterministically break in-flight `N` instances.
2. **PostgreSQL Lock-Queue Amplification (`ACCESS EXCLUSIVE`)**: Per PostgreSQL Official Documentation (*Explicit Locking* & `ALTER TABLE`, `postgresql.org/docs/current/explicit-locking.html`), `ACCESS EXCLUSIVE` conflicts with **every** lock mode including plain `ACCESS SHARE` (`SELECT`). Even a metadata-only `ALTER TABLE` waiting behind one 30-second analytical `SELECT` blocks all subsequent `SELECT`/`INSERT`/`UPDATE` queries in the FIFO lock queue, exhausting application connection pools within seconds unless `SET LOCAL lock_timeout` aborts fast.
3. **PostgreSQL 11+ & 12+ Catalog Optimizations (`postgresql.org/docs/current/sql-altertable.html`)**:
   - *Postgres 11+*: `ADD COLUMN ... DEFAULT <const>` is an instant metadata update **only** when the default expression is non-volatile (`VOLATILE` functions like `clock_timestamp()` or `random()` rewrite the entire heap under `ACCESS EXCLUSIVE`).
   - *Postgres 12+*: `ALTER COLUMN ... SET NOT NULL` skips its full-table `ACCESS EXCLUSIVE` scan when a validated `CHECK (col IS NOT NULL)` constraint already exists in `pg_constraint`—allowing `NOT NULL` enforcement via `ADD CONSTRAINT ... NOT VALID` → `VALIDATE CONSTRAINT` (`SHARE UPDATE EXCLUSIVE`, non-blocking) → instant `SET NOT NULL`.
4. **MySQL InnoDB Online DDL & `gh-ost`**: MySQL 8.0+ (`dev.mysql.com/doc/refman/8.0/en/innodb-online-ddl-operations.html`) supports `ALGORITHM=INSTANT` (appending columns) and `ALGORITHM=INPLACE, LOCK=NONE`; table-copying DDL on large MySQL tables requires shadow-table online schema tools (`gh-ost` / `pt-online-schema-change`).

---

## 2. The 6 Laws of Zero-Downtime Grafting

### Law 1: Never Mutate Schema and Drop Legacy Reads in One Rolling Deploy
Separate every breaking schema, event payload, or API contract change across **at least two deployment boundaries**:
- **Deploy A (Expand + Dual-Write + Backfill + Parity-Gated Read)**: Old `N` and new `N+1` nodes both run with zero errors.
- **Deploy B (Contract)**: Executed only after `100%` of `N` processes/containers/queues have drained and Stage 3 parity metrics show `0` fallback reads or errors.

### Law 2: Always Bound DDL Lock Wait Time (`lock_timeout`)
Never issue raw production DDL without bounding lock acquisition:
```sql
-- PostgreSQL safe DDL envelope
BEGIN;
SET LOCAL lock_timeout = '2s';
SET LOCAL statement_timeout = '15s';
ALTER TABLE invoices ADD COLUMN total_minor_units bigint;
COMMIT;
```
Wrap execution in a short exponential retry loop (e.g., 5 attempts with jitter) so contention aborts cleanly in `2s` rather than queuing application traffic.

### Law 3: Non-Blocking Indexes & Two-Step Constraints
Replace full-table `ACCESS EXCLUSIVE` scans with online equivalents:

| Unsafe Blocking SQL (Forbidden on Live Tables) | Safe Zero-Downtime Equivalent | Lock Held During Table Scan |
| :--- | :--- | :--- |
| `CREATE INDEX idx_inv_tenant ON invoices(tenant_id);` | `CREATE INDEX CONCURRENTLY idx_inv_tenant ON invoices(tenant_id);` *(run outside `BEGIN/COMMIT`; if retrying a failed run, check `pg_index.indisvalid = false` and `DROP INDEX CONCURRENTLY` first since `IF NOT EXISTS` skips broken `INVALID` indexes)* | `SHARE UPDATE EXCLUSIVE` (reads & writes continue) |
| `ALTER TABLE invoices ADD CONSTRAINT fk_t FOREIGN KEY (tenant_id) REFERENCES tenants(id);` | `ALTER TABLE invoices ADD CONSTRAINT fk_t FOREIGN KEY (tenant_id) REFERENCES tenants(id) NOT VALID;` then `ALTER TABLE invoices VALIDATE CONSTRAINT fk_t;` | `SHARE UPDATE EXCLUSIVE` during `VALIDATE` |
| `ALTER TABLE invoices ALTER COLUMN total_minor_units SET NOT NULL;` | 1. `ADD CONSTRAINT chk_inv_total_nn CHECK (total_minor_units IS NOT NULL) NOT VALID;`<br/>2. `VALIDATE CONSTRAINT chk_inv_total_nn;`<br/>3. `ALTER COLUMN total_minor_units SET NOT NULL;`<br/>4. `DROP CONSTRAINT chk_inv_total_nn;` | `SHARE UPDATE EXCLUSIVE` during step 2; instant catalog lock on step 3 (PG 12+) |
| `ALTER TABLE invoices ADD COLUMN token text DEFAULT gen_random_uuid()::text;` | 1. `ADD COLUMN token text;` (nullable, no volatile default)<br/>2. `ALTER COLUMN token SET DEFAULT gen_random_uuid()::text;` (applies to future inserts only)<br/>3. Keyset backfill existing rows | Metadata-only locks |

*(For **SQLite** single-writer databases where `ALTER TABLE` cannot drop/retype constrained columns directly, follow the exact official 12-step order: execute `PRAGMA foreign_keys = OFF;` **before** `BEGIN IMMEDIATE;`—because `PRAGMA foreign_keys` is a documented silent no-op inside an active transaction—then `BEGIN IMMEDIATE;`, create the new table and copy explicit column lists, drop the old table and rename the new table, recreate all indexes, triggers, and views, assert `PRAGMA foreign_key_check;` returns `0` rows, `COMMIT;`, and **only then** re-enable `PRAGMA foreign_keys = ON;`.)*

### Law 4: Chunked, Idempotent Keyset Backfills (Zero `OFFSET`, Zero Giant Transactions)
A single `UPDATE invoices SET total_minor_units = round(total * 100)` across millions of rows holds row locks for minutes, floods WAL/replication streams, and doubles table disk usage with dead MVCC tuples.
- **Keyset Cursor Rule**: Backfill in independent short transactions of `500–5,000` rows ordered by primary key (`WHERE id > :last_id AND total_minor_units IS NULL ORDER BY id ASC LIMIT 1000`), recording checkpoint cursors so restarts resume cleanly.
- **Idempotency Rule**: Running the backfill script twice in a row must produce the exact same database state (`0` double-conversions or duplicate child rows).

### Law 5: Isolate Dual-Writing & Dark-Reading Inside Pillar 2/3 Seams
Callers (HTTP routes, CLI commands, UI components) must never contain `if (useNewColumn)` branches:
- **Schema/ORM Migrations**: Hide dual-writes and parity dark-reads inside the **Pillar 2 Domain Repository**.
- **Vendor / Third-Party SDK / Framework Upgrades**: Hide v1-vs-v2 payload translation inside a **Pillar 3 Anti-Corruption Gateway** (with an automated contract parity test running identical inputs against both adapters).

### Law 6: Mandatory Rehearsal & Rollback Proof Before Merge
Every `/graft` change must include an automated rehearsal test proving:
1. **Forward Compatibility**: Pre-cutover (`N`) queries still succeed after Stage 1 DDL applies.
2. **Backfill Idempotency**: Running the backfill $2\times$ yields identical row counts and checksums.
3. **Zero-Diff Parity**: `SELECT COUNT(*) FROM ... WHERE old_val IS DISTINCT FROM new_val` equals `0`.
4. **Clean Rollback**: Reverting application reads back to the rootstock projection prior to Stage 4 loses `0` writes written during dual-write execution.
