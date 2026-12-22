---
name: kudzu
description: Maximum-parallelism multi-agent swarm execution with pre-swarm git commit isolation (<branch>-swarm), a zero-dependency 5-table SQLite blackboard, and a per-agent Before/After HTML dashboard. Use when fanning out a large or multi-part code, migration, test, audit, or research task across as many parallel agents as possible, or running /kudzu.
---

# Kudzu (`/kudzu`)

Unleash a maximum-width swarm of autonomous **Runners** that fracture a goal along every true independence seam, coordinate asynchronously through a zero-dependency **5-table SQLite blackboard** (`announce`, `assign`, `notes`, `subtasks`, `landed`), stitch and verify the integrated result, and deterministically compile a self-contained HTML dashboard cataloging every agent's primary task and exact **Before vs. After** delta. For repository code work, `/kudzu` snapshots the starting working tree first and isolates all swarm mutations onto a dedicated `<branch>-swarm` branch.

Read [`SWARM-PROTOCOL.md`](SWARM-PROTOCOL.md) for the **7 Swarm Engineering Laws**, the **5 Fission Axes**, the [`scripts/swarm_db.py`](scripts/swarm_db.py) SQLite CLI, subagent prompt contracts, and the `kudzu-dashboard.html` specification. For code tasks, read [`../greenfield-architecture/PILLARS.md`](../greenfield-architecture/PILLARS.md) for the **8 Pillars** and [`../greenfield-architecture/DASHBOARD-STYLE.md`](../greenfield-architecture/DASHBOARD-STYLE.md) for plain-English HTML and Mermaid rendering rules.

```mermaid
graph TD
    Start["Incoming Goal (Code or Non-Code)"] --> Iso["Phase 0: Snapshot Git Baseline, Branch {branch}-swarm & Init SQLite Blackboard"]
    Iso --> Scout["Phase 1: Parallel Read-Only Terrain Scouts (Wave 0 -> notes & landed)"]
    Scout --> Fission["Phase 2: 5-Axis Task Fission, Tier-0 Contract Freeze & SQLite Lease Lock"]
    Fission --> Waves["Phase 3: Parallel Runner Waves (1..M) -> SQLite subtasks & landed + Per-Runner Commits"]
    Waves --> Stitch["Phase 4: Drain Canopy Stitch Subtasks & Zero-Trust Anchor Gate (100% GREEN)"]
    Stitch --> Dash["Phase 5: Zero-Token SQLite Render & Auto-Open kudzu-dashboard.html"]
```

---

## Phase 0: Mode Detection, Pre-Swarm Git Isolation & SQLite Blackboard Init

Resolve the bundled zero-dependency SQLite helper script and output paths first:
```bash
KUDZU_DB="${HOME}/.gemini/config/skills/kudzu/scripts/swarm_db.py"
[ -f "${KUDZU_DB}" ] || KUDZU_DB="$(git rev-parse --show-toplevel 2>/dev/null || pwd)/skills/kudzu/scripts/swarm_db.py"
PROJECT_NAME="$(basename "$(git rev-parse --show-toplevel 2>/dev/null || pwd)")"
OUT_DIR="${HOME}/private/tmp/${PROJECT_NAME}"
```

1. **Classify Execution Mode**:
   - **Code Mode**: Any task creating, modifying, refactoring, migrating, testing, or deleting files inside a Git repository. Execute steps 2–4 below before touching project files.
   - **Non-Code Mode**: Pure research, competitive/literature synthesis, multi-angle investigation, or work outside a Git repository with zero repository mutations. Skip steps 2–3, initialize `${OUT_DIR}/swarm.db` in step 4 (`--mode non-code`), and proceed to Phase 1.
2. **Commit Current Repository State First (Pre-Swarm Baseline Snapshot)**:
   - Inspect `git status --porcelain`.
   - When uncommitted changes exist (staged, unstaged, or untracked project files), review `git status --short` first; if any unignored local secret file (`.env*`) appears, add it to `.gitignore` or stage only vetted project paths instead of `-A`, then commit the starting state on the active branch:
     ```bash
     git add -A && git commit -m "chore(kudzu): snapshot pre-swarm repository state"
     ```
     *(If the repository was freshly initialized with `git init` and has zero files/commits yet, run `git commit --allow-empty -m "chore(kudzu): initialize pre-swarm baseline"` so `HEAD` exists).*
   - Resolve `BASE_BRANCH`: if the user specified a source branch (`<given-branch>`), check out `<given-branch>`; otherwise capture the active branch (`git symbolic-ref --short HEAD 2>/dev/null || git rev-parse --short HEAD`).
