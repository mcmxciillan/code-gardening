# Kudzu Swarm Architecture, SQLite Blackboard, Runner Contracts & Dashboard Specification

Authoritative disclosed reference for [`SKILL.md`](SKILL.md). Combines empirical multi-agent swarm engineering (hierarchical planner-runner separation, Anthropic Fable-style 5-table SQL blackboard coordination, MAST failure prevention, Tier-0 contract freezes, disjoint path leases, and serial worktree integration) with the **8 Pillars** ([`../greenfield-architecture/PILLARS.md`](../greenfield-architecture/PILLARS.md)) and plain-English HTML dashboard standards ([`../greenfield-architecture/DASHBOARD-STYLE.md`](../greenfield-architecture/DASHBOARD-STYLE.md)).

---

## 1. The 7 Laws of High-Yield Swarm Engineering

### Law 1: Hierarchical Planner -> Bounded Runners -> Deterministic Integrator
Peer-to-peer conversational swarms stall on lock contention and waste tokens on lateral chatter. Maintain strict role separation:
- **Lead Orchestrator (Architect & Integrator)**: Initializes `.kudzu/swarm.db`, freezes shared Tier-0 contracts, registers disjoint file leases in `assign`, dispatches parallel waves, commits/merges verified deltas, drains `canopy_stitch` subtasks, and invokes `swarm_db.py render-dashboard`.
- **Terrain Scouts (`research`)**: Perform read-only discovery in parallel (`Wave 0`) so raw codebase exploration never bloats the Orchestrator's context window.
- **Swarm Runners (`self` or `research`)**: Execute one bounded primary task inside an exclusive scope with zero lateral chat—reading scoped facts from `announce`/`notes` and writing deliverables straight to `landed` and `subtasks`.
- **Zero-Trust Integration Verifier (`self` or `research`)**: Audits cross-runner seam wiring from a fresh context window (**Context Wall Isolation**).

### Law 2: Aggressive 5-Axis Task Fission (Eliminate False Edges)
Maximize concurrency ($W$) by fracturing work across five orthogonal axes whenever tasks do not consume each other's runtime outputs:

| Fission Axis | When to Split Into Parallel Runners | Example Fan-Out |
| :--- | :--- | :--- |
| **1. Domain Subsystem** | Goal spans multiple business domains or packages | `auth`, `billing`, `notifications`, `audit`, `reporting` -> **5 parallel runners** |
| **2. Post-Contract 5-Tier Layer** | Shared types/interfaces are frozen in Tier 0 first | `Domain Repository` $\parallel$ `Vendor Gateway + Fake` $\parallel$ `Policy Guard` $\parallel$ `Headless State Hook` $\parallel$ `Presentational View` -> **5 parallel runners** |
| **3. Atomic File / Endpoint / Module Shard** | Homogeneous migration, refactor, pruning, or test blitz across $N$ items | 14 API routes or 12 untested modules -> **14 or 12 parallel runners** (1–2 tightly coupled files per runner) |
| **4. Verification & Edge-Case Matrix** | Implementation seams have stable signatures | Unit/Invariant Runner $\parallel$ Security/Auth Boundary Runner $\parallel$ Docs/Glossary Runner |
| **5. Research & Hypothesis Vectors (Non-Code)** | Multi-angle investigation, audit, benchmark, or synthesis | Architecture, Security, Performance, Cost, Competitors, Counter-Evidence -> **6–15+ parallel runners** |

- **Anti-Inflation Guardrail**: Every spawned agent must produce a concrete, verifiable deliverable delta. Merge two candidate tasks into one runner only when they mutate the exact same lines of a single file or share an irreducible sequential data dependency.

### Law 3: Tier-0 Contract Freeze Defeats Amdahl's Law
Sequential `Backend -> Frontend -> Tests` pipelines waste 66% of swarm concurrency. Whenever parallel layers share data shapes or interfaces, spend 1 fast Orchestrator step on `${SWARM_BRANCH}` defining and committing shared types/interfaces (`src/domains/<name>/types.ts`, OpenAPI/Zod schemas, or exported function signatures) and publishing them to `announce` (`tier0_contracts`) **before** Wave 1 launches—unlocking simultaneous execution across all consuming layers.

