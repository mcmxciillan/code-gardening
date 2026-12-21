---
name: survey
description: >-
  Spec-traceable PR compilation, temporary Playwright Before/After visual UI proof,
  and zero-trust adversarial code review. Use when preparing a pull request,
  auditing completed work before merge, or running /survey.
---

# Survey (`/survey`)

Compile completed engineering work into a traceable Pull Request—including **automated Before & After visual screenshots captured via temporary Playwright tests whenever UI surfaces are touched**—and subject both the code and visual proof to an **independent, zero-trust Adversarial Reviewer subagent** before publishing or merging.

```mermaid
graph TD
    Work["Completed Commits / Working Tree"] --> Visual["Phase 1A: UI Touched? Run Temp Playwright Before/After Capture & Clean Up"]
    Visual --> PRGen["Phase 1B: Compile PR-DRAFT.md from PR-TEMPLATE.md"]
    PRGen --> Spawn["Phase 2: Dispatch Independent 0-Trust Reviewer Subagent"]
    Spawn --> Audit["Inspect Diff + Callers, Visually Audit Screenshots, Audit 8 Pillars & Tests"]
    Audit --> Verdict{"Verdict"}
    Verdict -->|"REQUEST_CHANGES / VETO (<= 3 rounds)"| Fix["Author Fixes Findings, Refreshes Tests/Screenshots"]
    Fix --> Spawn
    Verdict -->|APPROVED| Publish["Phase 3: Host UI Proof Assets & Publish Verified PR"]
```

---

## Phase 1: Visual UI Proof Capture & Pull Request Compilation

Set `PROJECT_NAME` (`basename "$(git rev-parse --show-toplevel 2>/dev/null || pwd)"`), `OUT_DIR="$HOME/private/tmp/${PROJECT_NAME}"`, and `PROOF_DIR="${OUT_DIR}/visual-proof"`.

### 1. Inspect Changes & Detect UI Scope
- Determine `BASE_REF` (e.g., `main`) and `MERGE_BASE="$(git merge-base "${BASE_REF}" HEAD)"`, then inspect `git status` and `git diff "${MERGE_BASE}" --stat` (plus untracked files).
- Locate originating specifications (`docs/specs/SPEC-*.md`), user stories (`US-*`), Trellis Plans (`${OUT_DIR}/espalier-plan.md`), or issue tickets **when present**; otherwise derive Acceptance Criteria from the campaign deliverables or user prompt. Check whether `GLOSSARY.md` exists at the repository root.
- **UI Scope Detection**: Classify the PR as **UI-Impacting** whenever *any* added, modified, or deleted file affects a rendered web/UI surface—including pages, routes, layouts, components, stylesheets, Tailwind/theme configs, HTML files/dashboards, or client UI state hooks (`*.tsx`, `*.jsx`, `*.vue`, `*.svelte`, `*.astro`, `*.html`, `*.css`, `*.scss`, `app/**`, `pages/**`, `components/**`, `ui/**`). Only mark Visual Proof `N/A — Non-UI Change` when 100% of touched files are pure backend, database, CLI, library, or Markdown-only changes.

### 2. Capture Before & After Screenshots via Temporary Playwright Tests (**Mandatory for All UI Work**)
Whenever the PR is **UI-Impacting**, generate deterministic visual proof without leaving temporary test files or package mutations in the repository:

1. **Author an Ephemeral Playwright Capture Script (`${PROOF_DIR}/capture-visual-proof.mjs` or `.spec.ts`)**:
   - Create `mkdir -p "${PROOF_DIR}"`. Reuse the project's installed `@playwright/test` / `playwright` package when present; if absent, install Playwright into an off-tree scratch prefix (`mkdir -p "${PROOF_DIR}/pw-runner" && npm --prefix "${PROOF_DIR}/pw-runner" install --no-save playwright && "${PROOF_DIR}/pw-runner/node_modules/.bin/playwright" install chromium`) so the repository's `package.json` and lockfile remain untouched.
   - Parameterize one script by `BASE_URL` and `STAGE` (`before` | `after`) so both captures execute **identical routes, viewports (e.g., desktop `1280x800` + mobile `390x844` when layout/responsiveness changed), seeded/mocked data, interaction steps (modals, form validation, hover/dark states touched by the PR), and animation freeze (`reducedMotion: 'reduce'` + disabled CSS transitions)**. Assert zero uncaught `pageerror` exceptions during capture.
