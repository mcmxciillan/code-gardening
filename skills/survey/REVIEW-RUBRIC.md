# Zero-Trust Code Review Rubric

Authoritative audit gates for the `/survey` adversarial reviewer subagent. Reference [`../greenfield-architecture/PILLARS.md`](../greenfield-architecture/PILLARS.md) for full architectural definitions.

Evaluate every change with zero self-preferential bias: verify every claim against the actual source files, callers, and test execution.

---

## Gate 1: Acceptance Criteria Parity & Visual UI Proof (Spec-to-Code & Pixel Disproof)
- **Check**: Does the code, documentation, verification suite, and—for any UI-impacting change—Playwright Before/After visual proof satisfy 100% of the acceptance criteria in the originating spec, issue, or campaign summary (`PR-DRAFT.md`)?
- **Disproof Test**: Search for boundary conditions named or implied by the criteria (empty inputs, null/optional fields, concurrent writes, upstream timeouts, unauthorized actors, responsive viewport overflow, or broken doc links) that lack explicit handling and verification.
- **Visual UI Proof Check (Mandatory When Any UI Surface Is Touched)**:
  - Whenever any changed file touches a UI page, component, route, stylesheet, theme/Tailwind config, HTML artifact, or UI state hook (`*.tsx`, `*.jsx`, `*.vue`, `*.svelte`, `*.astro`, `*.html`, `*.css`, `*.scss`), inspect every `before-*.png` and `after-*.png` image directly using `read_file`.
  - Confirm both images executed identical routes/viewports, render real populated UI (not blank screens, unintended `404`/framework error overlays, unstyled FOUC, clipped/overlapping text, or broken responsive layouts), and confirm `git status --porcelain` / `git diff` contain **zero** leftover temporary Playwright specs, runner directories, stray `.png` dumps, or temporary lockfile edits.
- **Veto Trigger (`BLOCKING_VETO`)**:
  1. Any acceptance criterion left unimplemented, stubbed/mocked in production code, or lacking real verification evidence (an automated test assertion at `file:line` for code changes, or a deterministic file/link/diff verification proof for `/bonsai` and `/seed-catalog` changes).
  2. Any UI-impacting PR that omits real Before & After Playwright screenshots, exhibits visual rendering regressions/error screens upon image inspection, or leaves temporary Playwright test artifacts polluting the repository.

---

## Gate 2: The 8-Pillars Architectural Audit

Mark a pillar `N/A` only when the change genuinely does not touch that layer (e.g., Pillar 5 on a pure backend CLI job).

### 1. Entities & Types (Pillar 1)
- **Pass**: Strict domain types/schemas at boundaries; composite read queries for related entities.
- **Flag**: Unconstrained `any` / untyped dicts, unsafe casts (`as unknown as X`, non-null `!`), or stringly-typed status codes where domain enums/unions belong.

### 2. Invariants & Lifecycle (Pillar 2)
- **Pass**: State transitions, relational cascades, revision snapshots, and compliance audit logs execute atomically inside the domain repository/module.
- **Flag**: Routes or callers mutating storage directly and relying on manual follow-up calls to record audits or cascades.

### 3. External Boundaries & Gateways (Pillar 3)
- **Pass**: External APIs, SDKs, queues, and storage buckets sit behind a domain-native Anti-Corruption Gateway with timeouts/retries, PII scrubbing, and an in-memory test fake.
- **Flag**: Raw `fetch` / HTTP / third-party SDK calls or vendor payload types leaking into routes, views, or domain modules.

### 4. Authorization & Policy Guards (Pillar 4)
- **Pass**: Authentication, role permissions, and tenant scoping are enforced declaratively via fail-closed entry guards/middleware (`withRole()`, `requireTenant()`).
- **Flag**: Copy-pasted imperative role checks (`if (user.role !== 'admin')`) across handlers or unscoped multi-tenant queries.

### 5. Headless State & Presentation (Pillar 5)
- **Pass**: Complex UI/interaction state, validation, and optimistic updates live in headless hooks/models testable without a DOM; views stay declarative.
- **Flag**: Monolithic views (>300 lines), >3 raw state hooks in a view component, blocking browser `alert()`/`confirm()` calls, or forced page reloads.

### 6. Code Locality & Subsystem Barrels (Pillar 6)
- **Pass**: Single-consumer files live with their caller; shared subsystems expose a clean public facade/barrel (`index.ts` / package entrypoint) with zero circular dependencies.
- **Flag**: Single-route helpers dumped in global `components/` or `utils/`, or callers importing deep internal files across subsystems.

