# 🧪 Code Gardening — Experimental Skill Incubator (`experimental/`)

Skills in `experimental/` are **separated from the 11 proven core skills in [`../skills/`](../skills/)** while they are battle-tested across real-world repositories. Every experimental skill is grounded in primary engineering literature, official specifications, and the **8 Pillars** ([`../skills/greenfield-architecture/PILLARS.md`](../skills/greenfield-architecture/PILLARS.md)), with zero overlap against core skills.

---

## 🌱 Experimental Skills Catalog

| Experimental Skill | Invocation | Lifecycle Gap Filled | Primary-Source Engineering Foundations |
| :--- | :--- | :--- | :--- |
| **[`graft`](graft/SKILL.md)** | `/graft` | **Zero-Downtime Schema, Data & Upgrade Migrations** | Fowler/Sato *Expand & Contract* (`ParallelChange`); PostgreSQL `ACCESS EXCLUSIVE` lock-queue physics, `SET LOCAL lock_timeout`, `CREATE INDEX CONCURRENTLY`, `NOT VALID` + `VALIDATE CONSTRAINT`, PG 12+ zero-scan `SET NOT NULL`, and chunked keyset backfills ([`MIGRATION-LAWS.md`](graft/MIGRATION-LAWS.md)). |
| **[`hedgerow`](hedgerow/SKILL.md)** | `/hedgerow` | **Whole-Repo Security Perimeter, BOLA/Tenancy & Exploit Anchors** | OWASP Top 10 (`A01` Broken Access Control in `94%` of apps), OWASP API Security Top 10 (`API1:2023` BOLA, `API3` Mass Assignment, `API6` TOCTOU races), Stanford CCS & ETH Zurich `BaxBench` LLM security benchmarks, SSRF IMDS guards, and constant-time HMAC verification ([`SECURITY-PERIMETER.md`](hedgerow/SECURITY-PERIMETER.md)). |
| **[`irrigation`](irrigation/SKILL.md)** | `/irrigation` | **Runtime Performance Profiling, N+1 Elimination & Benchmarks** | Brendan Gregg *USE Method* & Amdahl's Law; PostgreSQL `EXPLAIN (ANALYZE, BUFFERS)` & Markus Winand composite B-Tree index / $O(\log N)$ keyset pagination laws; Google `web.dev` Core Web Vitals (`LCP <= 2.5s`, `INP <= 200ms`, `CLS <= 0.1`); $O(1)$ query-count invariance tests ([`PERFORMANCE-BENCHMARKS.md`](irrigation/PERFORMANCE-BENCHMARKS.md)). |
| **[`soil-test`](soil-test/SKILL.md)** | `/soil-test` | **Observability, Silent-Failure Elimination & Health Probes** | Yuan et al. USENIX OSDI '14 (`92%` of catastrophic outages caused by defective non-fatal error handling); W3C `traceparent` & OpenTelemetry bounded metric cardinality (`<2,000` series cap); Google SRE *Four Golden Signals*; OWASP sink-level PII redaction; Kubernetes `/livez` vs. `/readyz` anti-cascade split ([`OBSERVABILITY-STANDARDS.md`](soil-test/OBSERVABILITY-STANDARDS.md)). |
| **[`topiary`](topiary/SKILL.md)** | `/topiary` | **5-State UI Resilience & W3C WCAG 2.2 AA Accessibility** | W3C WCAG 2.2 AA (`2.4.11` Focus Not Obscured, `2.5.8` `24x24` CSS px Target Size, `3.3.8` Accessible Auth) & First Rule of ARIA; Deque Systems `57.38%` automated `axe-core` coverage study (pairing `axe-core` with scripted keyboard/focus Playwright tests); Scott Hurff 5-State UI Stack & NN/g timing thresholds ([`UI-RESILIENCE-A11Y.md`](topiary/UI-RESILIENCE-A11Y.md)). |
| **[`root-rot`](root-rot/SKILL.md)** | `/root-rot` | **Incident Forensics, `git bisect` & Heisenbug Isolation** | Andreas Zeller *Why Programs Fail* (*Defect → Infection → Propagation → Failure* chain & Delta Debugging `ddmin`); official `git bisect run` exit-code specification (`0` good, `1` bad, `125` untestable skip, `<128` abort guard) in detached worktrees; Google SRE hypothetico-deductive ledger & binomial repeat-run confidence gates ([`FORENSICS-PROTOCOL.md`](root-rot/FORENSICS-PROTOCOL.md)). |

---

## 🔒 Separation & Opt-In Installation

By default, running [`../install.sh`](../install.sh) installs **only the 11 proven core skills** from `skills/`, keeping your agent environment completely isolated from experimental skills:

```bash
# Default: installs ONLY proven core skills (skills/*)
./install.sh

# Explicit opt-in: also installs experimental incubator skills (experimental/*)
./install.sh --experimental
```

You can also invoke any experimental skill without installing it globally by pointing an agent directly at `experimental/<name>/SKILL.md`.

---

## 🏆 Graduation Criteria (`experimental/` → `skills/`)

An experimental skill graduates into [`../skills/`](../skills/) only after satisfying four empirical gates:
1. **Field-Proven Execution**: Completes multiple real-world campaigns cleanly without prompt ambiguity or manual rescue turns.
2. **Zero Core Overlap**: Demonstrates a crisp, non-overlapping boundary alongside all core skills.
3. **Deterministic Anchor Proofs**: Consistently produces machine-verifiable anchors (lock-safe rehearsal tests, negative exploit tests, $O(1)$ query-count tests, redaction/probe tests, WCAG 2.2 Playwright tests, or `git bisect` reproducers).
4. **Zero-Trust `/survey` Approval**: Passes a full `/survey` adversarial review with `0` open blockers or major smells.