### Law 4: Strict Isolation — Disjoint Path Leases vs. Git Worktrees
Choose the lightest isolation mechanism that guarantees zero write or runtime collisions:

1. **Disjoint Path Leases (Default — Fastest, Enforced by `assign`)**:
   - Use whenever every runner in Wave $K$ writes to non-overlapping file paths (`OwnedPaths(i) ∩ OwnedPaths(j) = ∅`) and tests run cleanly against shared dependencies without locking exclusive ports or DB files.
   - `scripts/swarm_db.py assign` deterministically checks every Wave $K$ assignment and rejects exact or parent/child path overlaps before launch.
   - Reserve shared hub files (`package.json`, root `index.ts` barrels, global router/app shell) for Tier 0 or Phase 4 (`subtask-add --kind canopy_stitch`).
2. **Git Worktree Isolation (When Runners Need Independent Filesystems, Builds, DBs, or Ports)**:
   - `swarm_db.py init --exclude-git` already registers `.kudzu/` in `$(git rev-parse --git-path info/exclude)`, keeping `.gitignore` and `git status` 100% clean. Add per-runner worktrees under `.kudzu/worktrees/`:
     ```bash
     mkdir -p .kudzu/worktrees
     git worktree add ".kudzu/worktrees/runner-01" -b "kudzu/runner-01" "${SWARM_BRANCH}"
     ```
   - **Shared Blackboard Access**: Pass the primary repository's absolute `${SWARM_DB}` path (`<REPO_ROOT>/.kudzu/swarm.db`) to every worktree runner so all worktrees read and write the same SQLite database.
   - **Environment Parity**: Copy untracked `.env*` files if needed, symlink or install dependencies (`ln -s "${REPO_ROOT}/node_modules" ".kudzu/worktrees/runner-01/node_modules"` when read-only dependencies are unchanged), and assign unique port offsets using base-10 arithmetic (`PORT=$((3100 + 10#${ID}))`, avoiding Bash octal errors on `08`/`09`).
   - **Serial Rebase Integration**: At the Wave Barrier, rebase *inside* each passing runner worktree first (`git -C ".kudzu/worktrees/runner-01" rebase "${SWARM_BRANCH}"`), then merge onto `${SWARM_BRANCH}` (`git checkout "${SWARM_BRANCH}" && git merge --no-ff "kudzu/runner-01"`), verify checks, link the merge commit via `swarm_db.py update-commit`, and clean up (`git worktree remove --force ".kudzu/worktrees/runner-01" && git branch -D "kudzu/runner-01"`).

### Law 5: Per-Runner Atomic Attribution
Every code runner's delta is committed with `[kudzu:runner-<ID>]` on `${SWARM_BRANCH}` and linked to its `landed` record via `swarm_db.py update-commit`. This provides deterministic per-agent `Before` vs. `After` diff stats (`+added / -removed`) for `kudzu-dashboard.html` and instant surgical rollback (`git revert <RUNNER_SHA>`) if an individual runner introduces a regression.

### Law 6: Canopy Stitch & Zero-Trust Verification
Isolated runners frequently pass local unit tests while leaving top-level entrypoints unwired ("the Orphaned Seam Trap"). Runners enqueue out-of-lease exports into `subtasks` (`--kind canopy_stitch`); Phase 4 drains that queue, runs the full repository test, typecheck, and build anchors, and dispatches a fresh-context **Zero-Trust Integration Verifier**.

### Law 7: 5-Table SQLite Blackboard & Zero-Token Dashboard Compilation
Never flood the Lead Orchestrator's context window with 20 full-length Before/After code excerpts or waste thousands of LLM output tokens hand-streaming 600+ lines of dashboard HTML. Use [`scripts/swarm_db.py`](scripts/swarm_db.py) (100% Python 3 stdlib `sqlite3`, zero external packages):

