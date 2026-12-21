---
name: greenhouse
description: >-
  Unit, integration, and end-to-end (E2E) test discovery, framework provisioning,
  and high-value mutation-sensitive test generation. Use when scanning or setting up
  unit and E2E testing frameworks, expanding meaningful test coverage without
  coverage theater, writing Playwright or API/CLI E2E suites, or running /greenhouse.
---

# Greenhouse (`/greenhouse`)

Cultivate resilient, high-confidence **Unit, Integration, and End-to-End (E2E)** test suites inside a controlled verification environment. `/greenhouse` inspects the repository for existing test harnesses first—researching and provisioning the best-fit Unit and E2E frameworks when absent—then writes refactor-resistant, mutation-sensitive tests covering every high-value seam and critical user journey ("as much as *usefully* possible, with zero coverage theater").

Read [`TESTING-STANDARDS.md`](TESTING-STANDARDS.md) for the **Framework Selection Matrix**, the **6 Greenhouse Testing Laws**, subagent worker contracts, and the `greenhouse-dashboard.html` layout. Reference [`../greenfield-architecture/PILLARS.md`](../greenfield-architecture/PILLARS.md) for **5-Tier Deep Seam** boundaries and [`../greenfield-architecture/DASHBOARD-STYLE.md`](../greenfield-architecture/DASHBOARD-STYLE.md) when compiling the HTML dashboard.

```mermaid
graph TD
    Scan["Phase 1: Scan Project for Existing Unit & E2E Frameworks"] --> Check{"Frameworks Present?"}
    Check -->|"Missing Unit and/or E2E"| Provision["Phase 1B: Research Best-Fit Stack, Confirm & Bootstrap Harness"]
    Check -->|"Both Present"| Map["Phase 2: Baseline Run & High-Value Seam / Journey Map"]
    Provision --> Map
    Map --> Write["Phase 3: Author Mutation-Sensitive Unit Suites & Zero-Flake E2E Journeys"]
    Write --> Gate["Phase 4: Multi-Run Flake Check, Coverage Delta & Latent-Bug Triage"]
    Gate --> Dash["Phase 5: Render & Auto-Open greenhouse-dashboard.html"]
```

---

## Phase 1: Test Harness Discovery & Best-Fit Framework Provisioning

1. **Audit Existing Testing Infrastructure**:
   - Inspect manifests (`package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`, `pom.xml`/`build.gradle`, `Gemfile`, `Package.swift`, `*.csproj`), test configs (`vitest.config.*`, `jest.config.*`, `playwright.config.*`, `cypress.config.*`, `pytest.ini`), CI workflows (`.github/workflows/*`), and existing test folders (`test/`, `tests/`, `e2e/`, `__tests__/`).
   - If `GLOSSARY.md`, `AGENTS.md`, or `docs/specs/` exist at the repository root, adopt their canonical domain terminology and documented invariants so test descriptions read like domain specifications.
   - Classify the project's **E2E Surface Type**:
     - **Web / UI Application**: Real browser E2E (`Playwright` / existing browser runner) exercising UI $\rightarrow$ API $\rightarrow$ storage $\rightarrow$ rendered DOM.
     - **Headless HTTP / RPC / Queue Backend**: Service-level E2E booting the real app router against an isolated test database/queue via HTTP/RPC client fixtures.
     - **CLI / Compiler / Standalone Library**: Binary/subprocess E2E executing the real entrypoint against isolated temp directories, flags, stdin, stdout/stderr, and exit codes.

2. **Route by Discovery Outcome**:
   - **Outcome A — Unit & E2E Harnesses Already Exist**:
     - Preserve the project's installed runners and conventions (never add a second competing runner alongside an active one).
     - Execute the existing unit and E2E commands once to record baseline pass/fail counts, execution time, and starting coverage metrics, then proceed directly to **Phase 2**.
   - **Outcome B — Missing Both (or Missing Either Unit or E2E)**:
     - Consult the **Stack-to-Framework Selection Matrix** in [`TESTING-STANDARDS.md`](TESTING-STANDARDS.md) (and run targeted `search_web` checks when matching framework versions, bundler plugins, or unfamiliar ecosystems) to select the highest-ergonomics, fastest Unit runner and E2E runner for the repository's exact language, module format (`ESM`/`CJS`), and framework.
     - **Framework Confirmation Gate (Only When Installing New Dependencies)**: Present a compact 5-line recommendation (*Detected Stack, Proposed Unit & E2E Frameworks, Fit Rationale, Packages & Scripts to Add*) and pause for confirmation before mutating `package.json` / manifests—skipping the pause only when the user explicitly asked for autonomous setup or named the target frameworks.
     - **Bootstrap & Smoke-Verify**: Install dev dependencies, create minimal idiomatically configured runner files (including coverage reporting, isolated test env vars, and automatic `webServer` startup + `trace: 'on-first-retry'` for browser E2E), wire manifest scripts (`test:unit`, `test:e2e`, `test`, `test:coverage`), and run a 1-assertion smoke check confirming both harnesses execute cleanly (`GREEN`).
   - **Completion Criterion**: Both Unit and E2E test commands exist, match the repository stack, and execute cleanly from the command line.