### 7. Projections & Performance (Pillar 7)
- **Pass**: High-traffic reads and aggregate metrics use unified projection queries and appropriate caching boundaries.
- **Flag**: N+1 queries inside loops, duplicate metric calculations across views, or unbounded list queries.

### 8. Anchor Quality Gates & Test Rigor (Pillar 8)
- **Pass**: Deterministic tests exercise the module's public interface across happy paths, edge cases, and failure/auth rejections with $\ge 85\%$ coverage on touched modules; zero direct storage imports in delivery routes.
- **Flag**: Tautological tests that only assert mock calls without testing behaviour, skipped/flaky tests, or failing typecheck/build steps.

---

## Gate 3: Shared Vocabulary & Campaign-Specific Invariants (When Applicable)

Apply the sub-gates below whenever the corresponding repository artifact or campaign type is present:

### 1. Shared Vocabulary Alignment (When `GLOSSARY.md` Exists in Repo)
- **Pass**: New or modified modules, classes, functions, and docs use canonical terms from `GLOSSARY.md` and honor its 5-Tier Seam naming conventions.
- **Flag**: Introducing or re-introducing banned `_Avoid_` synonyms in identifiers, route paths, or documentation.

### 2. Bonsai Pruning Audit (When Reviewing `/bonsai` Changes)
- **Pass**: Achieves net-negative source LOC (`git diff --stat`) or removes a heavy external dependency (`>100KB–1MB+`) in exchange for a native runtime primitive or `<10KB` tested internal module; characterization tests cover touched seams; expressions remain flat and readable.
- **Flag**: Obfuscated "code golf" (nested ternaries, unreadable 1-liners), inlining a 5-Tier deep module back into a route/view, or leaving uninstalled dead dependencies in `package.json`.

### 3. Seed Catalog & Documentation Audit (When Reviewing `/seed-catalog` Changes)
- **Pass**: `0` broken links or phantom file/script paths (`test -e`), `0` unquoted uses of banned `_Avoid_` terms across updated docs, and `AGENTS.md` / `CLAUDE.md` kept tight (<80 lines) with zero no-op filler.
- **Flag**: Hallucinated file paths, stale CLI commands not in `package.json`/manifests, or vague "component/service" taxonomy in `GLOSSARY.md` Section 2.

### 4. Garden Party Showcase Audit (When Reviewing `/garden-party` Changes)
- **Pass**: 4-Tier progressive altitude scroll is intact (Tier 1 business overview has `0%` code/jargon; Tier 4 traces exact `Input → Processing → Output` pipelines across real `file:line` functions), `0` hallucinated file/function citations, and valid quoted Mermaid syntax.
- **Flag**: Raw code/file paths leaked into Tier 1, or placeholder/invented function names in Tier 4 traces.

### 5. Espalier Minimal Feature Audit (When Reviewing `/espalier` Changes)
- **Pass**: Diff stays within the planned minimal Touch-List and code budget, extends existing deep modules rather than duplicating logic, accesses other features exclusively through public barrels (zero deep internal imports or circular deps), introduces zero heavy third-party libraries, and passes a Bonsai self-prune conciseness check.
- **Flag**: Copy-pasted auth/validation/domain logic that already exists in another seam, deep internal imports into peer features, unnecessary shallow wrapper files, or verbose 12-line boilerplate where 3 clear lines suffice.

### 6. Kudzu Swarm Isolation & Canopy Stitch Audit (When Reviewing `/kudzu` Changes)
- **Pass**: Swarm commits live on an isolated `<branch>-swarm` branch leaving the pre-swarm base branch intact, all parallel runner modules are wired end-to-end into shared barrels/routers (`0` orphaned seams), zero temporary `.kudzu/` worktrees or merge-conflict markers remain, and `kudzu-dashboard.html` documents the Before and After state of every agent.
- **Flag**: Unwired modules left detached after parallel waves, duplicate helpers created by sibling runners, leftover worktree artifacts, or uncommitted edits outside the swarm branch.

### 7. Greenhouse Test Quality & Anti-Flake Audit (When Reviewing `/greenhouse` Changes)
- **Pass**: Unit tests exercise public interfaces across happy paths, boundaries, and auth/invariant rejections using independent literal expected values and counterfactual fault sensitivity (mocking external third-party boundaries only); E2E tests use user-facing locators (`getByRole` / `getByLabel`), auto-retrying assertions (`0` hardcoded `waitForTimeout`/`sleep` delays), and pass repeat-run flake checks with `.gitignore` hygiene intact.
- **Flag**: "Coverage theater" smoke assertions (`toBeDefined()` without state/value verification), tautological formulas copied from production code, mocking internal domain collaborators/ORMs, fragile CSS child-chain selectors, hardcoded sleeps, or encoding a discovered production bug as expected passing behavior.
