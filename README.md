# 🌿 Code Gardening

> **A Complete Agentic Software Engineering Suite for Greenfield Architecture, Controlled Small-Feature Additions, Maximum-Parallelism Agent Swarms, Legacy De-Spaghettiing, Surgical Code Pruning, Unit & E2E Test Engineering, Shared Vocabulary & Documentation, Progressive-Depth Executive Showcases, Bug Clearing, 0-Trust Visual & Code Review, and Release Finalization.**

[![License: MIT](https://img.shields.io/badge/License-MIT-emerald.svg)](LICENSE)
[![Architecture: 8-Pillars](https://img.shields.io/badge/Architecture-8--Pillars-blue.svg)](docs/ARCHITECTURAL-PRINCIPLES.md)
[![Agentic: Subagent Swarms](https://img.shields.io/badge/Agentic-Subagent--Swarms-indigo.svg)](docs/WORKFLOWS.md)
[![Dashboards: Plain English HTML](https://img.shields.io/badge/Dashboards-Plain--English--HTML-amber.svg)](README.md#dual-audience-documentation)

---

## 📖 Executive Summary

When AI agents and software engineers build or refactor code reactively, systems frequently collapse into **20+ cycles of endless patching**—mixing database queries, UI state, authorization checks, and third-party API calls inside monolithic components and route handlers.

**Code Gardening** is a battle-tested suite of 11 autonomous engineering skills designed to:
1. **Plant Clean Systems from Day 1**: Interrogate humans upfront across 8 architectural pillars to construct deep, modular systems with zero rework.
2. **Train Small Features with Espalier**: Add small, specific features to existing codebases along existing seams using a strict minimal-code budget, barrel-only cross-feature reuse (zero duplication), and a Bonsai self-prune pass.
3. **Blanket Goals in Parallel with Kudzu**: Commit pre-swarm state, isolate code work on a `<branch>-swarm` branch, coordinate agents asynchronously through a zero-dependency **5-table SQLite blackboard** (`announce`, `assign`, `notes`, `subtasks`, `landed`), freeze shared contracts upfront, fracture any large task into as many parallel agent runners as possible, and deterministically compile a per-agent **Before vs. After** HTML dashboard.
4. **Clear Legacy Overgrowth**: Systematically modernize legacy spaghetti codebases in a single campaign using context-isolated scanner agents and parallel subagent swarms.
5. **Mow Defect Patches**: Triage and resolve bug batches at their architectural root cause using deterministic red-to-green test anchors.
6. **Prune & Compress with Bonsai**: Surgically eliminate dead code, collapse shallow pass-through wrappers, shorten verbose 12-line ceremony into idiomatic 3-line expressions, and replace bloated 1MB libraries with reusable <10KB custom capabilities.
7. **Cultivate Unit & E2E Tests in the Greenhouse**: Scan for existing test frameworks (or research and provision the best-fit Unit and E2E harnesses when absent), then write mutation-sensitive public-seam unit suites and zero-flake end-to-end user journeys without coverage theater.
8. **Catalog the Shared Vocabulary & Docs**: Establish a canonical ubiquitous language (`GLOSSARY.md`) for every domain entity and 5-Tier seam, propose semantic renames for vague functions/classes/files, and synthesize verified `README.md` and `AGENTS.md` docs.
9. **Host the Garden Party Showcase**: Dress up the codebase in a single-page HTML showcase (`garden-party-showcase.html`) that starts with a pure business overview in the top third and progressively scrolls down into architecture diagrams and function-level `Input → Processing → Output` data flows.
10. **Survey with Zero Trust & Visual Proof**: Generate 100% traceable Pull Requests—capturing automated Before/After screenshots via temporary Playwright tests whenever UI surfaces are touched—and submit both code and pixels to a ruthless, adversarial 0-trust reviewer.
11. **Tidy the Release**: Merge PRs, close issues with resolution comments, advance project boards, and verify production deployments.

---

## 🛠️ The 11-Skill Lifecycle Suite

```mermaid
graph LR
    A["1. greenfield-architecture<br>(Planting New Systems)"] --> G["Deep Seams & Test Anchors"]
    E1["2. /espalier<br>(Minimal Trained Small Features)"] --> G
    K["3. /kudzu<br>(Max-Parallelism Agent Swarms)"] --> G
    B["4. /deforestation<br>(Clearing Legacy Forest)"] --> G
    C["5. /bushog<br>(Targeted Defect Batches)"] --> G
    H["6. /bonsai<br>(Surgical Code Pruning)"] --> G
    GH["7. /greenhouse<br>(Unit & E2E Test Suites)"] --> G
    S["8. /seed-catalog<br>(Shared Vocabulary & Docs)"] --> G
    P["9. /garden-party<br>(Executive-to-Function HTML Tour)"] --> G
    G --> D["10. /survey<br>(PR Gen + Visual Proof + 0-Trust Review)"]
    D -->|Approved| E["11. /tidy<br>(Merge, Close Issues, Verify Deploy)"]
    E --> F["🚀 Production Deployed & Clean Repo"]
```

| Skill | Invocation | Primary Role | Core Mechanism & Deliverables |
| :--- | :--- | :--- | :--- |
| **`greenfield-architecture`** | Natural / Slash | **Day-1 Architecture** | 8-Pillar upfront interrogation → Decomposed User Stories → Auto-opened visual HTML dashboard → **Mandatory Pause Gate** → Deep module construction. |
| **`espalier`** | `/espalier` | **Minimal Small Features** | Reuse-before-build Trellis Plan & LOC budget → Barrel-only cross-feature access → **Mandatory Pause Gate** → Red → Green → **Bonsai Self-Prune**. |
| **`kudzu`** | `/kudzu` | **Max-Parallelism Agent Swarms** | Pre-swarm baseline commit & `<branch>-swarm` branch → 5-table SQLite blackboard (`announce`, `assign`, `notes`, `subtasks`, `landed`) → Tier-0 contract freeze & 5-Axis task fission → Parallel runner waves → **Zero-token SQLite-compiled Before/After HTML Dashboard**. |
| **`deforestation`** | `/deforestation` | **Brownfield Modernization** | Context-isolated scanners → Self-contained specs (`docs/specs/`) → Auto-opened visual HTML dashboard → **Mandatory Pause Gate** → **Parallel Subagent Swarms**. |
| **`bushog`** | `/bushog` | **Targeted Defect Clearing** | $1 \dots N$ parallel subagents → 8-Pillar root-cause fix → Auto-opened visual HTML defect dashboard → **Red → Green test anchors**. |
| **`bonsai`** | `/bonsai` | **Surgical Code & Dependency Pruning** | 5 Pruning Shears (`12 -> 3 line` compression, Deletion Test, `1MB lib -> 10KB module`) → Characterization anchors → **Net-negative footprint & HTML dashboard**. |
| **`greenhouse`** | `/greenhouse` | **Unit & E2E Test Engineering** | Existing harness scan (or best-fit Unit + E2E framework provisioning) → 4-Quadrant mutation-sensitive unit tests & zero-flake E2E journeys → **Repeat-run flake gate & HTML dashboard**. |
| **`seed-catalog`** | `/seed-catalog` | **Shared Vocabulary, Renames & Core Docs** | Canonical `GLOSSARY.md` (Domain Terms + 5-Tier Seam Catalog + Semantic Rename Proposals) → Verified `README.md` & `AGENTS.md` → **Mandatory Pause Gate** before code renames. |
| **`garden-party`** | `/garden-party` | **Executive-to-Engineering HTML Tour** | 4-Tier Progressive Altitude Scroll (`Top 1/3 Business Lawn` → `User Pathways` → `5-Tier Architecture` → **`Input -> Processing -> Output` Function Traces**). |
| **`survey`** | `/survey` | **0-Trust Review Gate & PR** | Acceptance criteria traceability matrix + **temporary Playwright Before/After UI screenshots** → **Ruthless 0-trust adversarial reviewer subagent** auditing code, pixels, 8 Pillars, and campaign gates. |
| **`tidy`** | `/tidy` | **Release & Lifecycle Closure** | Automated PR merge → Issue/spec closure (when present) → Project board update → **Live deployment health verification**. |

> **No Silos, No Hard Dependencies**: Every skill in the suite runs **100% standalone** on any repository without requiring prior Code Gardening files—and automatically recognizes and honors shared artifacts (`GLOSSARY.md`, `docs/specs/SPEC-*.md`, `PRUNING-PATTERNS.md`) whenever they are present.

---

## 🚀 Quick Start & Installation

Clone the repository and run the automated installer:

```bash
# Clone the repository
git clone https://github.com/your-username/code-gardening.git ~/code/code-gardening
cd ~/code/code-gardening

# Run the installation script (installs the 11 proven core skills)
./install.sh

# Optional: pass --experimental to also install experimental/* incubator skills
./install.sh --experimental
```

The installer automatically links or copies all skills into your local agent environment (`~/.gemini/config/skills/`, Claude Code, or Antigravity).

---

## 🏛️ The 8 Pillars of Greenfield Architecture

Every skill in Code Gardening is anchored in **8 Technology-Agnostic Architectural Laws** derived from real-world codebase modernizations:

```mermaid
graph LR
    P1["1. Entities & Cardinality"] --> P2["2. Invariants & Lifecycle"]
    P2 --> P3["3. External Boundaries"]
    P3 --> P4["4. Authorization & Tenancy"]
    P4 --> P5["5. State & Interaction"]
    P5 --> P6["6. Locality & Subsystems"]
    P6 --> P7["7. Projections & Caching"]
    P7 --> P8["8. Anchor Quality Gates"]
```

1. **Domain Entities, Relationships & Cardinality**: Explicit entity typing with zero `any` or ambiguous nullability. Composite aggregate projections eliminate N+1 queries.
2. **Invariants, Compliance & Lifecycle Transitions**: Business rules and audit retention are guaranteed by **Deep Domain Repositories** that automatically execute relational cascades and revision snapshots inside transactions.
3. **External Boundaries & Anti-Corruption Gateways**: Third-party APIs (Stripe, HubSpot, S3, CRMs) are isolated behind authoritative **Gateway classes** with built-in retry policies, PII masking, and mock test drivers.
4. **Authorization & Declarative Policy Guards**: Security is enforced through higher-order wrappers (`withRole()`, `SessionGuard.withAdmin()`) that fail closed and record audit events.
5. **Headless State Models & Pure Presentation**: State machines, form validation, and dirty tracking live in **headless hooks/models**, keeping UI and CLI components purely declarative.
6. **Code Locality & Subsystem Barrels**: Single-consumer code lives with its caller (`app/<route>/`). Shared capabilities live in grouped domain subsystems with explicit `index.ts` barrel facades.
7. **Query Projections & Performance Caching**: High-traffic read paths use unified projection engines to prevent metric drift and redundant recalculation.
8. **Deterministic Anchor Truths**: Automated test suites assert hard architectural constraints (100% Zero-Storage in delivery routes, coverage $\ge 85\%$, zero circular dependencies) from Day 1.

---

## 📊 Dual-Audience Documentation Philosophy

Code Gardening bridges the gap between machine execution and human oversight:

```mermaid
graph TD
    subgraph "For AI Agents: Machine-Actionable Markdown"
        A1["Authoritative Specs (docs/specs/ & ~/private/tmp/)"]
        A2["User Stories with Gherkin Acceptance Criteria"]
        A3["Dependency DAGs & Strict Subagent Contracts"]
    end

    subgraph "For Humans: Visual, Interactive HTML Dashboards"
        H1["architecture-dashboard.html (Blueprints & Stories)"]
        H1E["espalier-dashboard.html (Trellis Reuse & Code Budget)"]
        H1K["kudzu-dashboard.html (Per-Agent Before/After Swarm Ledger)"]
        H2["deforestation-dashboard.html (Before/After Seams)"]
        H3["bushog-dashboard.html (8-Pillar Defect Proofs)"]
        H4["bonsai-dashboard.html (Net-Negative LOC & Pruning Proofs)"]
        H4G["greenhouse-dashboard.html (Unit & E2E Confidence Map)"]
        H5["seed-catalog-dashboard.html (Shared Vocabulary & Seam Map)"]
        H6["garden-party-showcase.html (Business-to-Function Scroll Tour)"]
    end

    A1 -->|Compiled & Plain-English Translated| H1
    A2 -->|Rendered In| H1
    A3 -->|Visualized In| H2
```

### Plain English Translation Standard
All human-facing HTML dashboards avoid academic jargon and state problems and solutions in plain language:

| Jargon (Avoided in Dashboards) | Plain English Translation (Enforced) |
| :--- | :--- |
| *"Leaky abstraction with direct persistence coupling"* | **"The web page talks directly to the database instead of using a dedicated data manager."** |
| *"Shotgun surgery across shallow adapters"* | **"Changes to one feature force us to edit 5 different files instead of just one."** |
| *"Monolithic presentation component with entangled state dispatch"* | **"One giant 600-line screen is handling visual layout, button clicks, data fetching, and error popups all at once."** |
| *"Enforce immutable provenance snapshots within transactional boundary"* | **"Automatically saves a revision history record whenever a post is updated so nothing is lost."** |
| *"Higher-order declarative policy interception"* | **"A single security check that automatically blocks non-admin users before running actions."** |
| *"Transitive dependency bloat with sub-1% symbol utilization"* | **"We installed a 1.4MB library just to format a date that a 15-line helper handles natively."** |

---

## 🕹️ Deep-Dive Command Reference

### 1. `greenfield-architecture` (Planting from Day 1)
- **When to use**: Starting a new repository, major feature, or microservice.
- **Workflow**:
  1. Audits existing repository context and interrogates the human only on unresolved gaps across the 8 Pillars (**Gate 1: Wait for Answers**).
  2. Decomposes the blueprint into `ARCHITECTURE-SPEC.md` and vertical User Stories with Gherkin acceptance criteria.
  3. Publishes tracking files to `~/private/tmp/{project-name}/` and GitHub.
  4. Automatically opens `architecture-dashboard.html` in your browser.
  5. **Pauses for Human Confirmation (Gate 2)** before writing production code.
  6. Implements anchor tests, deep modules, gateways, and thin adapters.

### 2. `/espalier` (Controlled, Minimal-Code Small Features)
- **Description**: Controlled, minimal-code feature addition combining `greenfield-architecture`'s **8-Pillar** upfront planning with `/bonsai`'s conciseness and strict cross-feature coupling boundaries. Like training a fruit tree to grow flat along an existing trellis, `/espalier` extends existing deep seams, accesses peer features strictly through public barrels only when needed to eliminate duplication, and self-prunes its diff before finishing.
- **When to use**: Adding a small, specific feature to an existing codebase without bloat, copy-pasted logic, or unnecessary new abstractions, or running `/espalier`.
- **The 5 Espalier Laws (`skills/espalier/TRELLIS-RULES.md`)**:
  1. **Reuse Before Build**: Extend existing deep modules/repositories/guards rather than creating parallel helpers or shallow wrappers.
  2. **Minimal Cross-Feature Access**: Import other features strictly through public barrels (`index.ts`) only when it directly prevents duplicating logic—zero deep internal imports or circular deps.
  3. **Minimal Code Budget (`12 -> 3` From Line 1)**: Write flat guard clauses, lookup maps, and declarative pipelines on the first pass; keep adapters `<30 lines`.
  4. **Zero-Bloat Dependency Gate**: Use existing dependencies, native runtime APIs, or `<10KB` custom helpers—never pull in a `1MB` library for a small feature.
  5. **Prune-as-You-Grow Diff Audit**: After tests turn `GREEN`, run a Bonsai self-prune pass over `git diff` to shave off any accidental ceremony.
- **Workflow**:
  1. Maps the existing trellis (reusable seams, public barrels, `GLOSSARY.md` when present) and asks clarifying questions only if business rules are ambiguous (**Gate 1**).
  2. Writes a compact 1-page Trellis Plan (`espalier-plan.md`) with a Reuse Map and LOC Budget, opens `espalier-dashboard.html`, and **pauses for Human Confirmation (Gate 2)**.
  3. Writes failing anchor tests (`RED`), implements the minimal diff strictly within the Touch-List, confirms `GREEN`, runs a Bonsai self-prune audit, and updates `espalier-dashboard.html` with final `git diff --stat` proof.

### 3. `/kudzu` (Maximum-Parallelism Autonomous Agent Swarms)
- **Description**: Maximum-parallelism multi-agent swarm orchestrator for large or multi-faceted code and non-code goals. Like fast-growing kudzu sending out dozens of runners simultaneously across open ground, `/kudzu` snapshots pre-swarm repository state, isolates work on a `<branch>-swarm` branch, coordinates runners through a zero-dependency **5-table SQLite blackboard** (`announce`, `assign`, `notes`, `subtasks`, `landed`), freezes shared Tier-0 contracts upfront to defeat sequential bottlenecks, fractures the task into as many parallel agent runners as possible, and deterministically compiles a per-agent **Before vs. After** visual HTML dashboard (`kudzu-dashboard.html`) at zero LLM HTML-token cost.
- **When to use**: Fanning out a multi-subsystem build, repository-wide migration, test coverage blitz, multi-angle audit, or deep research synthesis across maximum concurrent agents, or running `/kudzu`.
- **The 7 Swarm Engineering Laws (`skills/kudzu/SWARM-PROTOCOL.md`)**:
  1. **Hierarchical Planner $\rightarrow$ Bounded Runners $\rightarrow$ Deterministic Integrator**: Separates planning/integration from isolated execution with zero lateral runner cross-talk.
  2. **5-Axis Atomic Task Fission**: Splits work across domain subsystems, post-contract 5-Tier layers, atomic file/endpoint shards, verification suites, and research vectors (`1 runner per atomic unit`).
  3. **Tier-0 Contract Freeze**: Commits shared interfaces/types upfront so backend, gateway, state-model, UI, and test runners execute concurrently in Wave 1.
  4. **Disjoint Path Leases & `.kudzu/worktrees/` Isolation**: Enforces non-overlapping wave leases in SQLite (`assign`) to guarantee zero write collisions across parallel runners.
  5. **Per-Runner Atomic Attribution**: Attributes each code runner to a clean commit (`[kudzu:runner-ID]`) on `<branch>-swarm` for deterministic Before/After diffs and surgical rollback.
  6. **Canopy Stitch & Zero-Trust Verification**: Drains queued barrel/router `canopy_stitch` subtasks after parallel waves and runs a fresh-context integration check to prevent orphaned modules.
  7. **5-Table SQLite Blackboard & Zero-Token Dashboard Compilation (`scripts/swarm_db.py`)**: Persists `announce`, `assign`, scoped `notes`, emergent `subtasks`, and `landed` Before/After cards in WAL-mode SQLite so runners return 2-line receipts (cutting Orchestrator fan-in bloat by ~80%) and `kudzu-dashboard.html` compiles deterministically in `<50ms`.
- **Workflow**:
  1. Commits any dirty pre-swarm repository state on the current branch, branches off the current (or specified) branch into `<branch>-swarm`, locks `BASELINE_SHA`, and initializes `.kudzu/swarm.db` in WAL mode (skipped cleanly for non-code tasks, which use `~/private/tmp/{project}/swarm.db`).
  2. Dispatches parallel read-only terrain scouts, freezes Tier-0 contracts in `announce`, and locks disjoint wave assignments in `assign`.
  3. Runs concurrent runner waves (writing Before/After cards to `landed` and out-of-lease exports/splits to `subtasks`), drains `canopy_stitch` subtasks, and verifies a `100% GREEN` test, typecheck, and build gate.
  4. Deterministically compiles and opens `kudzu-dashboard.html` from SQLite, archives `kudzu-swarm.db`, and cleans workspace `.kudzu/`.

### 4. `/deforestation` (Clearing Legacy Spaghetti)
- **When to use**: Refactoring an existing tangled codebase without iterating 20 times.
- **Workflow**:
  1. Spawns 4 context-isolated read-only scanner subagents (Delivery, Domain, UI State, Integrations).
  2. Orchestrator merges cross-layer findings, assigns a conflict-free Dependency DAG, and writes specs to `docs/specs/SPEC-*.md`.
  3. Automatically opens `deforestation-dashboard.html` with Before/After Mermaid diagrams.
  4. **Pauses for Human Confirmation**.
  5. **Dispatches Parallel Subagent Swarms** across DAG tiers with disjoint file ownership.
  6. Verifies quality gates and deletes obsolete legacy code.

### 5. `/bushog` (Targeted Defect Clearing)
- **When to use**: Tackling identified bug batches, defect tickets, or test failures.
- **Workflow**:
  1. Partitions bugs across $1 \dots N$ isolated subagents with disjoint file scopes.
  2. Subagents diagnose the broken Pillar, write a failing test anchor (**RED**), fix the root cause at the deep seam, and verify tests turn **GREEN**.
  3. Orchestrator runs the full repository test suite to confirm zero regressions.
  4. Compiles the verified root-cause proofs and test anchors into `bushog-dashboard.html` and automatically opens it in your browser.

### 6. `/bonsai` (Surgical Code & Dependency Pruning)
- **Description**: Surgical code pruning, 12-to-3 line expression compression, and 1MB-to-10KB dependency replacement with 100% behavior preservation. Treats both source lines and third-party dependencies as liabilities: if 12 lines of ceremony can be written clearly in 3 lines—or a 1MB library can be replaced by a reusable <10KB custom capability—prune the excess.
- **When to use**: Slimming a codebase, collapsing shallow wrappers, replacing heavy third-party libraries with lean internal modules, deleting dead code, or running `/bonsai`.
- **The 5 Pruning Shears (`skills/bonsai/PRUNING-PATTERNS.md`)**:
  1. **Shear 1 — Expression & Control-Flow Compression (`12 -> 3 Lines`)**: Replaces imperative accumulator loops with declarative `.filter().map()` pipelines, flattens nested `if/else` pyramids into early-return guard clauses, swaps verbose `switch` chains for lookup maps + nullish coalescing (`??`, `?.`), and strips redundant intermediate variables.
  2. **Shear 2 — The Deletion Test (YAGNI & Shallow Indirection)**: Inlines single-caller wrappers, deletes middleman pass-through services, collapses single-adapter interfaces, and removes speculative config flags never varied by callers.
  3. **Shear 3 — Deduplication & Seam Consolidation**: Collapses copy-pasted route auth/validation/try-catch blocks into declarative Pillar 4 guards, unifies near-duplicate functions, and replaces synchronized `useState` + `useEffect` derived state mirrors with 1-line inline derivations.
  4. **Shear 4 — Dead Code, Zombie Branches & Orphan Purge**: Eliminates unreferenced exports, types, barrel re-exports, unreachable branches, retired feature flags, and commented-out code.
  5. **Shear 5 — Dependency Weight & Library Footprint Pruning (`1MB Library -> 10KB Capability`)**: Audits `node_modules` / bundle weight against actual imported symbols, uninstalling unused packages and replacing oversized libraries (`moment`, `lodash`, `axios`, multi-MB vendor SDKs) with zero-KB native runtime APIs (`fetch`, `Intl`, `structuredClone`, `crypto.randomUUID`) or focused `<10KB` internal modules.
- **Workflow**:
  1. Records baseline LOC, third-party dependency sizes, and test status (plus inspects `GLOSSARY.md` and `docs/specs/` when present), then scans against the **5 Pruning Shears**.
  2. Locks any untested public seams with characterization tests (**GREEN**).
  3. Dispatches $1 \dots N$ disjoint subagents to execute the 5 Shears while enforcing **Idiomatic Clarity Over Code Golf** and preserving all **8-Pillar Deep Seams**.
  4. Uninstalls eliminated dependencies, runs the full repository test suite, and proves 0 regressions alongside a strict net-negative footprint.
  5. Compiles Before/After code comparisons, a Dependency Diet Table (MB/KB saved), and compression metrics into `bonsai-dashboard.html` and automatically opens it in your browser.

### 7. `/greenhouse` (Unit & End-to-End Test Engineering)
- **Description**: Unit, integration, and end-to-end (E2E) test discovery, best-fit framework provisioning, and high-value mutation-sensitive test generation. Scans the repository for existing unit and E2E harnesses first; researches and provisions the optimal stack (`Vitest`, `Playwright`, `pytest`, `go test`, `cargo test`, etc.) when missing; and writes refactor-resistant unit suites and zero-flake E2E critical journeys covering as much meaningful behavior as usefully possible—with zero "coverage theater."
- **When to use**: Bootstrapping unit and E2E testing on an untested project, expanding meaningful coverage across domain seams and critical user journeys, hardening E2E flows against flakiness, or running `/greenhouse`.
- **The 6 Greenhouse Testing Laws (`skills/greenhouse/TESTING-STANDARDS.md`)**:
  1. **Public Seams Only**: Test observable behavior through public contracts of 5-Tier Deep Seams—skip low-ROI boilerplate (pure type definitions, static constants, trivial 1-line getters) so tests survive internal refactors.
  2. **Mock Only External System Boundaries**: Mock third-party vendor APIs, clocks, and randomness—never internal collaborators or SQL/ORM builders (use fast ephemeral real DBs/transactions for repositories).
  3. **Independent Literals & Counterfactual Fault Sensitivity**: Assert concrete post-conditions using worked literal values (no copied production formulas or bare `toBeDefined()` smoke checks) so flipped branches deterministically turn `RED`.
  4. **4-Quadrant Unit Matrix**: Cover happy-path transitions, boundary/degenerate values, fail-closed auth & cross-tenant rejections, and idempotency/fault recovery.
  5. **Right-Sized Testing Trophy**: Push combinatorial input permutations into sub-millisecond unit tests and focus E2E suites on high-criticality user/API/CLI journeys.
  6. **Zero-Flake E2E Engineering**: Enforce user-facing locators (`getByRole` / `getByLabel`), auto-retrying web-first assertions (`0` hardcoded `waitForTimeout`/`sleep`), `storageState` auth reuse, isolated per-test data, and multi-run flake verification.
- **Workflow**:
  1. Scans manifests, configs, and CI for existing unit and E2E frameworks; runs baseline suites when present, or researches, confirms, and bootstraps the best-fit Unit + E2E stack (Web Browser, Headless API, or CLI Binary) when absent.
  2. Maps high-value 5-Tier public seams and critical end-to-end journeys, fanning out disjoint test workers on multi-subsystem repos.
  3. Authors 4-Quadrant unit suites and zero-flake E2E journeys (quarantining any uncovered latent production bugs instead of encoding buggy output as expected truth).
  4. Verifies `100% GREEN` coverage and repeat-run `0%` E2E flakiness, then compiles and opens `greenhouse-dashboard.html`.

### 8. `/seed-catalog` (Shared Vocabulary, Semantic Renames & Core Documentation)
- **Description**: Ubiquitous language extraction (`GLOSSARY.md`), semantic rename proposals, and verified core documentation synthesis. Establishes a common language so humans and AI agents refer to domain concepts, deep modules, and 5-Tier seams using the exact same canonical names, proposes better identifier and file names where code is vague, and creates or overhauls the project's core documentation (`GLOSSARY.md`, `README.md`, `AGENTS.md`, and `docs/`).
- **When to use**: Standardizing domain or seam terminology, renaming vague files (`utils.ts`, `helpers.ts`), classes, or functions (`processData()`), generating or auditing `README.md`, `AGENTS.md`, and architecture docs, or running `/seed-catalog`.
- **Workflow**:
  1. Scans database schemas, domain entities, routes, gateways, headless state models, exported identifiers, and existing docs/specs to uncover synonym drift (e.g., *Tenant* vs. *Workspace* vs. *Organization* vs. *Account*), vague module labels, and opaque file/class/function names.
  2. Creates or updates `GLOSSARY.md` (`skills/seed-catalog/CATALOG-STANDARDS.md`) with three sections:
     - **Domain Ubiquitous Language**: Tight 1–2 sentence definitions linked to authoritative schema/type files, plus explicit `_Avoid_:` synonym bans.
     - **Deep Module, Subsystem & Seam Catalog (5-Tier Seam Taxonomy)**: Maps every module to its canonical name, **5-Tier Seam Role** (`Thin Delivery Adapter`, `Declarative Policy Guard`, `Deep Domain Module`, `Anti-Corruption Gateway`, `Headless State Model`), and public interface/barrel path.
     - **Semantic Rename Recommendations**: Concrete `Current Name -> Suggested Canonical Name` proposals for vague files, classes, and functions with `file:line` locations, plain-English rationale, and caller blast radius.
  3. Synthesizes or modernizes `README.md` (architecture diagrams, subsystem map, verified commands) and `AGENTS.md` / `CLAUDE.md` (high-signal context pointers, 8-Pillar seam rules, and pruning of stale "sediment" under 80 lines).
  4. Programmatically verifies that 100% of referenced file paths, barrel exports, and CLI scripts exist on disk (`0` phantom links).
  5. Opens `seed-catalog-dashboard.html` in your browser and **pauses at a Mandatory Confirmation Gate** before renaming any source code.
  6. Upon user approval (`"Execute Renames"`), renames approved files (`git mv`), classes, and functions across all callers, deletes obsolete pass-through aliases (`/bonsai` Shear 2), syncs documentation paths, and verifies a `100% GREEN` test suite.

### 9. `/garden-party` (Progressive-Depth Executive-to-Engineering HTML Showcase)
- **Description**: Progressive-depth HTML codebase showcase generator (`garden-party-showcase.html`) for business and technical audiences. Like hosting a garden party for guests who appreciate the beauty of the garden without needing to know the botanical species names, `/garden-party` structures a single-page HTML tour so **the further the reader scrolls down, the deeper the technical detail becomes**.
- **When to use**: Presenting a codebase to business executives, clients, sales/operations teams, product managers, or onboarding engineers, or running `/garden-party`.
- **The 4-Tier Progressive Altitude Scroll (`skills/garden-party/SHOWCASE-TEMPLATE.md`)**:
  1. **Tier 1 — The Lawn (`Top 1/3`: Executive & Business Overview — `0%` Code/Jargon)**: Plain-English mission statement, 4 Business Value & Trust KPI cards, and an at-a-glance ecosystem diagram (*Who uses it $\rightarrow$ What it does $\rightarrow$ Trusted partners*). Business stakeholders satisfied with the high-level picture can stop right here.
  2. **Tier 2 — The Garden Pathways (`Upper-Mid`: Business Capabilities & Journeys)**: Capability cards (*What triggers it $\rightarrow$ What rules & safeguards run automatically $\rightarrow$ Guaranteed business outcome*) paired with step-by-step plain-English journey flowcharts.
  3. **Tier 3 — The Greenhouse (`Lower-Mid`: System Architecture & 5-Tier Seams)**: Visual 5-Tier Deep Seam architecture diagram (`Thin Delivery Adapters`, `Declarative Policy Guards`, `Deep Domain Modules`, `Anti-Corruption Gateways`, `Headless State Models`) and a Subsystem Ownership Matrix.
  4. **Tier 4 — The Root System (`Bottom 1/3`: Function-Level `Input → Processing → Output` Traces)**: For technical readers who scroll all the way down—traces the exact function call chain across real `file:line` paths using 3-column **`📥 Input → ⚙️ Processing → 📤 Output`** cards, function-level Mermaid `sequenceDiagram`s, and collapsible `<details>` code inspectors.
- **Workflow**:
  1. Inspects entrypoints, domain modules, external gateways, and existing `GLOSSARY.md` / `docs/specs/` (when present).
  2. Traces 3–6 core workflows end-to-end from entry adapter through policy guards, repository transactions, and gateways to output payloads.
  3. Compiles `${OUT_DIR}/garden-party-showcase.html` with a sticky progressive-depth navigation bar, verifies `0` hallucinated file/function citations, and automatically opens it in your browser.

### 10. `/survey` (0-Trust Quality Gate, Visual UI Proof & PR)
- **When to use**: Ready to submit completed work (from any skill or standalone branch) for review.
- **Workflow**:
  1. Detects whether any UI surface was touched; whenever UI work is present, runs a **temporary Playwright capture script** against both the current branch (`After`) and a detached `MERGE_BASE` worktree (`Before`), then cleans up all temporary scripts/worktrees leaving zero repo pollution.
  2. Compiles changes into a structured PR (`PR-DRAFT.md`) featuring the side-by-side **Before vs. After Visual UI Proof** table and a 100% Acceptance Criteria verification matrix.
  3. Spawns an **Independent 0-Trust Adversarial Code Reviewer Subagent** that inspects the diff, surrounding callers, test proofs, and actual `before-*.png` / `after-*.png` screenshots against `REVIEW-RUBRIC.md` (auditing visual fidelity, the 8 Pillars, `GLOSSARY.md` vocabulary alignment when present, `/bonsai` net-negative footprint, and `/seed-catalog` link integrity).
  4. Emits a structured verdict (`APPROVED`, `REQUEST_CHANGES`, `BLOCKING_VETO`) with a bounded 3-round remediation loop, hosts UI proof screenshots cleanly on an unmerged `pr-assets/*` branch so images render inline without binary diff bloat, and publishes the GitHub Pull Request.

### 11. `/tidy` (Release & Lifecycle Closure)
- **When to use**: Merging approved work and releasing to production.
- **Workflow**:
  1. Merges PRs (`--squash` or safe stacked PR retarget/rebase) and deletes merged branches.
  2. Closes referenced GitHub Issues and local specs with resolution comments (when present; skips cleanly for standalone, `/bonsai`, or `/seed-catalog` PRs).
  3. Moves project board cards to `Done` (when present).
  4. Watches CI/CD deployment, executes live HTTP health checks (or local production build fallback), and outputs a release summary.

---

## 🧪 Experimental Skill Incubator (`experimental/`)

Newly researched lifecycle capabilities live in [`experimental/`](experimental/README.md)—cleanly separated from `skills/` (and skipped by default during `./install.sh`) until proven in real-world campaigns:

| Experimental Skill | Focus Area | Primary-Source Anchor |
| :--- | :--- | :--- |
| **[`/graft`](experimental/graft/SKILL.md)** | Zero-downtime DB schema, data & upgrade migrations | Fowler *Expand & Contract*, PostgreSQL `lock_timeout`, `CONCURRENTLY`, `NOT VALID` & PG 12+ zero-scan `SET NOT NULL` |
| **[`/hedgerow`](experimental/hedgerow/SKILL.md)** | Whole-repo security perimeter, BOLA/tenancy & exploit tests | OWASP Top 10 (`94%` Broken Access Control), API1:2023 BOLA, Stanford CCS & ETH Zurich `BaxBench` |
| **[`/irrigation`](experimental/irrigation/SKILL.md)** | Runtime performance, N+1 elimination & statistical benchmarks | Gregg *USE Method*, `EXPLAIN (ANALYZE, BUFFERS)`, keyset pagination & Google Core Web Vitals (`LCP`, `INP`, `CLS`) |
| **[`/soil-test`](experimental/soil-test/SKILL.md)** | Observability, silent-catch elimination & health probes | Yuan et al. OSDI '14 (`92%` error-handling outages), OpenTelemetry `traceparent` / cardinality & `/livez` vs `/readyz` |
| **[`/topiary`](experimental/topiary/SKILL.md)** | 5-State UI resilience & W3C WCAG 2.2 AA accessibility | W3C WCAG 2.2 AA (`24x24px` targets, unobscured focus), Deque `57.38%` `axe-core` study & 5-State UI Stack |
| **[`/root-rot`](experimental/root-rot/SKILL.md)** | Incident forensics, worktree `git bisect` & Heisenbug isolation | Zeller *Infection Chain* & Delta Debugging (`ddmin`), `git bisect run` (`125` skip / `<128` clamp) & Google SRE ledger |

---

## 📂 Repository Directory Structure

```
code-gardening/
├── LICENSE                            # MIT License
├── README.md                          # Main User Guide & Architecture Manifesto
├── package.json                       # Package metadata
├── install.sh                         # 1-line installation script
├── skills/
│   ├── greenfield-architecture/
│   │   ├── SKILL.md                   # Day-1 discovery & deep-module construction
│   │   ├── PILLARS.md                 # Disclosed reference: 8 Pillars & 5-Tier Seam laws
│   │   └── DASHBOARD-STYLE.md         # Disclosed reference: Plain-English HTML & Mermaid spec
│   ├── espalier/
│   │   ├── SKILL.md                   # Controlled, minimal-code small feature pipeline
│   │   └── TRELLIS-RULES.md           # Disclosed reference: 5 Espalier Laws & Trellis Plan template
│   ├── kudzu/
│   │   ├── SKILL.md                   # Max-parallelism swarm (<branch>-swarm) & SQLite blackboard runbook
│   │   ├── SWARM-PROTOCOL.md          # Disclosed reference: 7 Swarm Laws, contracts & Before/After dashboard
│   │   └── scripts/
│   │       ├── swarm_db.py            # Zero-dependency 5-table SQLite blackboard & HTML dashboard compiler
│   │       └── test_swarm_db.py       # Unit, 16-process concurrency, lease-collision & HTML escaping suite
│   ├── deforestation/
│   │   ├── SKILL.md                   # Multi-agent legacy de-spaghettiing pipeline
│   │   └── SPEC-TEMPLATE.md           # Authoritative specification contract with Owned Files
│   ├── bushog/
│   │   └── SKILL.md                   # 1..N subagent bug batch clearing
│   ├── bonsai/
│   │   ├── SKILL.md                   # Surgical code pruning & net-negative LOC pipeline
│   │   └── PRUNING-PATTERNS.md        # Disclosed reference: 5 Pruning Shears & 12->3 line patterns
│   ├── greenhouse/
│   │   ├── SKILL.md                   # Unit & E2E framework discovery/setup & test engineering
│   │   └── TESTING-STANDARDS.md       # Disclosed reference: Stack matrix, 6 Testing Laws & dashboard
│   ├── seed-catalog/
│   │   ├── SKILL.md                   # Shared vocabulary (GLOSSARY.md) & core doc synthesis
│   │   └── CATALOG-STANDARDS.md       # Disclosed reference: Ubiquitous language & doc templates
│   ├── garden-party/
│   │   ├── SKILL.md                   # Progressive-depth executive-to-function HTML showcase
│   │   └── SHOWCASE-TEMPLATE.md       # Disclosed reference: 4-Tier altitude scroll & Input->Output spec
│   ├── survey/
│   │   ├── SKILL.md                   # PR compiler & 0-trust adversarial reviewer
│   │   ├── PR-TEMPLATE.md             # Traceable Pull Request template
│   │   └── REVIEW-RUBRIC.md           # 8-Pillars adversarial review rubric
│   └── tidy/
│       └── SKILL.md                   # Release merge, issue closure & deploy check
├── experimental/                      # Separated incubator (opt-in via ./install.sh --experimental)
│   ├── README.md                      # Incubator overview, primary sources & graduation gates
│   ├── graft/                         # /graft: Zero-downtime Expand/Dual-Write/Contract migrations
│   ├── hedgerow/                      # /hedgerow: Whole-repo security, BOLA/tenancy & exploit anchors
│   ├── irrigation/                    # /irrigation: Runtime profiling, N+1 & statistical benchmarks
│   ├── soil-test/                     # /soil-test: Observability, silent-catch & probe hardening
│   ├── topiary/                       # /topiary: 5-State UI resilience & WCAG 2.2 AA accessibility
│   └── root-rot/                      # /root-rot: Incident forensics, git bisect & Heisenbug isolation
└── docs/
    ├── ARCHITECTURAL-PRINCIPLES.md    # In-depth 8-Pillars design laws
    └── WORKFLOWS.md                   # Step-by-step lifecycle walkthroughs
```

---

## 🤝 Contributing

Contributions, enhancements, and new domain rubrics are welcome! Please open an issue or pull request following the `/survey` specification standards.

---

## 📜 License

This project is licensed under the [MIT License](LICENSE).
