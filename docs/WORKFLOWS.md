# Code Gardening Workflows & Lifecycle Guide

This guide walks through the complete end-to-end software development lifecycle using the Code Gardening skill suite.

```mermaid
graph LR
    A["1. greenfield-architecture<br>(New Systems & Major Features)"] --> G["Deep Seams & Test Anchors"]
    E1["2. /espalier<br>(Minimal Trained Small Features)"] --> G
    K["3. /kudzu<br>(Max-Parallelism Agent Swarms)"] --> G
    B["4. /deforestation<br>(Legacy Code Overhauls)"] --> G
    C["5. /bushog<br>(Targeted Defect Batches)"] --> G
    H["6. /bonsai<br>(Surgical Code Pruning)"] --> G
    GH["7. /greenhouse<br>(Unit & E2E Test Suites)"] --> G
    S["8. /seed-catalog<br>(Shared Vocabulary & Docs)"] --> G
    P["9. /garden-party<br>(Progressive-Depth HTML Showcase)"] --> G
    G --> D["10. /survey<br>(PR Gen + Visual Proof + 0-Trust Review)"]
    D -->|Approved| E["11. /tidy<br>(Merge, Close Issues, Verify Deploy)"]
    E --> F["🚀 Production Deployed & Clean Repo"]
```

---

## Workflow 1: Building a New Feature or Project (`greenfield-architecture`)

1. **Context Audit & Discovery (Gate 1)**:
   - The agent inspects the repository first, then asks targeted questions covering only the unresolved gaps across the 8 Pillars and waits for your answers.
2. **Specifications & User Stories**:
   - Once answered, the agent writes `ARCHITECTURE-SPEC.md` and decomposes it into vertical User Stories with Gherkin acceptance criteria (`~/private/tmp/{project-name}/` and GitHub).
3. **Inspect the Visual HTML Dashboard (Gate 2)**:
   - The agent opens `architecture-dashboard.html` in your browser and pauses for confirmation.
   - Respond with `"Proceed"` or request adjustments.
4. **Immediate Construction**:
   - The agent scaffolds failing anchor tests (`RED`), builds deep domain modules/gateways, wires thin delivery adapters (`<30 lines`), and verifies `GREEN`.

---

## Workflow 2: Adding a Small, Controlled Feature (`/espalier`)

1. **Invoke `/espalier`** when adding a small, specific feature to an existing codebase.
2. **Existing Trellis Audit & Targeted Gap Check (Gate 1)**:
   - Inspects existing deep modules, public barrels, `GLOSSARY.md` (if present), and `package.json` to map every seam that can be reused or extended without duplicating logic. Asks clarifying questions only if business rules are genuinely ambiguous.
3. **Trellis Plan, Code Budget & Visual Dashboard (Gate 2 — Pause)**:
   - Writes `~/private/tmp/{project-name}/espalier-plan.md` detailing the **Reuse Map**, **Minimal Touch-List & LOC Budget**, **Barrel-Only Cross-Feature Access**, and **Zero Heavy Dependencies**, opens `espalier-dashboard.html`, and pauses for `"Proceed"`.
4. **Trained Construction & Bonsai Self-Prune**:
   - Scaffolds failing anchor tests (`RED`), implements the minimal diff on existing seams using flat `12 -> 3` expressions, verifies `GREEN`, and runs a Bonsai self-prune pass over `git diff` before updating the dashboard.

---

## Workflow 3: Unleashing a Maximum-Parallelism Swarm (`/kudzu`)

1. **Invoke `/kudzu`** on any large or multi-part code, migration, test, audit, or research goal.
2. **Pre-Swarm Git Snapshot, `<branch>-swarm` Isolation & SQLite Blackboard Init**:
   - Commits any uncommitted repository state on the current branch first, switches to `<current-or-given-branch>-swarm` while locking `BASELINE_SHA`, and initializes a WAL-mode 5-table SQLite blackboard (`.kudzu/swarm.db`, excluded via `.git/info/exclude`) via `skills/kudzu/scripts/swarm_db.py`.
3. **Terrain Scouting, 5-Axis Task Fission, Tier-0 Contract Freeze & Lease Lock**:
   - Launches parallel read-only scouts (recording scoped facts in `notes`), publishes frozen Tier-0 contracts to `announce`, and locks disjoint wave ownership in `assign` (deterministically rejecting overlapping file leases within any wave, or isolating via `.kudzu/worktrees/`).
4. **Parallel Runner Waves, Canopy Stitch & Zero-Token SQLite Dashboard**:
   - Executes waves concurrently—runners enqueue out-of-lease barrel/route exports or emergent sub-problems into `subtasks`, write Before/After cards directly to `landed`, and return 2-line receipts—commits each code runner atomically (`[kudzu:runner-ID]`), drains `canopy_stitch` subtasks, verifies `100% GREEN` tests, and deterministically compiles `kudzu-dashboard.html` from SQLite while archiving `kudzu-swarm.db` and cleaning `.kudzu/`.

