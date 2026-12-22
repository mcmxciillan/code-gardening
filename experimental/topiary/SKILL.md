---
name: topiary
description: >-
  UI resilience across the 5-State Screen Matrix (Ideal, Empty, Loading, Partial,
  Error + Retry), idempotent pending actions, and W3C WCAG 2.2 AA accessibility
  (semantic HTML, keyboard focus, 24x24 target size, contrast, axe-core + Playwright).
  Use when polishing UI flows, fixing missing states or a11y gaps, or running /topiary.
---

# Topiary (`/topiary`) — *Experimental*

Shape every user-facing screen and interactive component so zero ragged edge states or accessibility barriers remain. AI-generated and rushed UIs routinely implement only the **Ideal (happy-path)** state—leaving jarring layout jumps on load, blank screens on empty data, dead-end crashes on network errors, double-submit button races, keyboard focus traps, and sub-24px touch targets. `/topiary` systematically completes the **5-State UI Matrix**, hardens **WCAG 2.2 Level AA** accessibility, and verifies every state with automated Playwright + `axe-core` and keyboard interaction checks.

Read [`UI-RESILIENCE-A11Y.md`](UI-RESILIENCE-A11Y.md) for the **6 Topiary UI & Accessibility Laws**, W3C WCAG 2.2 AA rules (`2.4.11`, `2.5.8`, `3.3.8`), Deque's `57.38%` automated `axe-core` boundary, and Nielsen Norman Group response-timing rules. Reference [`../../skills/greenfield-architecture/PILLARS.md`](../../skills/greenfield-architecture/PILLARS.md) (**Pillar 5: Headless State Models**) and [`../../skills/greenfield-architecture/DASHBOARD-STYLE.md`](../../skills/greenfield-architecture/DASHBOARD-STYLE.md) for HTML reporting.

```mermaid
graph TD
    Audit["Phase 1: Inventory Screens/Components Against 5-State Matrix & WCAG 2.2 AA"] --> Headless["Phase 2: Model States & Idempotent Pending Guards in Pillar 5 Headless Hooks"]
    Headless --> Shape["Phase 3: Shape Semantic HTML, Skeletons, Empty/Error Views, Focus & 24x24px Targets"]
    Shape --> Verify["Phase 4: Playwright 5-State Visual + axe-core + Keyboard Tab/Escape Verification"]
    Verify --> Dash["Phase 5: Render & Auto-Open topiary-dashboard.html"]
```

---

## Phase 1: 5-State UI & WCAG 2.2 Gap Inventory

Inspect every target route, modal, form, and data view across two orthogonal checklists:
1. **The 5-State Screen Matrix + Mutation Safety**:
   - **1. Ideal State**: Populated data renders cleanly without text overflow on narrow/mobile viewports (`390x844`).
   - **2. Empty State**: Zero-record views explain *why* it is empty in plain language and offer a clear primary action (`Create first ...` or `Clear active filters`), never an unexplained blank box or broken table header.
   - **3. Loading State**: Reserved-height skeleton or delayed indicator (`150–250ms` delay to prevent sub-200ms spinner flicker; `CLS <= 0.1`).
   - **4. Partial / Long-Content State**: Long user names, `100+` items, pagination/truncation, and missing optional avatars/fields degrade gracefully without breaking flex/grid alignment.
   - **5. Error + Non-Destructive Recovery State**: Network `500`/offline or field validation errors show an actionable message with a `Retry` trigger **without wiping out the user's typed form inputs**.
   - **6. Idempotent In-Flight Mutation State**: Submit/destructive buttons lock against double-click races (`aria-busy="true"` / disabled while pending) and confirm destructive actions cleanly without `window.alert()` / `window.confirm()`.
2. **WCAG 2.2 Level AA Accessibility Audit**:
   - Semantic landmarks & native controls (`<button>`, `<a href>`, `<dialog>`, `<label for>`), visible focus rings not obscured by sticky bars (`2.4.7`, `2.4.11`), `>= 24x24` CSS pixel pointer targets (`2.5.8`), text/control contrast (`4.5:1` / `3:1`), `aria-live` announcements for async errors/toasts, and `prefers-reduced-motion` support.

