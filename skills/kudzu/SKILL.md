---
name: kudzu
description: Maximum-parallelism multi-agent swarm execution with pre-swarm git commit isolation (<branch>-swarm) and a per-agent Before/After HTML dashboard. Use when fanning out a large or multi-part code, migration, test, audit, or research task across as many parallel agents as possible, or running /kudzu.
---

# Kudzu (`/kudzu`)

Unleash a maximum-width swarm of autonomous **Runners** that fracture a goal along every true independence seam, execute waves concurrently, stitch and verify the integrated result, and present a self-contained HTML dashboard cataloging every agent's primary task and exact **Before vs. After** delta. For repository code work, `/kudzu` snapshots the starting working tree first and isolates all swarm mutations onto a dedicated `<branch>-swarm` branch.

Read [`SWARM-PROTOCOL.md`](SWARM-PROTOCOL.md) for the **6 Swarm Engineering Laws**, the **5 Fission Axes**, subagent prompt contracts, and the `kudzu-dashboard.html` per-agent Before/After template. For code tasks, read [`../greenfield-architecture/PILLARS.md`](../greenfield-architecture/PILLARS.md) for the **8 Pillars** and [`../greenfield-architecture/DASHBOARD-STYLE.md`](../greenfield-architecture/DASHBOARD-STYLE.md) for plain-English HTML and Mermaid rendering rules.

```mermaid
graph TD
    Start["Incoming Goal (Code or Non-Code)"] --> Iso["Phase 0: Commit Pre-Swarm Baseline & Branch {branch}-swarm"]
    Iso --> Scout["Phase 1: Parallel Read-Only Terrain Scouts (Wave 0)"]
    Scout --> Fission["Phase 2: 5-Axis Atomic Task Fission & Tier-0 Contract Freeze"]
    Fission --> Waves["Phase 3: Maximum-Width Parallel Runner Waves (1..M) + Per-Runner Commits"]
    Waves --> Stitch["Phase 4: Canopy Stitch & Zero-Trust Anchor Gate (100% GREEN)"]
    Stitch --> Dash["Phase 5: Render & Auto-Open kudzu-dashboard.html (Per-Agent Before/After)"]
```

---

## Phase 0: Mode Detection & Pre-Swarm Git Isolation

1. **Classify Execution Mode**:
   - **Code Mode**: Any task creating, modifying, refactoring, migrating, testing, or deleting files inside a Git repository. Execute steps 2–3 below before touching project files.
   - **Non-Code Mode**: Pure research, competitive/literature synthesis, multi-angle investigation, or work outside a Git repository with zero repository mutations. Skip steps 2–3, initialize the **Swarm Agent Ledger**, and proceed to Phase 1.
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
   - **Completion Criterion**: `git status --porcelain` is empty, `HEAD` sits on `${SWARM_BRANCH}`, `${BASE_BRANCH}` holds the untouched pre-swarm snapshot, and `BASELINE_SHA` is recorded.

---

## Phase 1: Parallel Terrain Scouting (`Wave 0`)

Keep the Orchestrator context focused on graph planning and integration by delegating discovery across $2 \dots K$ concurrent read-only `research` scouts in a single parallel batch (inspect directly only when the entire target scope spans `<15` files):

1. **Partition Scouts by Orthogonal Slice**:
   - Assign each scout a distinct slice: affected subsystems/entrypoints, shared domain types/schemas and public barrels, test/typecheck/build commands in project manifests, and shared project docs (`GLOSSARY.md`, `AGENTS.md`, `docs/specs/` when present).
2. **Log Scouts in the Swarm Agent Ledger**:
   - Record each scout's `Agent ID`, `Role`, `Wave 0 (Scout)`, `Primary Task`, `Before State` (*unmapped terrain / unresolved question*), and `After State` (*concrete file map, seam contracts, or baseline facts discovered*).
   - **Completion Criterion**: All affected files, shared interface boundaries, canonical `GLOSSARY.md` terms (when present), and verification commands are inventoried.

---

## Phase 2: Maximum-Width Task Fission & Tier-0 Contract Freeze

