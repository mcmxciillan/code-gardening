# Greenhouse Testing Standards, Framework Matrix & Anti-Theater Laws

Authoritative disclosed reference for [`SKILL.md`](SKILL.md). Synthesizes empirical test-engineering research (mutation-guided fault sensitivity over raw line coverage, Khorikov's public-behavior unit model, the Testing Trophy, and Playwright zero-flake E2E isolation) with the **8 Pillars** ([`../greenfield-architecture/PILLARS.md`](../greenfield-architecture/PILLARS.md)).

---

## 1. Stack-to-Framework Selection Matrix (When Provisioning New Harnesses)

Always honor an active, working test runner already present in the repository. When unit and/or E2E testing frameworks are missing, match the harness directly to the repository's runtime, bundler, and E2E surface:

| Stack / Ecosystem | Recommended Unit & Seam Runner | Recommended E2E Runner (Browser / API / CLI) | Key Setup & Isolation Defaults |
| :--- | :--- | :--- | :--- |
| **TypeScript / JS (Vite, Next.js, React, Vue, Svelte, Node ESM)** | **Vitest** (`@vitest/coverage-v8`, plus `@testing-library/*` for interactive UI components) | **Playwright** (`@playwright/test`) for Web UI/API; Vitest + `supertest` / app `.request()` for headless Node APIs | Native ESM/TS transform, `webServer` auto-boot in `playwright.config.ts`, `trace: 'on-first-retry'`, `storageState` auth reuse. |
| **Legacy CommonJS Node / React Native (Expo)** | **Node `node:test`** (zero-dep CJS/ESM) or **Jest** (`jest-expo` for React Native) | **Playwright** (Web) / **Maestro** or **Detox** (Mobile Native) / `supertest` (REST) | Isolate per-worker env & DB state; avoid mixing Jest and Vitest in one package. |
| **Python (FastAPI, Django, Flask, Workers, Data/CLI)** | **pytest** (`pytest-cov`, `pytest-asyncio`) | **Playwright for Python** (`pytest-playwright`, browser UI) or **`httpx.AsyncClient`** (`ASGITransport` + test DB) / `subprocess` (CLI) | Transaction-rollback DB fixtures per test; `monkeypatch` / DI overrides only for external third-party HTTP. |
| **Go (Services, APIs, CLIs)** | **`go test`** (stdlib table-driven `t.Run()`, `-race`, `-coverprofile`) | **`net/http/httptest`** + real router & test DB (API E2E); **Playwright** (if serving Web UI); compiled binary in `t.TempDir()` (CLI E2E) | Enable `-race` detector; use `t.Parallel()` with isolated per-test DB transactions/containers. |
| **Rust (Crates, Axum/Actix APIs, CLIs)** | **`cargo test`** (or `cargo nextest` for large workspaces) + inline `#[cfg(test)]` & `tests/` | **`tower::ServiceExt::oneshot`** / ephemeral TCP listener + test DB (API); **`assert_cmd` + `tempfile`** (CLI); **Playwright** (Web UI) | Deterministic temp dirs & isolated DB schemas per test; `cargo llvm-cov` when measuring coverage. |
| **JVM (Kotlin / Java — Spring Boot, Ktor)** | **JUnit 5** + AssertJ + **Testcontainers** (repository integration) | **Playwright for Java** (Web UI) or **Spring `WebTestClient` / `MockMvc` + Testcontainers** (API E2E) | Reuse Testcontainers singleton per JVM run with per-test table truncation or transaction rollback. |
| **Ruby (Rails) / .NET / Swift** | **RSpec** or **Minitest** (Rails); **xUnit** (.NET); **Swift Testing** (`@Test`, Swift 6+) | **Playwright** (Web UI) / Rails System/Request specs; **`WebApplicationFactory`** (.NET); **XCUITest** (iOS/macOS) | Parallel transactional fixtures; deterministic clock helpers. |

---

## 2. The 6 Greenhouse Laws (Meaningful Coverage Without Coverage Theater)

### Law 1: Test Observable Behavior at Public Seams, Never Internal Structure
- Target exported public contracts of **5-Tier Deep Seams** (Domain Repositories, Policy Guards, Anti-Corruption Gateways, Headless State Models, and complex pure domain logic).
- Name every test as a plain-English domain specification (`"rejects publishing an article when actor belongs to another workspace"`), never after internal method calls (`"calls repo._checkTenantId before update"`).
- **The Refactoring Litmus Test**: If an engineer rewrites the module's private helper functions while keeping observable inputs, outputs, and persisted side effects identical, `100%` of your tests must stay `GREEN`.

### Law 2: Mock Only External System Boundaries (Zero Self-Mocking)
- **Allowed Fakes / Mocks**: External third-party vendor HTTP/SDKs (via Pillar 3 in-memory Gateway fakes or network-level interceptors like `MSW`), system clocks/timers, and randomness when deterministic IDs/timestamps are asserted.
- **Forbidden Mocks**: Never mock your own internal domain classes, sibling helpers, or SQL/ORM query builders (`jest.mock('./order-repository')` or chained `.select().where().mockResolvedValue(...)` mocks test your mock wiring, not your SQL queries or constraints). Test Pillar 2 repositories against fast ephemeral real databases (`SQLite`, `PGlite`, local test DB transactions, or Testcontainers).

### Law 3: Independent Worked Oracles & Counterfactual Fault Sensitivity (Kill Mutants)
- **Ban Tautological Assertions**: Never copy or recompute the production formula inside the test (`expect(calcTax(amt)).toBe(amt * TAX_RATE)`). Use independent worked concrete literals (`expect(calcTax(100_00)).toBe(8_25)`).
- **Ban Smoke-Only "Coverage Theater"**: Never write execution-only tests asserting solely `expect(res).toBeDefined()`, `expect(fn).not.toThrow()`, or `expect(mock).toHaveBeenCalled()` without verifying concrete returned values, state transitions, or error codes.
- **Counterfactual Fault Test**: Before accepting a test, verify that flipping the target `if` condition, changing `<=` to `<`, removing an auth guard, or omitting a transaction cascade in production code deterministically turns that test `RED`.

### Law 4: Complete the 4-Quadrant Unit Matrix on High-Risk Modules
Maximize *useful* coverage by systematically exercising four quadrants on every non-trivial seam:
1. **Core Domain Happy Paths**: Valid state transitions (`draft -> published`), composite calculations, and persisted cascades (audit logs, revisions, outbox rows).
2. **Boundary & Degenerate Inputs**: `0`, negative numbers, empty collections, whitespace/Unicode strings, exact max-length/quota thresholds, `null`/`undefined` optionals, and leap-year/DST boundaries.
3. **Fail-Closed Security & Invariant Rejections**: Unauthenticated callers (`401`), insufficient roles (`403`), **cross-tenant ID access attempts** (User in Workspace A requesting Entity in Workspace B), and illegal lifecycle transitions.
4. **Idempotency & Fault Recovery**: Duplicate request/webhook replay handling, external vendor `429`/`503`/timeout handling in Gateways, and atomic rollback on mid-transaction failure.

### Law 5: Right-Size the Testing Trophy (Push Permutations Down, Keep E2E Journey-Focused)
- Test 20 validation/math edge cases in sub-millisecond Unit/Seam tests—**not** by booting 20 full browser sessions.
- Focus E2E suites on **3–10 high-criticality end-to-end journeys** proving all real layers wire together: startup & routing, authentication & authorization boundaries, core multi-step creation/mutation/checkout journeys, error banner recovery, and real persistence across page reloads or subsequent API reads.

### Law 6: Engineer Zero-Flake E2E Suites From Line 1
- **Accessibility-First Locators**: Use `getByRole('button', { name: /save/i })`, `getByLabel()`, `getByText()`, or explicit `data-testid` contracts—never CSS class chains or nth-child DOM paths.
- **Web-First Auto-Waiting Assertions**: Use `await expect(locator).toBeVisible()` / `toHaveText()` (never `const ok = await locator.isVisible(); expect(ok).toBe(true)` and **never** `page.waitForTimeout(ms)` / `sleep()`).
- **Session Reuse & Isolated Data**: Authenticate once in a setup step (`storageState` or API cookie/token) and create isolated per-test records via fast API/DB fixtures so parallel workers never race on shared rows.

---

## 3. Parallel Test-Authoring Subagent Contract (Multi-Subsystem Repos)

When fanning out concurrent test workers in Phase 3, assign strictly disjoint `OWNED TEST PATHS` and prohibit modifying production code:

```text
You are a Test Engineering Worker in the /greenhouse pipeline.

TARGET SUBSYSTEM (READ-ONLY PRODUCTION FILES): <src/domains/...>
EXCLUSIVE WRITE LEASE (OWNED TEST PATHS): <src/domains/.../*.test.ts or tests/...>
TEST RUNNER COMMAND: <e.g., npx vitest run src/domains/billing/>

EXECUTION MANDATE:
1. Read `TESTING-STANDARDS.md` (Laws 1–4) and `GLOSSARY.md` (if present). Do NOT modify production source files.
2. Test observable behavior exclusively through public module interfaces—mock only external third-party boundaries, never internal domain collaborators.
3. Cover all 4 quadrants on every meaningful seam: (a) happy-path state transitions, (b) boundary/off-by-one/empty inputs, (c) fail-closed auth/tenant/invariant rejections, and (d) idempotency/error recovery.
4. Use independent literal expected values and verify counterfactual fault sensitivity (no bare `toBeDefined()` coverage theater or tautological formulas).
5. LATENT BUG RULE: If a test exposes a genuine defect in production code, verify your test setup first; if the production bug is real, mark that specific case `test.fails` / `test.skip` (`// LATENT BUG: <reason>`) rather than asserting the buggy output, and report it under `Latent Bugs Uncovered`.
6. Run `<TEST_RUNNER_COMMAND>` twice consecutively and confirm 100% GREEN with 0 flaky tests.

RETURN PAYLOAD:
- Subsystem & Test Files Created/Expanded
- Test Count Added & 4-Quadrant Behaviors Covered (Plain English)
- Key Edge Cases & Security/Tenant Invariants Locked
- Latent Production Bugs Uncovered ("None" or exact `file:line` + expected vs. actual)
- Test Runner Output & Coverage Delta
```

---

## 4. `greenhouse-dashboard.html` Specification

Render `${OUT_DIR}/greenhouse-dashboard.html` using [`../greenfield-architecture/DASHBOARD-STYLE.md`](../greenfield-architecture/DASHBOARD-STYLE.md) (`mermaid@11.17.2` with `securityLevel: 'strict'`, `#lt;`/`#gt;` generic escaping inside Mermaid, plain English):

1. **Top Confidence & Harness Scorecard**:
   - **Unit & Seam Framework**: `<Framework>` (`Existing` or `Newly Provisioned`) · `<Unit Test Count>` passing
   - **E2E Framework**: `<Framework>` (`Browser` / `API` / `CLI`) · `<E2E Journey Count>` passing
   - **Useful Coverage Delta**: `<Before %> → <After %>` across core domain/guard/gateway modules
   - **Anti-Flake Verification**: `0% Flaky (Verified Across Repeat Runs)` · `<Latent Bugs Found>`
2. **System Protection Map (`<pre class="mermaid">`)**:
   - Live diagram showing which **E2E Journeys** traverse the full stack and which **Unit / Seam Suites** guard each 5-Tier module (`Policy Guards`, `Domain Repositories`, `Anti-Corruption Gateways`, `Headless State Models`).
3. **Plain-English Protection Cards (Grouped by Unit Subsystems & E2E User Journeys)**:
   - *What capability is now protected?*
   - *Which edge cases, security boundaries & failure modes are locked?*
   - *Test file path & single-command runner snippet*
4. **Latent Production Bugs Uncovered Banner (If Any)**:
   - Exact `file:line`, plain-English bug summary, quarantined test reference, and 1-line `/bushog` fix command.