---

## Phase 2: Headless State Modeling (Pillar 5)

Keep JSX/templates declarative by modeling lifecycle transitions inside **Pillar 5 Headless State Models / Hooks**:
- Represent async view state as a discriminated union (`status: 'loading' | 'empty' | 'ready' | 'error'`) rather than impossible boolean combinations (`isLoading && isError && data.length === 0`).
- Guard form/mutation handlers with an in-flight ref/flag (`if (isSubmitting) return;`) and preserve draft input state across failed submissions so users can correct and retry immediately.

---

## Phase 3: Semantic HTML, Edge-State & Accessibility Shaping

Apply the **6 Topiary Laws** in [`UI-RESILIENCE-A11Y.md`](UI-RESILIENCE-A11Y.md):
1. Replace clickable `<div onClick>` / `<span onClick>` elements with native `<button type="button">` (or `<a href>` for navigation) so `Enter`, `Space`, focusability, and screen-reader roles work natively (**First Rule of ARIA**).
2. Associate every form control with a programmatic `<label>`, link inline field errors via `aria-describedby` + `aria-invalid="true"`, and move focus to the first invalid field on submit failure (without blocking paste/password managers per WCAG `3.3.8`).
3. Use native `<dialog>` (or verified focus-trapped modal primitives) that traps `Tab`/`Shift+Tab`, closes on `Escape`, and **restores focus to the exact trigger element** on close.
4. Expand compact icon buttons (close `×`, row actions, pagination chevrons) to **at least `24x24` CSS pixels** (`min-h-6 min-w-6` / hit-area padding) across both desktop and `390px` mobile viewports.

---

## Phase 4: Dual Automated Verification (`axe-core` + Keyboard & 5-State Playwright)

Because automated static DOM rules (`axe-core`) catch **57.38% of accessibility issue volume** (Deque study) while missing interactive focus traps and missing empty/error states, run **both** checks (using the project's Playwright harness or an ephemeral off-tree runner cleaned up afterward):
1. **5-State & WCAG 2.2 AA `axe-core` Scan**: Render the surface in `Empty`, `Loading`, `Ideal`, and `Error` states and assert `0` Critical/Serious WCAG 2.2 AA violations (contrast, labels, ARIA roles, `target-size`).
2. **Scripted Keyboard & Double-Submit Interaction Check**:
   - Navigate primary actions purely via `Tab` / `Enter` / `Escape` (verifying focus visibility, `0` obscured focus elements behind sticky headers, and focus return after modal dismissal).
   - Trigger rapid double-click on mutation submit and assert exactly `1` network mutation fires while user draft inputs survive simulated `500` responses.

---

## Phase 5: Visual HTML Topiary Dashboard (`topiary-dashboard.html`)

Set `PROJECT_NAME` (`basename "$(git rev-parse --show-toplevel 2>/dev/null || pwd)")`) and `OUT_DIR="$HOME/private/tmp/${PROJECT_NAME}"`.

Compile `${OUT_DIR}/topiary-dashboard.html` following [`../../skills/greenfield-architecture/DASHBOARD-STYLE.md`](../../skills/greenfield-architecture/DASHBOARD-STYLE.md):
1. **UI Completeness & WCAG 2.2 AA Scorecard**: Screens shaped, 5-State coverage (`100%`), `axe-core` violations (`0`), keyboard & `24x24px` target compliance, and double-submit protection.
2. **Screen State-Machine Diagram (`<pre class="mermaid">`)**: Clean `stateDiagram-v2` showing `Loading` → `Ideal` / `Empty` / `Error` → `Non-Destructive Retry` & `Idempotent Submitting`.
3. **Per-Screen State & Accessibility Cards**: Plain-English cards detailing the states added, keyboard/screen-reader improvements, and verification proofs.

```bash
open "${OUT_DIR}/topiary-dashboard.html" 2>/dev/null || xdg-open "${OUT_DIR}/topiary-dashboard.html" 2>/dev/null || true
```