1. **Fracture the Goal Along the 5 Fission Axes**:
   - Apply the **5 Fission Axes** in [`SWARM-PROTOCOL.md`](SWARM-PROTOCOL.md) (**1. Domain Subsystem**, **2. Post-Contract 5-Tier Layer**, **3. Atomic File / Endpoint / Module Shard**, **4. Independent Verification / Edge-Case Suite**, **5. Research / Hypothesis Vector**) to break the goal into **as many parallel agent tasks as genuinely exist**.
   - **Atomic Granularity Mandate**: Keep fracturing any candidate task that touches 2+ independent files, modules, endpoints, test suites, or research vectors until each runner owns **1 atomic unit** (1 cohesive module, 1 route/endpoint vertical, 1 test suite, or 1 focused investigation angle)—spawning **1 dedicated runner per independent unit** rather than batching unrelated items into coarse workers.
   - **True-Edge Rule**: Place an ordering edge `Task A -> Task B` *only* when `Task B` requires runtime output from `Task A` that cannot be defined upfront as a shared contract. Every runner must own a distinct, checkable deliverable delta.
2. **Execute Tier-0 Contract Freeze (Code Mode — When Layers Share Types)**:
   - When multiple runners need shared domain types, schemas, API contracts, or stubbed barrel signatures, write and commit those minimal contracts *first* on `${SWARM_BRANCH}` (`chore(kudzu): freeze tier-0 shared contracts`) so backend, gateway, state-model, UI, and test runners execute **concurrently in Wave 1** rather than waiting in sequence.
3. **Bind Exclusive Isolation Leases (`1 Runner : 1 Task : 1 Lease`)**:
   - **Disjoint Path Leases (Default)**: Assign every concurrent runner in a wave a non-overlapping `Owned Paths` set (`Lease(A) ∩ Lease(B) = ∅`). Defer shared root barrels, global routers, and package manifest edits to Tier 0 or Phase 4.
   - **Git Worktree Isolation (Overlapping Builds / Servers / Codegen)**: When concurrent runners require isolated builds, databases, ports, or overlapping peripheral files, add `.kudzu/` to `.git/info/exclude` and create per-runner worktrees (`git worktree add ".kudzu/worktrees/runner-<ID>" -b "kudzu/runner-<ID>" "${SWARM_BRANCH}"`) following [`SWARM-PROTOCOL.md`](SWARM-PROTOCOL.md).
   - **Completion Criterion**: Complete Wave DAG (`Wave 1 .. M`) maximizes concurrent width with zero overlapping file leases inside any wave and Tier-0 contracts committed.

---

## Phase 3: Parallel Swarm Wave Execution & Per-Runner Attribution

Execute `Wave 1 .. Wave M` in topological order. Launch **every runner in the active wave simultaneously in one parallel batch**:

1. **Dispatch Concurrent Runners**:
   - **Standard Session**: Issue all `invoke_subagent` calls for the active wave in a single turn (`TypeName: "self"` for file-writing runners, `TypeName: "research"` for read-only analysis/synthesis runners; assign distinct `Role` titles and use fast model tiers for bounded single-shard tasks when appropriate, keeping top-tier models for complex deep-module design). For homogeneous high-fan-out batches ($15+$ shards) where `run_workflow` is available, `parallel(items, fn)` with a fault-trapping JSON schema may be used.
   - **Active `/swarm` Session**: If the conversation already runs an active swarm board, shard the wave onto the board (`swarm` `action: "add"`, `tasks: [...]`).
   - Supply each runner with the corresponding **Runner Prompt Contract** from [`SWARM-PROTOCOL.md`](SWARM-PROTOCOL.md), requiring **8-Pillar** deep seams, `/bonsai` `12 -> 3 line` conciseness, targeted test verification, and the structured **Before / After Ledger Payload**.
   - Stop calling tools after dispatching the wave and wait for all runners in that wave to report back.
2. **Wave Barrier Integration & Per-Runner Atomic Commits (Code Mode)**:
   - **Disjoint Path Lease Wave**: Verify edits stay strictly inside declared `Owned Paths`, run targeted typecheck/tests, and commit each runner's owned paths atomically on `${SWARM_BRANCH}`:
     ```bash
     git add -- <runner-owned-paths> && git commit -m "<type>(<scope>): <primary task> [kudzu:runner-<ID>]"
     ```
     Record each runner's commit SHA (`<RUNNER_SHA>`) and confirm `git status --porcelain` is empty after committing all runners in the wave.
   - **Worktree Wave**: Serially rebase and merge each passing worktree branch onto `${SWARM_BRANCH}` one by one, re-verifying checks after each integration, recording `<RUNNER_SHA>`, and removing the temporary worktree and sub-branch (`git worktree remove --force` + `git branch -D`).
   - **Fault Remediation**: If a runner hits a test/type failure or integration collision, resume that runner via `send_message` (or apply a focused barrier fix) until green before launching the next wave.
   - **Completion Criterion**: All waves `1 .. M` completed, every code runner attributed to a clean commit on `${SWARM_BRANCH}`, and every agent's Before/After state recorded in the Swarm Agent Ledger.