3. **Branch into `<branch>-swarm` & Lock `BASELINE_SHA`**:
   - Set `SWARM_BRANCH="${BASE_BRANCH}-swarm"` (if `refs/heads/${SWARM_BRANCH}` already exists locally from a prior run, append a numeric/timestamp suffix such as `${BASE_BRANCH}-swarm-2` so branch creation succeeds cleanly).
   - Create and switch to `${SWARM_BRANCH}`, locking the exact baseline commit:
     ```bash
     git checkout -b "${SWARM_BRANCH}" "${BASE_BRANCH}"
     BASELINE_SHA="$(git rev-parse HEAD)"
     ```
4. **Initialize the 5-Table SQLite Swarm Blackboard (`announce`, `assign`, `notes`, `subtasks`, `landed`)**:
   - **Code Mode**: Place `SWARM_DB` at `"$(git rev-parse --show-toplevel)/.kudzu/swarm.db"` with `--exclude-git` so `.kudzu/` is registered in `.git/info/exclude` (accessible to both Path-Lease and `.kudzu/worktrees/*` runners while keeping `git status` 100% clean):
     ```bash
     REPO_ROOT="$(git rev-parse --show-toplevel)"
     SWARM_DB="${REPO_ROOT}/.kudzu/swarm.db"
     python3 "${KUDZU_DB}" init --db "${SWARM_DB}" --reset --exclude-git --repo "${REPO_ROOT}" \
       --mode code --project "${PROJECT_NAME}" --goal "<PLAIN_ENGLISH_GOAL>" \
       --base-branch "${BASE_BRANCH}" --swarm-branch "${SWARM_BRANCH}" --baseline-sha "${BASELINE_SHA}"
     ```
   - **Non-Code Mode**: Set `SWARM_DB="${OUT_DIR}/swarm.db"` and run `python3 "${KUDZU_DB}" init --db "${SWARM_DB}" --reset --mode non-code --project "${PROJECT_NAME}" --goal "<PLAIN_ENGLISH_GOAL>"`.
   - **Completion Criterion**: `git status --porcelain` is empty (Code Mode), `HEAD` sits on `${SWARM_BRANCH}`, `${BASE_BRANCH}` holds the untouched pre-swarm snapshot, and `${SWARM_DB}` is initialized in WAL mode.

---

## Phase 1: Parallel Terrain Scouting (`Wave 0`)

Keep the Orchestrator context focused on graph planning and integration by delegating discovery across $2 \dots K$ concurrent read-only `research` scouts in a single parallel batch (inspect directly only when the entire target scope spans `<15` files):

1. **Register & Partition Scouts by Orthogonal Slice**:
   - Register Wave 0 scouts in `assign` (`python3 "${KUDZU_DB}" assign --db "${SWARM_DB}" --kind scout --wave 0 ...`) across orthogonal slices: affected subsystems/entrypoints, shared domain types/schemas and public barrels, test/typecheck/build commands in manifests, and shared project docs (`GLOSSARY.md`, `AGENTS.md`, `docs/specs/` when present).
2. **Persist Scout Discoveries in SQLite (`landed`, `announce`, `notes`)**:
   - Because `research` scouts run in a read-only sandbox without shell writes, pipe their returned Scout summaries into `python3 "${KUDZU_DB}" land --db "${SWARM_DB}" --json -` at the Wave 0 barrier, publish the project verification command to `announce` (`--key test_cmd`), and post concise subsystem seam facts to `notes` (`--scope <domain> --kind discovery`) so downstream runners query only their own scope.
   - **Completion Criterion**: All Wave 0 scouts are recorded in `landed`, verification commands are stored in `announce`, and scoped seam facts are indexed in `notes`.

---

## Phase 2: Maximum-Width Task Fission, Tier-0 Contract Freeze & SQLite Lease Lock