2. **Capture `AFTER` State (`${PROOF_DIR}/after-<surface>.png`)**:
   - Start the current branch's dev/preview server on an isolated port (e.g., `PORT=3199`, or target `file://` for static HTML artifacts), wait for HTTP readiness, run the temporary Playwright script with `STAGE=after`, and stop the server process.
3. **Capture `BEFORE` State (`${PROOF_DIR}/before-<surface>.png`) via Detached Git Worktree**:
   - Provision a read-only detached worktree at the merge-base so the active working tree is never switched or stashed:
     ```bash
     git worktree add --detach "${PROOF_DIR}/before-tree" "${MERGE_BASE}"
     ```
   - Copy required local `.env*` files and link/install baseline dependencies (`ln -s "$(pwd)/node_modules" "${PROOF_DIR}/before-tree/node_modules"` when dependencies are unchanged), boot the baseline server on an isolated port (`PORT=3198`), and run the **exact same temporary Playwright script** with `STAGE=before`.
   - *Net-New UI Surfaces*: If a newly added route or component trigger did not exist at `${MERGE_BASE}` (e.g., `404` or absent entry button), capture the baseline parent page/navigation slot (or `404` frame) so the Before-to-After visual delta remains explicit.
4. **Mandatory Teardown (`Zero Repo Pollution`)**:
   - Kill all temporary background server PIDs, remove the detached worktree (`git worktree remove --force "${PROOF_DIR}/before-tree"`), and delete any temporary Playwright spec/config/runner scratch files (`rm -rf "${PROOF_DIR}/pw-runner" "${PROOF_DIR}/capture-visual-proof."*`), keeping only `${PROOF_DIR}/{before,after}-*.png`.
   - **Completion Criterion**: Every touched UI surface has a matching `before-<surface>.png` and `after-<surface>.png` in `${PROOF_DIR}/`, and `git status --porcelain` contains **zero** temporary Playwright scripts, lockfile edits, or stray screenshots.

### 3. Draft the Pull Request (`${OUT_DIR}/PR-DRAFT.md`)
Populate [`PR-TEMPLATE.md`](PR-TEMPLATE.md) and save to `${OUT_DIR}/PR-DRAFT.md`:
- **Conventional Title**, **Structural Before / After Mermaid Diagram**, **Visual UI Proof Table** (embedding Before & After screenshots for every touched UI surface, or `N/A — Non-UI Change`), **Acceptance Criteria Matrix** (`file:line` test assertions), **8-Pillars Scorecard**, and real **Test Runner Output**.

---

## Phase 2: Independent Zero-Trust Adversarial Review

Delegate the code and visual audit to an isolated subagent (`invoke_subagent`) so the author context never grades its own work. Pass file paths, screenshot paths, and git refs rather than pasting large diffs inline:

```text
You are an independent, zero-trust Principal Architect performing an adversarial review for /survey.

YOUR MANDATE:
Actively attempt to DISPROVE that the candidate changes satisfy the acceptance criteria, visual UI fidelity (when UI files are touched), the 8 Pillars of Greenfield Architecture, and any applicable campaign gates (/espalier, /kudzu, /bonsai, /greenhouse, /seed-catalog, or /garden-party). Identify unverified claims, missing or broken Before/After UI screenshots, layout regressions, leaky seams, orphaned unwired swarm modules, leftover temporary Playwright files, vocabulary drift, and shallow tests.

INPUTS:
1. Review Rubric: Read `~/.gemini/config/skills/survey/REVIEW-RUBRIC.md` (or `skills/survey/REVIEW-RUBRIC.md` in the repo).
2. Originating Spec / Ticket / Campaign Context: `[Path to spec/espalier-plan/issue if present, or summary of standalone /espalier / /kudzu / /bonsai / /greenhouse / /seed-catalog / /bushog intent]`
3. Shared Vocabulary (When Present): If `GLOSSARY.md` exists at the repository root, read it to audit terminology compliance.
4. Draft PR & AC Matrix: `~/private/tmp/{project-name}/PR-DRAFT.md`
5. Visual Proof Screenshots (Mandatory When UI Touched): `~/private/tmp/{project-name}/visual-proof/{before,after}-*.png`
6. Git Range to Inspect: Run `git status --porcelain` and `git diff <MERGE_BASE>` (or `git diff <BASE_REF>...HEAD`).

AUDIT STEPS:
1. Verify every Acceptance Criterion in `PR-DRAFT.md` against the actual implementation, test assertions, or verification proofs at the cited lines.
2. VISUAL UI PROOF AUDIT (WHEN ANY UI FILE IS TOUCHED):
   - Confirm matching `before-*.png` and `after-*.png` screenshots exist for every affected UI route/component/viewport and open EACH image directly via `read_file` to inspect visual rendering.
   - Flag a `BLOCKING_VETO` if screenshots are missing on a UI PR, render blank/error/404 overlays unintentionally, exhibit broken CSS/clipping/overlap/contrast regressions, or if temporary Playwright scripts/PNGs/lockfile mutations were left inside the repository (`git status --porcelain` / `git diff`).
3. Inspect the modified files AND their surrounding callers against all applicable gates in `REVIEW-RUBRIC.md` (8 Pillars, `GLOSSARY.md` vocabulary alignment when present, `/espalier` minimal code & barrel-only coupling, `/kudzu` swarm seam integration & clean worktree isolation, `/bonsai` net-negative footprint, `/greenhouse` anti-coverage-theater & zero-flake E2E laws, `/seed-catalog` zero-phantom-link integrity, or `/garden-party` altitude discipline).
4. Execute the relevant test suite or verification command to confirm checks genuinely pass.

REQUIRED OUTPUT FORMAT:
- **Verdict**: `APPROVED` | `REQUEST_CHANGES` | `BLOCKING_VETO`
- **Acceptance Criteria Audit**: Table showing each AC, `PASS`/`FAIL`, and `file:line` or command evidence.
- **Visual UI Proof Audit**: `PASS` | `FAIL` | `N/A (Non-UI)` with direct observations from inspecting `before-*.png` vs. `after-*.png` and clean-tree teardown confirmation.
- **8-Pillars & Campaign Gates Scorecard**: Pass/Fail/N/A per applicable gate with exact `file:line` citations.
- **Findings**: Grouped under `[BLOCKER]`, `[MAJOR SMELL]`, or `[MINOR]` with concrete remediation instructions.
```

---

## Phase 3: Remediation Loop & Publication

Evaluate the reviewer subagent's verdict (maximum **3 review rounds**):

1. **On `REQUEST_CHANGES` or `BLOCKING_VETO`**:
   - Resolve every `[BLOCKER]` and `[MAJOR SMELL]` at the deep module or UI seam and add regression tests for uncovered edge cases.
   - If any UI markup, styles, or state changed during remediation, re-run the temporary Playwright capture (and teardown) so `after-*.png` reflects the exact final state, update `PR-DRAFT.md`, and re-dispatch the reviewer subagent.
   - If a finding remains disputed after 3 rounds due to an external constraint or spec conflict, surface the trade-off to the human for adjudication.
2. **On `APPROVED`**:
   - Append the verified **0-Trust Review Scorecard** (including the Visual UI Proof verdict) to `PR-DRAFT.md`.
   - **Renderable Before/After Images on Remote GitHub PRs (UI Changes)**: When publishing to a remote GitHub repository, replace local filesystem paths in `PR-DRAFT.md`'s Visual Proof table with GitHub-renderable HTTPS image URLs—uploading `${PROOF_DIR}/{before,after}-*.png` to an unmerged orphan asset branch (`pr-assets/<branch-slug>` via a temporary worktree/commit pushed to `origin`, referenced as `https://github.com/<owner>/<repo>/blob/pr-assets/<branch-slug>/<file>.png?raw=true`) so Before & After screenshots render inline on private and public GitHub PRs while keeping **zero binary PNG bloat** out of the feature branch diff! *(If remote orphan-branch push is restricted, use the repository's configured asset host or include the local `${PROOF_DIR}/` preview paths cleanly without broken `<img>` tags.)*
   - Push the verified feature branch and create or update the GitHub Pull Request (`gh pr create --title "<Title>" --body-file "${OUT_DIR}/PR-DRAFT.md"` / `gh pr edit` or GitHub MCP), then present the final PR summary and visual proof paths to the user.