| SQLite Table | Purpose in `/kudzu` | Concurrency & Context-Hygiene Rule |
| :--- | :--- | :--- |
| **`announce`** | Global directives (`goal`, `base_branch`, `swarm_branch`, `baseline_sha`, `test_cmd`, `tier0_contracts`). | Written by Orchestrator; read by runners via `context` (eliminating $N\times$ prompt duplication). |
| **`assign`** | Wave roster (`scout`, `runner`, `verifier`), primary task, `scope`, `owned_paths`, and status. | Deterministically blocks overlapping file leases inside any parallel wave before spawn. |
| **`notes`** | Concise technical facts (`contract`, `discovery`, `warning`, `blocker`) tagged by `scope`. | **Scoped reads only** (`WHERE scope IN ('global', '<runner_scope>')`) — prevents lateral noise and pessimism cascades. |
| **`subtasks`** | Out-of-lease barrel/route registrations (`canopy_stitch`), emergent recursive splits (`followup_shard`), and `verification_gap` items. | Appended by runners via `subtask-add`; claimed atomically inside `BEGIN IMMEDIATE` via `subtask-claim` or drained at Phase 4. |
| **`landed`** | Verified per-agent `before_summary`, `before_excerpt`, `after_summary`, `why_it_helps`, `after_excerpt`, `mermaid_delta`, `commit_sha`, and `verification_proof`. | Written directly by shell-capable runners via `land --json -` (returning a 2-line receipt to Orchestrator); compiled into `kudzu-dashboard.html` in `<50ms` at `0` LLM token cost. |

- **SQLite Concurrency Guardrails (Built Into `scripts/swarm_db.py`)**: Every connection configures `PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL; PRAGMA busy_timeout=15000; PRAGMA foreign_keys=ON;` and wraps mutations in millisecond `BEGIN IMMEDIATE ... COMMIT` transactions. Always invoke `swarm_db.py` rather than raw shell `sqlite3` strings so multi-line code excerpts never hit SQL quote-escaping errors or `0ms` lock timeouts.

---

## 2. `scripts/swarm_db.py` Quick CLI Reference

```bash
# 1. Initialize WAL blackboard (Code Mode registers .kudzu/ in .git/info/exclude)
python3 "${KUDZU_DB}" init --db "${SWARM_DB}" --reset --exclude-git --repo "${REPO_ROOT}" \
  --mode code --project "${PROJECT_NAME}" --goal "..." \
  --base-branch "${BASE_BRANCH}" --swarm-branch "${SWARM_BRANCH}" --baseline-sha "${BASELINE_SHA}"

# 2. Publish test commands or Tier-0 frozen contracts once
python3 "${KUDZU_DB}" announce --db "${SWARM_DB}" --key test_cmd --value "pnpm test && pnpm typecheck"
python3 "${KUDZU_DB}" announce --db "${SWARM_DB}" --key tier0_contracts --stdin <<'EOF'
- BillingInvoice (src/domains/billing/types.ts): { id, tenantId, totalCents, status }
EOF

# 3. Batch-register wave assignments (automatically validates disjoint Owned Paths per wave)
python3 "${KUDZU_DB}" assign --db "${SWARM_DB}" --batch-stdin <<'EOF'
[
  {"agent_id": "runner-01", "role": "Invoice Repository Runner", "kind": "runner", "wave": 1, "scope": "billing",
   "primary_task": "Implement transactional InvoiceRepository with audit snapshots.",
   "owned_paths": ["src/domains/billing/invoice-repo.ts", "src/domains/billing/invoice-repo.test.ts"]}
]
EOF

# 4. Runner pulls scoped context, queues out-of-lease stitch/subtasks, and logs landed Before/After
python3 "${KUDZU_DB}" context --db "${SWARM_DB}" --agent "runner-01"
python3 "${KUDZU_DB}" subtask-add --db "${SWARM_DB}" --agent "runner-01" --kind canopy_stitch \
  --target "src/domains/billing/index.ts" --spec "export { InvoiceRepository } from './invoice-repo';"
python3 "${KUDZU_DB}" land --db "${SWARM_DB}" --json - <<'EOF'
{
  "agent_id": "runner-01",
  "files_changed": ["src/domains/billing/invoice-repo.ts", "src/domains/billing/invoice-repo.test.ts"],
  "before_summary": "Routes queried billing rows directly with no audit history.",
  "before_excerpt": "// No dedicated InvoiceRepository existed at baseline",
  "after_summary": "Created InvoiceRepository encapsulating invoice writes and automatic audit snapshots.",
  "why_it_helps": ["Keeps SQL out of web routes", "Guarantees audit snapshots in one transaction"],
  "after_excerpt": "export class InvoiceRepository {\n  async save(tx: Db, inv: BillingInvoice) { ... }\n}",
  "verification_proof": "pnpm vitest run src/domains/billing/invoice-repo.test.ts (6/6 passed)"
}
EOF

# 5. Wave Barrier: attach commit SHA, check open subtasks, and render dashboard in Phase 5
python3 "${KUDZU_DB}" update-commit --db "${SWARM_DB}" --repo "${REPO_ROOT}" --agent "runner-01" --sha "${SHA}"
python3 "${KUDZU_DB}" status --db "${SWARM_DB}"
python3 "${KUDZU_DB}" render-dashboard --db "${SWARM_DB}" --repo "${REPO_ROOT}" \
  --out "${OUT_DIR}/kudzu-dashboard.html" --archive-db "${OUT_DIR}/kudzu-swarm.db" --cleanup
```