1. **Fracture the Goal Along the 5 Fission Axes**:
   - Apply the **5 Fission Axes** in [`SWARM-PROTOCOL.md`](SWARM-PROTOCOL.md) (**1. Domain Subsystem**, **2. Post-Contract 5-Tier Layer**, **3. Atomic File / Endpoint / Module Shard**, **4. Independent Verification / Edge-Case Suite**, **5. Research / Hypothesis Vector**) to break the goal into **as many parallel agent tasks as genuinely exist**.
   - **Atomic Granularity Mandate**: Keep fracturing any candidate task that touches 2+ independent files, modules, endpoints, test suites, or research vectors until each runner owns **1 atomic unit**—spawning **1 dedicated runner per independent unit** rather than batching unrelated items into coarse workers.
   - **True-Edge Rule**: Place an ordering edge `Task A -> Task B` *only* when `Task B` requires runtime output from `Task A` that cannot be defined upfront as a shared contract.
2. **Execute Tier-0 Contract Freeze (Code Mode — When Layers Share Types)**:
   - When multiple runners need shared domain types, schemas, API contracts, or stubbed barrel signatures, write and commit those minimal contracts *first* on `${SWARM_BRANCH}` (`chore(kudzu): freeze tier-0 shared contracts`) and publish a concise summary to `announce` (`python3 "${KUDZU_DB}" announce --db "${SWARM_DB}" --key tier0_contracts --stdin`) so backend, gateway, state-model, UI, and test runners execute **concurrently in Wave 1**.
3. **Register Wave Assignments & Enforce Exclusive Leases (`assign`)**:
   - Batch-register Wave `1 .. M` runners via `python3 "${KUDZU_DB}" assign --db "${SWARM_DB}" --batch-stdin`:
     - **Disjoint Path Leases (Default)**: `swarm_db.py` deterministically verifies `Lease(A) ∩ Lease(B) = ∅` within every wave (blocking exact and parent/child directory overlaps before launch). Defer shared root barrels, global routers, and manifest edits to Tier 0 or Phase 4 (`canopy_stitch` subtasks).
     - **Git Worktree Isolation (Overlapping Builds / Servers / Codegen)**: When concurrent runners require isolated builds, databases, or ports, create per-runner worktrees (`git worktree add ".kudzu/worktrees/runner-<ID>" -b "kudzu/runner-<ID>" "${SWARM_BRANCH}"`) and pass `"worktree_path"` in `assign` following [`SWARM-PROTOCOL.md`](SWARM-PROTOCOL.md).
   - **Completion Criterion**: Complete Wave DAG (`Wave 1 .. M`) is locked in `assign` with zero overlapping path leases inside any wave and Tier-0 contracts announced.

---

## Phase 3: Parallel Swarm Wave Execution, Emergent `subtasks` & Attribution

Execute `Wave 1 .. Wave M` in topological order. Launch **every runner in the active wave simultaneously in one parallel batch**:

1. **Dispatch Concurrent Runners**:
   - **Standard Session**: Issue all `invoke_subagent` calls for the active wave in a single turn (`TypeName: "self"` for file-writing or blackboard-writing runners; `TypeName: "research"` for read-only sandbox runners; assign distinct `Role` titles and fast model tiers for bounded single-shard tasks when appropriate, keeping top-tier models for complex deep-module design). For homogeneous high-fan-out batches ($15+$ shards) where `run_workflow` is available, `parallel(items, fn)` may be used.
   - **Active `/swarm` Session**: If the conversation already runs an active swarm board, shard the wave onto the board (`swarm` `action: "add"`, `tasks: [...]`).
   - Supply each runner with the **Runner Prompt Contract** from [`SWARM-PROTOCOL.md`](SWARM-PROTOCOL.md), passing the exact absolute paths `<KUDZU_DB>` and `<SWARM_DB>`. Shell-capable runners pull scoped directives via `context`, enqueue out-of-lease exports/splits via `subtask-add`, write full Before/After evidence directly to `landed`, and return **only a 2-line status receipt** to keep Orchestrator context lean.
   - Stop calling tools after dispatching the wave and wait for all runners in that wave to report back.