---

## Phase 2: High-Value Seam & Critical Journey Mapping

Prioritize **useful behavioral confidence** over raw line-count padding:

1. **Map Unit & Seam Targets (The 4-Quadrant Matrix)**:
   - Inventory public boundaries across the **5-Tier Seams**:
     - **Deep Domain Modules & Repositories (Pillar 2)**: State machines, pricing/math calculations, transactional cascades, audit/revision rules, and validation invariants.
     - **Declarative Policy Guards (Pillar 4)**: Unauthenticated, wrong-role, and cross-tenant rejection boundaries.
     - **Anti-Corruption Gateways (Pillar 3)**: Vendor payload normalization, PII scrubbing, retry/timeout handling, and deterministic in-memory fake parity.
     - **Headless State Models & Pure Parsers (Pillars 1, 5, 7)**: Complex form/wizard state transitions, dirty tracking, optimistic rollbacks, and composite query projections.
   - **Skip Low-ROI Boilerplate**: Omit dedicated unit tests for pure TypeScript/IDL type declarations, static constant tables, framework config wiring, and trivial 1-line pass-through getters.
2. **Map End-to-End Critical User Journeys**:
   - Select the core end-to-end flows that deliver primary business value or carry highest failure cost (e.g., authentication & role gating, primary creation/checkout/mutation flows, validation error recovery, and persistence across reloads/requests). Keep combinatorial input permutations in fast unit tests and reserve E2E suites for real cross-layer integration proofs.
3. **Choose Execution Topology**:
   - **Small / Single-Subsystem Scope**: Author unit suites first, then E2E journeys sequentially.
   - **Multi-Subsystem Repository**: Partition unit-test authoring across $2 \dots N$ concurrent write-capable subagents with **strictly disjoint `Owned Test Paths`**, followed by a dedicated E2E journey wave so shared app fixtures and ports never collide.
   - **Completion Criterion**: Every high-value public seam and critical E2E journey is assigned with zero overlapping test-file ownership.

---

## Phase 3: Meaningful Unit & Zero-Flake E2E Test Authoring

Follow all **6 Greenhouse Testing Laws** in [`TESTING-STANDARDS.md`](TESTING-STANDARDS.md) (and inject the **Test Worker Prompt Contract** when fanning out parallel subagents):

1. **Author High-Value Unit & Seam Integration Tests**:
   - **Public Interfaces Only**: Exercise exported functions, domain repositories, guards, and headless models through their public contracts so internal refactors never break passing tests.
   - **Mock Exclusively at System Boundaries**: Mock or fake only external third-party APIs/SDKs, wall-clock timers, and randomness; use real internal collaborators and isolated ephemeral test databases/transactions (`SQLite`, `PGlite`, transaction rollbacks, or test containers) for repository SQL/ORM logic.
   - **4-Quadrant Coverage per Seam**: Cover (1) happy-path outputs/state transitions, (2) boundary/edge inputs (`0`, empty, max, nullish, Unicode, off-by-one), (3) auth/invariant error rejections, and (4) idempotency/retry/rollback behavior.
   - **Independent Literals & Counterfactual Fault Sensitivity**: Assert concrete post-conditions against independent literal values (never recomputing expected values with production formulas, and never bare `toBeDefined()`). Verify that negating the guarded branch or invariant in production code would deterministically turn the test `RED`.
