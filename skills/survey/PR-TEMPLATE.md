# Pull Request: [Title describing change concisely]

## 1. Traceability & Context
- **Related Spec**: `[docs/specs/SPEC-ID-name.md]` (or Issue / Ticket `#123`)
- **Primary Domain / Subsystem**: `[e.g., Auth, Storage, Billing, Content, UI]`
- **Refactoring Type**: `[Greenfield Feature | /espalier Minimal Feature | /kudzu Parallel Swarm | /deforestation Seam Overhaul | /bushog Bug Batch | /bonsai Code & Dependency Pruning | /greenhouse Unit & E2E Test Suite | /seed-catalog Vocabulary & Docs | /garden-party Showcase]`

---

## 2. Summary of Changes
- **Problem Solved**: [Why was this change necessary? What architectural friction or bug was resolved?]
- **Architectural Solution**: [How was this built using deep modules, anti-corruption gateways, or headless hooks?]
- **Involved Files & Seams**:
  - `path/to/module.ts` (Deep Domain Module / Repository)
  - `path/to/adapter.ts` (Thin Delivery Adapter)
  - `path/to/hook.ts` (Headless State Model)

---

## 3. Structural Before / After
```mermaid
graph TD
    subgraph "Before (Friction / Leaky Abstraction)"
        B_Caller["Delivery / UI"] --> B_Storage[("Direct DB / Storage")]
        B_Caller --> B_Vendor["Raw Vendor API"]
    end

    subgraph "After (Deep Seam / Decoupled)"
        A_Caller["Delivery Adapter (<30 lines)"] --> A_Guard["Declarative Guard"]
        A_Guard --> A_Deep["Deep Domain Module"]
        A_Deep --> A_Storage[("Transactional Storage + Invariants")]
        A_Deep --> A_Gateway["Anti-Corruption Gateway"]
        A_Gateway --> A_Vendor["Vendor API"]
    end
```

---

## 4. Visual UI Proof (Before vs. After — Temporary Playwright)
*(Mandatory whenever any UI view, component, route, style, or HTML surface is touched; temporary Playwright scripts and detached worktrees are cleaned up after capture. Write `N/A — Non-UI Change` only when zero rendered UI surfaces are affected.)*

| UI Surface / Route & Viewport | Before (`<BASE_SHORT_SHA>`) | After (`<HEAD_SHORT_SHA>`) | Visual Delta & Interaction Verified |
| :--- | :--- | :--- | :--- |
| `[e.g., /settings/billing — Desktop 1280x800]` | `![Before](https://github.com/<owner>/<repo>/blob/pr-assets/<branch>/before-desktop.png?raw=true)` | `![After](https://github.com/<owner>/<repo>/blob/pr-assets/<branch>/after-desktop.png?raw=true)` | `[Plain-English summary of rendered UI change, states exercised, and 0 console/page errors]` |
| `[e.g., /settings/billing — Mobile 390x844]` | `![Before Mobile](https://github.com/<owner>/<repo>/blob/pr-assets/<branch>/before-mobile.png?raw=true)` | `![After Mobile](https://github.com/<owner>/<repo>/blob/pr-assets/<branch>/after-mobile.png?raw=true)` | `[Responsive layout & overflow check]` |

---

## 5. Acceptance Criteria Verification Matrix

| Acceptance Criteria (from Spec / Ticket) | Implementation Status | Evidence / Verification Test |
| :--- | :--- | :--- |
| **AC-1**: [Criterion description] | `PASSED` / `VERIFIED` | `path/to/test.ts#L45` |
| **AC-2**: [Criterion description] | `PASSED` / `VERIFIED` | `path/to/test.ts#L78` |
| **AC-3**: [Criterion description] | `PASSED` / `VERIFIED` | `path/to/test.ts#L112` |

---

## 6. The 8-Pillars Compliance Scorecard

- [ ] **Pillar 1 (Entities & Types)**: Explicit domain typing with zero `any` or loose casts.
- [ ] **Pillar 2 (Invariants & Compliance)**: Atomic cascades, audit logs, and versioning snapshots executed within transaction.
- [ ] **Pillar 3 (External Boundaries)**: External services isolated behind domain-native Anti-Corruption Gateways.
- [ ] **Pillar 4 (Authorization & Guards)**: Permissions enforced declaratively via higher-order wrappers (`withRole()`).
- [ ] **Pillar 5 (Headless State & UI)**: UI state, validation, and optimistic updates decoupled into headless hooks.
- [ ] **Pillar 6 (Locality & Barrels)**: Single-consumer files co-located; shared subsystems exported via clean `index.ts`.
- [ ] **Pillar 7 (Projections & Performance)**: Zero N+1 queries; composite projections utilized.
- [ ] **Pillar 8 (Anchor Quality Gates)**: 100% Zero-Storage in delivery routes; statement/branch test coverage >=85%.

---

## 7. Test Verification & Proof
```
[Paste output of test runner showing 100% passing tests and coverage metrics]
```
