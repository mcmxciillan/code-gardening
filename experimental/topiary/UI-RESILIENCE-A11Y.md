# Topiary UI Resilience & WCAG 2.2 Accessibility Reference

Disclosed UI state-engineering and accessibility specification for [`SKILL.md`](SKILL.md).

---

## 1. Primary Sources & Hard Empirical Facts

1. **W3C WCAG 2.2 Official Recommendation (Oct 2023)** (`w3.org/TR/WCAG22/`) & **W3C Using ARIA** (`w3.org/TR/using-aria/#rule1`):
   - **First Rule of ARIA**: *"If you can use a native HTML element or attribute with the semantics and behavior you require already built in, instead of re-purposing an element and adding an ARIA role, state or property to make it accessible, then do so."*
   - **Key Level AA Criteria**: `1.4.3` Contrast Minimum (`4.5:1` normal text, `3:1` large text), `1.4.11` Non-Text Contrast (`3:1` controls/boundaries), `2.1.1`/`2.1.2` Keyboard & No Keyboard Trap, `2.4.7` Focus Visible, **`2.4.11` Focus Not Obscured (Minimum)**, **`2.5.7` Dragging Movements** (single-pointer alternative required), **`2.5.8` Target Size (Minimum) (`24x24` CSS px)**, and **`3.3.8` Accessible Authentication** (never block paste or password managers).
2. **Deque Systems Automated Accessibility Coverage Study** (`deque.com/automated-accessibility-coverage-report/`, analyzing `13,000+` pages and `~300,000` issues):
   - Automated `axe-core` engines catch **57.38% of total real-world accessibility issue volume** with near-zero false positives—meaning `axe-core` is mandatory baseline hygiene, while the remaining **42.62%** (keyboard tab order, focus restoration, obscured sticky-header focus, meaningful live announcements) **must** be verified via scripted interaction and semantic code audit.
3. **The 5-State UI Stack & Response-Time Thresholds**:
   - Scott Hurff (*Designing Products People Love* — The **5 States of Every UI View**: *Ideal, Empty, Loading, Partial, Error*).
   - Jakob Nielsen / Nielsen Norman Group (*Response Times: The 3 Important Limits*, `nngroup.com/articles/response-times-3-important-limits/`): `<100ms` feels instantaneous (showing a 60ms spinner causes jarring flicker—delay loading indicators `150–250ms` or match exact skeleton dimensions), `1.0s` maintains user flow of thought, and `>10s` requires explicit progress feedback and cancelability.

---

## 2. The 6 Topiary UI & Accessibility Laws

### Law 1: Every Data Surface Implements All 5 States via Discriminated Unions
Never represent screen state with independent booleans (`loading: boolean; error: string | null; items: T[]`) that permit impossible visual states (e.g., rendering an Empty state banner *while* an Error toast and Loading spinner are active):
```ts
export type ViewState<T> =
  | { status: 'loading' }
  | { status: 'empty'; filterActive: boolean }
  | { status: 'ready'; data: T; isPartial: boolean }
  | { status: 'error'; message: string; retry: () => void };
```
- **Empty-Filter Distinction**: Differentiate *"You haven't created any invoices yet [Create Invoice]"* from *"No invoices match search `'xyz'` [Clear Filters]"*.

### Law 2: Non-Destructive Error Recovery & Idempotent In-Flight Mutations
1. **Never Wipe User Input on Submit Failure**: Keep form values intact when validation or network `500` errors occur, announce the failure via `role="alert"` / `aria-live="polite"`, and let the user retry with 1 click/keypress.
2. **Block Double-Submit Races**: Guard async submit handlers synchronously (`if (pendingRef.current) return;`), set `aria-busy="true"` on the active button, and attach an `Idempotency-Key` on critical financial/creation requests.
3. **Zero Blocking Browser Dialogs**: Never call `window.alert()`, `window.confirm()`, or `window.prompt()` (Pillar 5 violation)—use accessible inline confirmations or `<dialog>` modals.

### Law 3: Native HTML Semantics First (`<button>`, `<a href>`, `<dialog>`, `<label>`)
- **Actions vs. Navigation**: Mutating state or opening a dialog uses `<button type="button">`; navigating to a URL uses `<a href="...">` (preserving middle-click, cmd-click, and screen-reader link lists). Never attach `onClick` to a bare `<div>`, `<span>`, or `<svg>`.
- **Icon-Only Buttons**: Every icon-only button requires an explicit accessible name (`aria-label="Close invoice details"` or visually hidden text) while marking decorative SVGs `aria-hidden="true"`.

### Law 4: Unobscured Focus Management & Complete Keyboard Operability (`WCAG 2.1.1`, `2.4.7`, `2.4.11`)
- Never apply `outline: none` without a high-contrast `:focus-visible` ring (`>= 3:1` contrast against surrounding surface).
- Apply `scroll-margin-top` / `scroll-padding-top` matching sticky header heights so keyboard-focused elements are never hidden behind fixed navbars or sticky footers (`WCAG 2.4.11`).
- Modal dialogs must move initial focus inside the dialog, keep `Tab` cycling within the open modal, close on `Escape`, and return focus to the invoking trigger on close.

### Law 5: `24x24` CSS Pixel Minimum Hit Targets & Overflow-Safe Responsive Layouts (`WCAG 2.5.8`)
- Every interactive button, checkbox, dismiss icon, filter chip, and pagination control must provide **at least `24x24` CSS pixels** of clickable box area (or `24px` non-overlapping center-to-center spacing) at both desktop (`1280px`) and mobile (`390px`) widths.
- Handle long unbroken strings/emails/URLs in Partial/Ideal states (`truncate` / `break-words` / `min-w-0` inside flex/grid items) so `document.documentElement.scrollWidth <= window.innerWidth` (`0` accidental horizontal page scroll).

### Law 6: Zero Layout Shift Skeletons & Reduced-Motion Respect
- Match loading skeleton heights/aspect ratios to loaded cards so swapping `loading -> ready` produces `CLS <= 0.1`.
- Wrap decorative animations and smooth scrolling in `@media (prefers-reduced-motion: no-preference)` (or disable transitions under `prefers-reduced-motion: reduce`).