---

## 3. Subagent Prompt Contracts

### A. Terrain Scout Contract (`Wave 0` — `TypeName: "research"`)
*(Read-only `research` subagents have no shell write access; they return concise structured JSON that the Orchestrator pipes directly into `swarm_db.py land --json -` and scoped `notes` at the Wave 0 barrier.)*
```text
You are Terrain Scout <AGENT_ID> (<ROLE_TITLE>) in Wave 0 of a /kudzu swarm.

ASSIGNED SLICE: <Directories, subsystems, manifests, or research scope>
GOAL CONTEXT: <Overall user goal>

SCOUT MANDATE (READ-ONLY):
1. Map all relevant files, existing 5-Tier seams (Adapters, Guards, Repositories, Gateways, State Models), public barrels, and shared types in your slice.
2. Identify natural parallel split boundaries (independent files, endpoints, modules, or sub-questions) and any shared hub files that could cause write collisions.
3. Record exact test, typecheck, lint, and build commands if inspecting manifests.

RETURN PAYLOAD (CONCISE JSON OBJECT):
{
  "agent_id": "<AGENT_ID>",
  "files_changed": ["<inspected-dir-or-manifest>"],
  "before_summary": "<1 plain-English sentence on what was unmapped in this slice>",
  "before_excerpt": "<Key baseline constraint or unknown question prior to scouting>",
  "after_summary": "<1–2 plain-English sentences summarizing seams, split candidates, and shared hubs>",
  "why_it_helps": ["<Parallel split unlocked>", "<Collision risk prevented>"],
  "after_excerpt": "<Compact list of discovered files, seam signatures, and test/build commands>",
  "verification_proof": "Verified paths and manifests directly on disk (Wave 0 read-only scout)",
  "scoped_notes": [{"scope": "<domain-or-global>", "kind": "discovery", "body": "<Concise seam/command fact for Wave 1 runners>"}]
}
```