---

## Workflow 4: Modernizing a Legacy Spaghetti Codebase (`/deforestation`)

1. **Invoke `/deforestation`**:
   - The orchestrator spawns 4 context-isolated read-only scanner subagents (Delivery, Domain, UI State, Integrations).
2. **Seam Deduplication & Modernization Plan**:
   - The orchestrator merges cross-layer findings into unified vertical seams with disjoint file scopes, writes `docs/specs/SPEC-*.md`, and opens `deforestation-dashboard.html` in your browser.
3. **Approve to Proceed (Human-in-the-Loop Gate)**:
   - The orchestrator pauses and waits for your confirmation.
4. **Tiered Swarm Fan-Out**:
   - The orchestrator dispatches parallel subagent swarms tier by tier across the Dependency DAG.
   - Workers refactor modules, write unit tests, and report back.
5. **Verification & Cutover**:
   - Full test suite and anchor checks pass, legacy dead code is deleted, and the dashboard is updated to green.

---

## Workflow 5: Clearing Bug Batches (`/bushog`)

1. **Invoke `/bushog`** with a list of issues, stack traces, or failing tests.
2. **Triage & Disjoint Worker Allocation**:
   - The orchestrator partitions bugs across $1 \dots N$ subagents with strictly non-overlapping file scopes.
3. **8-Pillars Root-Cause Rectification**:
   - Each subagent identifies the broken Pillar, writes a failing test anchor (`RED`), fixes the bug at the deep domain seam, and verifies the subsystem suite turns `GREEN`.
4. **Repository Verification & Visual Proof Dashboard**:
   - Full repository test suite passes with zero regressions, and the orchestrator opens `bushog-dashboard.html` displaying the verified root causes, Before/After diagrams, and test anchors.

---

## Workflow 6: Surgical Code & Dependency Pruning (`/bonsai`)

1. **Invoke `/bonsai`** on a target file, subsystem, PR diff, or the entire repository.
2. **Baseline & 5-Shear Audit**:
   - The orchestrator records baseline LOC, dependency sizes (`node_modules` / bundle weight), and test status, then scans for bloat across the **5 Pruning Shears** (`12 -> 3 Line` expression compression, the Deletion Test for shallow pass-throughs, deduplication, dead/zombie code purge, and `1MB Library -> 10KB Custom Capability` replacements).
3. **Test-Anchored Pruning ($1 \dots N$ Workers)**:
   - Workers lock untested public seams with characterization tests (`GREEN`), prune boilerplate and dead weight, swap oversized libraries for native runtime APIs or compact `<10KB` internal modules, and verify 100% passing tests.
4. **Dependency Uninstall, Sweep & Visual Compression Dashboard**:
   - The orchestrator uninstalls eliminated packages, purges newly orphaned exports, runs the full repository test suite, and opens `bonsai-dashboard.html` showing net lines removed, library MB/KB saved, and Before/After code comparisons.

---

## Workflow 7: Unit & End-to-End Test Engineering (`/greenhouse`)

1. **Invoke `/greenhouse`** on any repository, subsystem, or user journey needing unit and/or E2E tests.
2. **Framework Scan & Best-Fit Provisioning**:
   - Inspects manifests and configs for existing unit and E2E test harnesses (`Vitest`, `Playwright`, `pytest`, `go test`, `cargo test`, etc.). When both exist, runs a baseline pass immediately; when either or both are missing, researches the best-fit stack for the project's runtime and E2E surface (Web Browser, Headless API, or CLI Binary), confirms new dependency installs, and bootstraps smoke-verified configs.
3. **High-Value Unit Suites & Zero-Flake E2E Journeys**:
   - Authors public-seam unit tests across the 4-Quadrant Matrix (happy paths, boundary inputs, fail-closed auth/tenant/invariant rejections, and idempotency/fault recovery) with independent literal oracles and zero self-mocking, alongside user-centric E2E critical journeys using resilient locators and auto-retrying assertions (`0` hardcoded sleeps).
4. **Repeat-Run Flake Check & Visual Confidence Dashboard**:
   - Runs full coverage and multi-pass E2E flake checks (`0%` flaky), quarantines any uncovered latent production bugs without encoding broken behavior as truth, and opens `greenhouse-dashboard.html`.

---

## Workflow 8: Shared Vocabulary, Semantic Renames & Documentation Synthesis (`/seed-catalog`)