2. **Wave Barrier Integration, Atomic Commits & Dynamic Subtask Check**:
   - *(If any read-only `research` runners ran in the wave, batch-log their returned Before/After payloads via `python3 "${KUDZU_DB}" land --db "${SWARM_DB}" --json -`.)*
   - **Disjoint Path Lease Wave**: Verify edits stay strictly inside declared `Owned Paths`, run targeted typecheck/tests, commit each runner's owned paths atomically on `${SWARM_BRANCH}`, and attach the commit SHA + diff stats to `landed`:
     ```bash
     git add -- <runner-owned-paths> && git commit -m "<type>(<scope>): <primary task> [kudzu:runner-<ID>]"
     python3 "${KUDZU_DB}" update-commit --db "${SWARM_DB}" --repo "${REPO_ROOT}" --agent "runner-<ID>" --sha "$(git rev-parse HEAD)"
     ```
   - **Worktree Wave**: Serially rebase inside each passing runner worktree, merge onto `${SWARM_BRANCH}`, verify checks, run `update-commit`, and remove the temporary worktree and sub-branch (`git worktree remove --force` + `git branch -D`).
   - **Inspect Wave Barrier Status & Emergent `followup_shard` Subtasks**: Run `python3 "${KUDZU_DB}" status --db "${SWARM_DB}"`. If runners logged open `followup_shard` rows in `subtasks` (recursive task fission), assign and dispatch a follow-up wave (or remediate any failed runner via `send_message`) before proceeding.
   - **Completion Criterion**: All waves `1 .. M` completed, every code runner attributed to a clean commit in `landed`, and `git status --porcelain` is empty.

---

## Phase 4: Canopy Stitch & Zero-Trust Anchor Gate

1. **Drain `canopy_stitch` Subtasks (Connect All Parallel Seams)**:
   - Query `python3 "${KUDZU_DB}" subtask-list --db "${SWARM_DB}" --status open --kind canopy_stitch`.
   - Wire all queued barrel exports (`index.ts`), route/CLI/navigation registrations, dependency installs, `GLOSSARY.md` updates (when present), or unified master report sections; mark each stitched row complete (`subtask-done --id <ID>`) and commit on `${SWARM_BRANCH}` (`feat(kudzu): stitch parallel swarm seams`).
   - Remove `.kudzu/worktrees/` if any remain (`rmdir "${REPO_ROOT}/.kudzu/worktrees" 2>/dev/null || true`), keeping `${SWARM_DB}` intact for verification and Phase 5 rendering.
2. **Full Anchor Suite & Context-Isolated Verifier**:
   - Run the full repository test suite, typechecker, linter, and build command at the root of `${SWARM_BRANCH}` until `100% GREEN`.
   - For multi-subsystem or multi-wave swarms, register (`--kind verifier --wave 99`) and dispatch one fresh-context **Zero-Trust Integration Verifier** subagent ([`SWARM-PROTOCOL.md`](SWARM-PROTOCOL.md)) to confirm every parallel runner's output is wired end-to-end with zero orphaned modules and full **8-Pillar** compliance. Ensure its verdict is recorded in `landed` and resolve any flagged gap before finishing.
   - **Completion Criterion**: Full test suite, typecheck, and build pass with `0` errors, `git status --porcelain` is empty on `${SWARM_BRANCH}`, and `${BASE_BRANCH}` remains untouched at its pre-swarm commit.

---

## Phase 5: Deterministic SQLite Compilation of `kudzu-dashboard.html`

Compile `${OUT_DIR}/kudzu-dashboard.html` directly from `${SWARM_DB}` at **zero LLM HTML-generation token cost**:

1. **Render Dashboard, Archive Ledger & Clean Workspace `.kudzu/`**:
   ```bash
   python3 "${KUDZU_DB}" render-dashboard \
     --db "${SWARM_DB}" \
     --repo "${REPO_ROOT:-$(pwd)}" \
     --out "${OUT_DIR}/kudzu-dashboard.html" \
     --archive-db "${OUT_DIR}/kudzu-swarm.db" \
     --cleanup
   ```
   - `render-dashboard` enforces the **100% agent coverage guardrail** (verifying every row in `assign` has a verified Before/After entry in `landed`), pulls ground-truth Git diff totals, renders the Mermaid v11 wave topology diagram, interactive wave filters, `subtasks` stitch ledger, and per-agent Before/After delta cards, checkpoints a clean archive to `${OUT_DIR}/kudzu-swarm.db`, and removes temporary workspace `.kudzu/swarm.db*` files so zero artifacts remain in the repository.
2. **Auto-Open `${OUT_DIR}/kudzu-dashboard.html`**:
   ```bash
   open "${OUT_DIR}/kudzu-dashboard.html" 2>/dev/null || xdg-open "${OUT_DIR}/kudzu-dashboard.html" 2>/dev/null || true
   ```
   - **Completion Criterion**: Every agent spawned during the run appears in `kudzu-dashboard.html` with a verified Before and After state, workspace `.kudzu/` is cleaned up, the dashboard opens cleanly in the browser, and the final reply summarizes `${SWARM_BRANCH}`, agent count, verification proof, dashboard path, and optional `/survey` or `/tidy` follow-up.