### B. Code Runner Contract (`Wave 1..M` — `TypeName: "self"`)
```text
You are Swarm Runner <AGENT_ID> (<ROLE_TITLE>) executing in Wave <WAVE_NUM> of a /kudzu swarm on branch <SWARM_BRANCH>.

BLACKBOARD CLI: python3 "<KUDZU_DB>"
BLACKBOARD DB:  "<SWARM_DB>"
WORKING DIRECTORY: <Repository root, or .kudzu/worktrees/runner-ID if worktree-isolated>

PRIMARY TASK: <1–2 sentence self-contained objective>
ACCEPTANCE CRITERIA:
- <AC-1: Checkable Given / When / Then behavior>
- <AC-2: Edge case, error handling, or invariant requirement>

EXCLUSIVE WRITE LEASE (OWNED PATHS):
- <path/to/owned-file-or-dir-1>
- <path/to/owned-file-or-dir-2>

EXECUTION MANDATE:
1. PULL SCOPED BLACKBOARD CONTEXT & CAPTURE BEFORE STATE:
   - Run `python3 "<KUDZU_DB>" context --db "<SWARM_DB>" --agent "<AGENT_ID>"` to read Tier-0 frozen contracts, verification commands, and scoped notes for your subsystem.
   - Inspect your Owned Paths before editing and capture exact prior behavior and a 4–12 line baseline excerpt (or confirm net-new file creation).
2. ARCHITECTURAL & CONCISENESS LAWS:
   - Honor `~/.gemini/config/skills/greenfield-architecture/PILLARS.md` (or `skills/greenfield-architecture/PILLARS.md`): keep delivery adapters <30 lines, enforce declarative Pillar 4 guards, encapsulate invariants/transactions in Pillar 2 repositories, isolate external calls in Pillar 3 gateways with test fakes, and keep complex UI state in Pillar 5 headless models.
   - If `GLOSSARY.md` exists, use its canonical domain and seam names.
   - Write flat, idiomatic `/bonsai` expressions (`12 -> 3 lines`: early-return guards, lookup maps, native runtime primitives, zero heavy dependencies).
3. STRICT BOUNDARY DISCIPLINE & SQLITE SUBTASK QUEUE:
   - Create or modify ONLY files inside your `EXCLUSIVE WRITE LEASE`.
   - Keep git branch state untouched (never run `git checkout`, `git switch`, or `git reset`; if running inside an assigned `.kudzu/worktrees/runner-ID` worktree, commit your verified changes to your worktree branch before finishing; if running in shared Path-Lease mode, leave your clean verified edits in your leased files for the Orchestrator's wave barrier commit).
   - If a shared hub file outside your lease needs a barrel export or route registration, enqueue it via:
     `python3 "<KUDZU_DB>" subtask-add --db "<SWARM_DB>" --agent "<AGENT_ID>" --kind canopy_stitch --target "<hub-file>" --spec "<exact export/route line>"`
   - If you uncover an independent bug or sub-problem outside your lease that requires its own runner, enqueue it via `subtask-add --kind followup_shard`.
4. VERIFY GREEN & WRITE DIRECTLY TO SQLITE `landed`:
   - Write or update deterministic tests covering your acceptance criteria and run `<TARGETED_TEST_AND_TYPECHECK_CMD>` until 100% GREEN.
   - Persist your complete Before/After dashboard card directly into SQLite using plain English (zero academic jargon):
     ```bash
     python3 "<KUDZU_DB>" land --db "<SWARM_DB>" --json - <<'EOF'
     {
       "agent_id": "<AGENT_ID>",
       "files_changed": ["<owned-file-1>", "<owned-file-2>"],
       "before_summary": "<Plain-English summary of what existed or hurt before your change>",
       "before_excerpt": "<4–12 line real baseline code snapshot or 'Net-new module (0 prior files)'>",
       "after_summary": "<Plain-English summary of what exists now and how it works>",
       "why_it_helps": ["<Short plain-English benefit 1>", "<Short plain-English benefit 2>"],
       "after_excerpt": "<4–12 line real post-change interface / implementation / test snapshot>",
       "mermaid_delta": "<Optional flowchart LR snippet with quoted node labels, or empty string>",
       "verification_proof": "<Exact test & typecheck command run and pass count>",
       "verdict": "VERIFIED GREEN"
     }
     EOF
     ```

RETURN PAYLOAD TO ORCHESTRATOR (KEEP <= 3 LINES — FULL DETAILS ARE ALREADY IN SQLITE):
- `STATUS: VERIFIED GREEN | AGENT: <AGENT_ID> | FILES: <comma-separated files>`
- `PROOF: <1-line test pass summary> | SUBTASKS_QUEUED: <count>`
```

### C. Non-Code / Research & Synthesis Runner Contract (`TypeName: "self"` or `"research"`)
```text
You are Swarm Runner <AGENT_ID> (<ROLE_TITLE>) executing in Wave <WAVE_NUM> of a /kudzu swarm.

PRIMARY TASK: <Specific research vector, audit angle, hypothesis test, or document section>
ASSIGNED SCOPE & DELIVERABLE: <Exact questions to answer, sources/files to analyze, or artifact path to write>

EXECUTION MANDATE:
1. Investigate your assigned vector exhaustively using primary sources, repository evidence, or deterministic checks.
2. Separate verified facts (with exact file:line or URL citations) from open risks or counter-evidence.
3. If you have shell access (`TypeName: "self"`), run `python3 "<KUDZU_DB>" land --db "<SWARM_DB>" --json - <<'EOF' ... EOF` to record your `before_summary` (initial gap/question), `before_excerpt`, `after_summary` (verified findings), `why_it_helps`, `after_excerpt` (key citations/evidence), and `verification_proof`, then return a 2-line receipt. If running in a read-only `research` sandbox without shell access, return that exact JSON object directly so the Orchestrator pipes it into `land --json -`.
```