1. **Invoke `/seed-catalog`** on an existing or newly architected repository.
2. **Terminology, Identifier & Seam Inventory**:
   - The orchestrator scans schemas, domain modules, routes, gateways, state models, exported functions/classes/files, and existing docs/specs to uncover synonym drift (e.g., *Tenant* vs. *Workspace* vs. *Account*), vague module labels, and opaque identifiers (`utils.ts`, `processData()`).
3. **Canonical Vocabulary & Semantic Rename Catalog (`GLOSSARY.md`)**:
   - Creates or updates `GLOSSARY.md` with three sections: **Domain Ubiquitous Language** (with `_Avoid_:` synonym bans), the **Deep Module, Subsystem & Seam Catalog** mapping each module to its 5-Tier Seam role, and **Semantic Rename Recommendations** proposing clearer names for functions, classes, and files.
4. **Core Documentation Overhaul & Verification**:
   - Creates or updates `README.md`, `AGENTS.md` / `CLAUDE.md`, and `docs/`, verifies 100% of file paths, scripts, and canonical terms on disk (`0` phantom links), opens `seed-catalog-dashboard.html` in your browser, and **pauses for confirmation** before executing any approved code renames in Phase 6.

---

## Workflow 9: Progressive-Depth Codebase Showcase (`/garden-party`)

1. **Invoke `/garden-party`** when presenting a codebase to business executives, clients, product managers, or engineering teams.
2. **Codebase & Pipeline Discovery**:
   - The orchestrator inspects entrypoints, domain modules, external gateways, and—if present—`GLOSSARY.md` and `docs/specs/`, tracing end-to-end `Input -> Processing -> Output` function pipelines.
3. **4-Tier Progressive Altitude Compilation (`garden-party-showcase.html`)**:
   - **Tier 1 (Top 1/3 — The Lawn)**: Pure plain-English business mission, value/trust KPIs, and ecosystem diagram (`0%` code/jargon).
   - **Tier 2 (Upper-Mid — The Pathways)**: Core business capabilities (*Trigger $\rightarrow$ Automated Safeguards $\rightarrow$ Outcome*) and user journey flowcharts.
   - **Tier 3 (Lower-Mid — The Greenhouse)**: 5-Tier Deep Seam architecture diagram and subsystem ownership matrix.
   - **Tier 4 (Bottom 1/3 — The Roots)**: Function-level **`Input → Processing → Output`** traces, sequence diagrams, and collapsible code inspectors with exact `file:line` citations.
4. **Verification & Auto-Open**:
   - Verifies `0` hallucinated file/function citations and opens `garden-party-showcase.html` in your browser.

---

## Workflow 10: Quality Gate, Visual UI Proof & PR Review (`/survey`)

1. **Invoke `/survey`** on completed work (from any skill or standalone branch).
2. **Temporary Playwright Before/After Visual Proof (When UI Work Is Present)**:
   - Whenever changed files touch UI views, components, routes, styles, or HTML surfaces, runs a temporary Playwright script against both the current branch (`After`) and a detached `MERGE_BASE` worktree (`Before`), saves `before-*.png` and `after-*.png`, and tears down all temporary scripts/worktrees so `git status` stays clean.
3. **PR Compilation**:
   - Extracts git diff, embeds the Before/After Visual UI Proof table (or marks `N/A — Non-UI Change`), links originating specs/tickets (when present) or campaign deliverables, and creates a 100% checkable Acceptance Criteria matrix in `PR-DRAFT.md`.
4. **0-Trust Adversarial Code & Pixel Review**:
   - Spawns an independent subagent with a zero-trust mandate that inspects both the code diff and the captured Before/After PNG screenshots against `REVIEW-RUBRIC.md` (visual fidelity, 8 Pillars, `GLOSSARY.md` vocabulary alignment, and campaign gates).
   - Emits a structured verdict (`APPROVED`, `REQUEST_CHANGES`, `BLOCKING_VETO`), hosts UI screenshots on an unmerged `pr-assets/*` branch so images render inline without polluting the merged branch diff, and publishes the GitHub PR.

---

## Workflow 11: Release & Lifecycle Closure (`/tidy`)

1. **Invoke `/tidy`** once a PR is approved.
2. **Pre-Merge Health Check**: Verifies CI/CD checks and tree cleanliness.
3. **Merge & Clean**: Merges PR (Squash/Rebase) and deletes the feature branch.
4. **Close Issues & Specs (When Present)**: Updates referenced GitHub Issues/tickets and local `SPEC-*` / `US-*` files to `Closed` / `COMPLETED` (or skips cleanly if none exist).
5. **Project Board (When Present)**: Moves cards to `Done`.
6. **Deployment Check**: Watches build pipeline, verifies HTTP 200 health check, and outputs a release summary.