2. **Author Deterministic, Zero-Flake E2E Tests**:
   - **User-Facing Resilient Locators**: Query elements via `getByRole` $\rightarrow$ `getByLabel` $\rightarrow$ `getByPlaceholder` $\rightarrow$ `getByText` $\rightarrow$ `getByTestId` (zero fragile CSS child chains or XPath selectors).
   - **Auto-Retrying Web-First Assertions**: Assert asynchronous UI and API states via auto-waiting assertions (`await expect(locator).toBeVisible()`, `toHaveText()`, `toHaveURL()`) with **zero** hardcoded `waitForTimeout()` / `sleep()` delays.
   - **Fast Auth & Per-Test Data Isolation**: Reuse authenticated session state (`storageState` or signed auth tokens) instead of repeating UI login flows on every test, and seed unique per-test entities via fast API/DB fixtures so E2E tests pass in parallel in any execution order.
   - **Latent Production Bug Rule (Never Encode Bugs as Expected Truth)**: If a newly written test exposes a genuine bug in production code, do **not** weaken or invert the assertion to lock in broken behavior—verify the failure is not a test-fixture mistake, quarantine it with an explicit `test.fixme` / `xfail` annotation (unless the user also asked to fix bugs), and record the exact reproduction in the **Latent Production Bugs Uncovered** ledger.

---

## Phase 4: Multi-Run Flake Gate, Coverage Audit & Mutation Check

1. **Full Unit & Coverage Execution**:
   - Run the complete unit/integration suite with coverage enabled (`npm run test:coverage`, `pytest --cov`, `go test -cover ./...`, `cargo llvm-cov` / `cargo test`) and confirm `100% GREEN` across all active tests.
   - If a mutation-testing tool is already configured in the repo (e.g., Stryker, `mutmut`, `cargo-mutants`), run a targeted check on critical domain modules to confirm high mutant-kill efficacy.
2. **Repeat-Run E2E Anti-Flake Verification**:
   - Execute the E2E suite across at least **2 consecutive or repeated passes** (e.g., `npx playwright test --repeat-each=2` or running the E2E command twice back-to-back) to confirm deterministic isolation, clean database/state teardown, and `0` order-dependent or timing-flaky failures.
3. **Clean Repository Hygiene Check**:
   - Confirm temporary E2E artifacts (`test-results/`, `playwright-report/`, `.auth/`, `.coverage`, `coverage/`) are added to `.gitignore` so `git status` shows only intentional test suites, fixtures, and harness configuration files.
   - **Completion Criterion**: Unit and E2E suites pass `100% GREEN` across repeat runs with `0` flaky tests, `0` hardcoded sleeps, and clean `.gitignore` hygiene.

---

## Phase 5: Visual HTML Greenhouse Dashboard (`greenhouse-dashboard.html`)

Set `PROJECT_NAME` (`basename "$(git rev-parse --show-toplevel 2>/dev/null || pwd)"`) and `OUT_DIR="$HOME/private/tmp/${PROJECT_NAME}"` (`mkdir -p "${OUT_DIR}"`).

Compile the verified testing report into `${OUT_DIR}/greenhouse-dashboard.html` following [`TESTING-STANDARDS.md`](TESTING-STANDARDS.md) and [`../greenfield-architecture/DASHBOARD-STYLE.md`](../greenfield-architecture/DASHBOARD-STYLE.md) (`mermaid@11.17.2` with `securityLevel: 'strict'`, plain English, zero academic jargon):
1. **Executive Confidence Scorecard**: Unit & E2E frameworks active, Before $\rightarrow$ After test counts & useful coverage delta, E2E critical journeys locked, repeat-run flake rate (`0%`), and latent production bugs uncovered (if any).
2. **5-Tier Seam & E2E Coverage Map (`<pre class="mermaid">`)**: Visual architecture map highlighting every guarded seam, domain module, gateway, state model, and end-to-end journey now protected by automated tests.
3. **Subsystem Unit Cards & E2E Journey Cards**: Plain-English cards explaining *What business behavior is protected?*, *Which edge cases and failure modes are locked?*, and *Exact test file paths & commands*.
4. **Latent Production Bugs Callout (When Discovered)**: File/line locations, observed vs. expected behavior, and ready-to-run `/bushog` handoff prompts.

Open the dashboard portably:
```bash
open "${OUT_DIR}/greenhouse-dashboard.html" 2>/dev/null || xdg-open "${OUT_DIR}/greenhouse-dashboard.html" 2>/dev/null || true
```