### D. Zero-Trust Integration Verifier Contract (`Phase 4` — Fresh Context)
```text
You are the independent Zero-Trust Integration Verifier (<AGENT_ID>) for a /kudzu swarm on branch <SWARM_BRANCH> (baseline commit: <BASELINE_SHA>).

BLACKBOARD CLI: python3 "<KUDZU_DB>"
BLACKBOARD DB:  "<SWARM_DB>"

YOUR MANDATE:
Actively attempt to DISPROVE that the parallel runners' changes integrate cleanly and satisfy the goal and the 8 Pillars (`PILLARS.md`).
1. Run `git diff <BASELINE_SHA>...HEAD --stat` and `python3 "<KUDZU_DB>" subtask-list --db "<SWARM_DB>"` to verify every newly created module, gateway, guard, hook, or view is wired into its real callers/barrels (0 orphaned seams, 0 open `canopy_stitch` subtasks, 0 stubbed TODOs, 0 duplicate helpers).
2. Audit modified files against the 8 Pillars (adapters <30 lines, zero raw storage/SDK leaks in routes/views, declarative guards, canonical `GLOSSARY.md` terms when present).
3. Run the full test, typecheck, and build commands and confirm `git status --porcelain` is empty.
4. Record your verification card via `python3 "<KUDZU_DB>" land --db "<SWARM_DB>" --json -` with `"verdict": "VERIFIED GREEN"` (or `"GAPS_FOUND"`) and return a 2-line verdict receipt (plus exact `file:line` blocker fixes if `GAPS_FOUND`).
```

---

## 4. `kudzu-dashboard.html` Specification (Compiled Deterministically From SQLite)

`python3 "${KUDZU_DB}" render-dashboard` compiles `${OUT_DIR}/kudzu-dashboard.html` directly from the 5 SQLite tables (`announce`, `assign`, `notes`, `subtasks`, `landed`) and `git diff --numstat` on top of [`../greenfield-architecture/DASHBOARD-STYLE.md`](../greenfield-architecture/DASHBOARD-STYLE.md) (plain English, zero academic jargon, Tailwind CSS CDN + Mermaid v11 ESM, opens directly via `open "${OUT_DIR}/kudzu-dashboard.html"`).

### Rendered Sections & Built-In Guardrails
1. **Top Hero, SQLite Blackboard Telemetry & Git Isolation Strip**:
   - Displays plain-English goal outcome, live SQLite table counts (`assign`, `notes`, `subtasks`, `landed`), `Source Branch` (`<BASE_BRANCH>` @ `<SHORT_BASELINE_SHA>`), `Isolated Swarm Branch` (`<SWARM_BRANCH>` @ `<HEAD_SHA>`), total files/LOC diff, and **4 Swarm KPI Cards** (*Total Swarm Agents*, *Waves & Peak Width*, *Deliverables Landed*, *Quality & Anchor Gate*).
2. **Swarm Fission & Wave Execution Topology (`<pre class="mermaid">`)**:
   - Automatically builds a syntax-safe Mermaid v11 `flowchart LR` from `announce` + `assign` waves + `canopy_stitch` count (or renders a custom `topology_mermaid` announcement if set).
3. **Interactive Agent Roster & Wave Filter Bar**:
   - Filter pills (`All (N)`, `Wave 0: Scouts`, `Wave 1 (Parallel)`, ..., `Phase 4: Verification`) toggling `[data-wave]` rows and cards via inline vanilla JS, paired with `#agent-01 .. #agent-N` jump links.
4. **Canopy Stitch & Emergent Subtasks Queue Table**:
   - Rendered automatically whenever `subtasks` contains stitched barrel exports or recursive `followup_shard` splits.
5. **Per-Agent `Before State` vs. `After State` 2-Column Delta Cards (`100%` Agent Coverage Enforced)**:
   - Renders one dedicated side-by-side `Before State` (rose) vs. `After State` (emerald) card for every row in `assign`, automatically escaping `<`, `>`, and `&` in all code excerpts and Mermaid blocks and failing fast if any assigned agent is missing from `landed`.
   - Passing `--archive-db "${OUT_DIR}/kudzu-swarm.db" --cleanup` uses SQLite's online backup API to checkpoint a single-file audit ledger alongside `kudzu-dashboard.html` and deletes `.kudzu/swarm.db*` from the workspace.