---

## Phase 4: Canopy Stitch & Zero-Trust Anchor Gate

1. **Canopy Stitch (Connect All Parallel Seams)**:
   - Wire shared integration points reserved from parallel waves: public subsystem barrels (`index.ts`), route/CLI/navigation registrations, dependency installs, `GLOSSARY.md` updates (when present), or unified master report assembly for non-code swarms. Commit any code stitch on `${SWARM_BRANCH}` (`feat(kudzu): stitch parallel swarm seams`).
   - Clean up `.kudzu/` if temporary worktrees were created.
2. **Full Anchor Suite & Context-Isolated Verifier**:
   - Run the full repository test suite, typechecker, linter, and build command at the root of `${SWARM_BRANCH}` until `100% GREEN`.
   - For multi-subsystem or multi-wave swarms, dispatch one fresh-context **Zero-Trust Integration Verifier** subagent ([`SWARM-PROTOCOL.md`](SWARM-PROTOCOL.md)) to confirm every parallel runner's output is wired end-to-end with zero orphaned modules, zero broken imports, and full **8-Pillar** compliance. Log the Verifier in the Swarm Agent Ledger and resolve any flagged gap before finishing.
   - **Completion Criterion**: Full test suite, typecheck, and build pass with `0` errors, `git status --porcelain` is empty on `${SWARM_BRANCH}`, and `${BASE_BRANCH}` remains untouched at its pre-swarm commit.

---

## Phase 5: Per-Agent Before/After HTML Dashboard (`kudzu-dashboard.html`)

Set `PROJECT_NAME` (`basename "$(git rev-parse --show-toplevel 2>/dev/null || pwd)"`) and `OUT_DIR="$HOME/private/tmp/${PROJECT_NAME}"`.

1. **Extract Ground-Truth Per-Agent Deltas**:
   - For code tasks, ground every runner's Before and After evidence in real Git state (`git show <RUNNER_SHA> --stat`, `git show ${BASELINE_SHA}:<file>` for prior state vs. final file on `${SWARM_BRANCH}`, and `git diff ${BASELINE_SHA}...HEAD --shortstat` for campaign totals).
2. **Render & Auto-Open `${OUT_DIR}/kudzu-dashboard.html`**:
   - Compile the self-contained HTML dashboard following [`SWARM-PROTOCOL.md`](SWARM-PROTOCOL.md) and [`../greenfield-architecture/DASHBOARD-STYLE.md`](../greenfield-architecture/DASHBOARD-STYLE.md) (plain English, zero academic jargon, Tailwind CSS + Mermaid v11 ESM):
     - **Executive Swarm Scorecard & Git Isolation Banner**: Completed goal, total agents dispatched, wave count & peak concurrency, source branch (`${BASE_BRANCH}` @ `${BASELINE_SHA}`), isolated swarm branch (`${SWARM_BRANCH}` @ `HEAD`), total files/LOC delta, and `100% GREEN` suite badge.
     - **Swarm Fission & Wave Execution DAG (`<pre class="mermaid">`)**: Visual flowchart showing how the goal fanned out across scouts, Tier-0 contract freeze, parallel runner waves, canopy stitch, and verification.
     - **Interactive Agent Roster Table & Wave Filter**: Scannable table of all `1 .. N` agents with wave filter pills, primary task, owned scope, status badge, and anchor jump links (`#agent-01 .. #agent-N`).
     - **Per-Agent `Before State` vs. `After State` Cards (1 Card per Swarm Agent)**:
       - Header with `Agent ID`, `Role`, `Wave`, commit `<RUNNER_SHA>` (code runners), owned files (`+added / -removed`), and plain-English **Primary Task**.
       - **2-Column Side-by-Side `BEFORE STATE` vs. `AFTER STATE` Grid**: Exact baseline state before that agent ran vs. verified post-change state, plain-English *Why this helps* bullets, `<pre class="mermaid">` structural seam delta (when architectural), grounded code/artifact excerpts, and passing verification proof.
   - Open the dashboard automatically:
     ```bash
     open "${OUT_DIR}/kudzu-dashboard.html" 2>/dev/null || xdg-open "${OUT_DIR}/kudzu-dashboard.html" 2>/dev/null || true
     ```
   - **Completion Criterion**: Every agent spawned during the run appears in `kudzu-dashboard.html` with a verified Before and After state, the dashboard opens cleanly in the browser, and the final reply summarizes the `${SWARM_BRANCH}` branch, agent count, verification proof, dashboard path, and optional `/survey` or `/tidy` follow-up.
