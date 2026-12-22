---
name: hedgerow
description: >-
  Whole-repository perimeter security audit, Broken Object Level Authorization
  (BOLA/IDOR) and multi-tenant isolation hardening, injection/SSRF/webhook
  defense, and negative exploit-anchor testing. Use when auditing application
  security, hardening authz and tenant boundaries, hunting vulnerabilities, or
  running /hedgerow.
---

# Hedgerow (`/hedgerow`) — *Experimental*

Plant a thorny, fail-closed defensive perimeter around every entrypoint, tenant boundary, and external sink in the codebase. While `/survey` checks Pillar 4 policy guards on a single PR diff, `/hedgerow` performs a **whole-repository adversarial security audit**—enumerating every route, server action, RPC handler, webhook, background job, and storage query, attempting to break object-level tenant authorization and input boundaries, sealing exposed gaps at deep seams, and locking every fix with a **deterministic negative exploit-anchor test**.

Read [`SECURITY-PERIMETER.md`](SECURITY-PERIMETER.md) for the **6 Hedgerow Perimeter Laws**, the **Attack-Surface Disproof Matrix**, and primary-source research (OWASP Top 10, OWASP API Security Top 10, CWE Top 25, Stanford CCS & ETH Zurich `BaxBench`). Reference [`../../skills/greenfield-architecture/PILLARS.md`](../../skills/greenfield-architecture/PILLARS.md) for **Pillar 3/4** seams and [`../../skills/greenfield-architecture/DASHBOARD-STYLE.md`](../../skills/greenfield-architecture/DASHBOARD-STYLE.md) for plain-English HTML reporting.

```mermaid
graph TD
    Map["Phase 1: Complete Entrypoint, Trust-Boundary & Secret Inventory"] --> RedTeam["Phase 2: 6-Vector Adversarial Disproof Audit (BOLA, Mass-Assign, Injection, SSRF, Race, Secrets)"]
    RedTeam --> ExploitTest["Phase 3A: Write Failing Negative Exploit-Anchor Tests (RED)"]
    ExploitTest --> Harden["Phase 3B: Seal Guards, Tenant Predicates & Input Schemas (GREEN)"]
    Harden --> Verify["Phase 4: Dependency CVE Check & Full Suite Regression Gate"]
    Verify --> Dash["Phase 5: Render & Auto-Open hedgerow-dashboard.html"]
```

---

## Phase 1: Full Entrypoint & Trust-Boundary Inventory

Do not sample a few files—enumerate **100% of untrusted entrypoints** across the repository:
1. **Delivery Surfaces**: HTTP routes, GraphQL/tRPC resolvers, Next.js Server Actions, WebSockets, CLI arguments reading external input, cron/webhook endpoints, and file-upload handlers.
2. **Data & Tenancy Boundaries**: Identify the canonical tenant/owner key (`tenantId`, `orgId`, `userId`; check `GLOSSARY.md` when present) and map every Pillar 2 Repository / ORM query mutating or reading tenant-owned tables.
3. **Outbound & Crypto Sinks**: Outbound HTTP fetchers, shell/subprocess calls, filesystem readers/writers, raw SQL/HTML renderers, JWT/session verifiers, webhook HMAC handlers, and `.env*` / secret references.

---

## Phase 2: 6-Vector Adversarial Disproof Audit

Audit every inventoried entrypoint against the **6 Hedgerow Perimeter Laws** in [`SECURITY-PERIMETER.md`](SECURITY-PERIMETER.md) (for multi-subsystem repositories, partition read-only `research` red-team scanners by domain or attack vector):

1. **Vector 1 — Broken Object Level & Function Level Authorization (`OWASP A01` / `API1:2023 BOLA`)**:
   - Hunt routes missing declarative Pillar 4 `withRole()` / `requireAuth()` wrappers **and** Repository lookups querying by `id` alone (`WHERE id = :id`) without binding the caller's authenticated `tenantId`/`ownerId` (`WHERE id = :id AND tenant_id = :authenticatedTenantId`).
2. **Vector 2 — Mass Assignment & Schema Over-Posting (`OWASP API3:2023`)**:
   - Flag handlers passing raw `req.body` / `formData` directly into ORM `.create()` / `.update()` where attacker-injected `role`, `isAdmin`, `tenantId`, `plan`, or `balance` fields could overwrite privileged columns.
3. **Vector 3 — Injection & Path Traversal (`CWE-89`, `CWE-79`, `CWE-78`, `CWE-22`)**:
   - Flag string-concatenated SQL, `dangerouslySetInnerHTML` / unescaped HTML templates, `child_process.exec` / `subprocess(..., shell=True)`, and file paths joined without `resolve()` + root-containment verification.
4. **Vector 4 — SSRF, Forged Webhooks & Auth/Session Weaknesses (`CWE-918`, `CWE-345`, `CWE-352`)**:
   - Flag user-controlled URL fetches lacking private-IP/cloud-metadata (`169.254.169.254`) blocking, webhooks comparing HMAC digests with `===` instead of constant-time `timingSafeEqual` + timestamp replay checks, permissive `CORS: *` with credentials, or missing `HttpOnly`/`Secure`/`SameSite` cookie attributes.
5. **Vector 5 — Business-Flow Race Conditions / TOCTOU (`OWASP API6:2023`, `CWE-362`)**:
   - Flag read-then-write balance deductions, coupon redemptions, quota checks, or invite claims lacking atomic conditional SQL updates (`WHERE remaining > 0`) or row locks (`FOR UPDATE`) + idempotency keys.
6. **Vector 6 — Hardcoded Secrets & Supply-Chain CVEs**:
   - Scan tracked files for leaked API keys/tokens (never print secret values in output—report `file:line` and key name only!) and run the ecosystem's built-in dependency vulnerability audit (`npm audit --omit=dev`, `pip-audit`, `cargo audit`, `govulncheck` when available).

---

## Phase 3: Exploit-Anchor Test First (`RED`) -> Deep-Seam Hardening (`GREEN`)

*(If the user requested a read-only security audit report only, skip code edits and proceed directly to Phase 5 with prioritized remediation cards. Otherwise, remediate findings as follows:)*

1. **Write a Negative Exploit-Anchor Test First (`RED`)**:
   - For every confirmed `[CRITICAL]` / `[HIGH]` / `[MEDIUM]` vulnerability, write a deterministic automated test demonstrating the exploit payload (e.g., *Authenticated User in Tenant A requests or mutates Tenant B's `invoiceId`*, *POST payload injects `"role": "admin"`*, *Path `"../../etc/passwd"`*, or *10 concurrent coupon redemption requests*):
   - Confirm the test **fails (`RED`)** against the unpatched seam.
2. **Harden at the Authoritative 8-Pillar Seam (`GREEN`)**:
   - Fix access control in **Pillar 4 Declarative Policy Guards** + **Pillar 2 Repository mandatory tenant predicates** (or PostgreSQL RLS)—never scatter ad-hoc `if` checks across views.
   - Enforce strict allowlist schemas at entry boundaries, constant-time HMAC + replay guards inside **Pillar 3 Gateways**, parameterized queries/argv arrays, and atomic transactional constraints.
   - Re-run the negative exploit-anchor test and confirm it turns **`GREEN`** (deterministically returning `401`/`403`/`400`/`409` with zero state mutation).

---

## Phase 4: Full Regression & Zero-Secret Verification

1. Run the complete repository unit, integration, E2E, and typecheck suite (`100% GREEN`) to prove security hardening broke zero legitimate user flows.
2. Re-verify zero tracked secrets and zero unguarded routes in the Entrypoint Coverage Ledger (`100%` of routes mapped to an explicit public or guarded classification).

---

## Phase 5: Visual HTML Hedgerow Dashboard (`hedgerow-dashboard.html`)

Set `PROJECT_NAME` (`basename "$(git rev-parse --show-toplevel 2>/dev/null || pwd)")`) and `OUT_DIR="$HOME/private/tmp/${PROJECT_NAME}"`.

Compile `${OUT_DIR}/hedgerow-dashboard.html` following [`../../skills/greenfield-architecture/DASHBOARD-STYLE.md`](../../skills/greenfield-architecture/DASHBOARD-STYLE.md) (plain English, zero leaked secret values, Mermaid v11 ESM):
1. **Perimeter Posture Scorecard**: Total entrypoints audited (`100%`), vulnerabilities sealed by severity (`Critical / High / Medium / Low`), tenant-isolation coverage, dependency CVE status, and negative exploit-anchor tests passing.
2. **Trust-Boundary & Perimeter Map (`<pre class="mermaid">`)**: Visual diagram showing how untrusted requests pass through TLS/Headers → Strict Input Schema → Pillar 4 Auth/Tenant Guard → Tenant-Scoped Pillar 2 Repository & SSRF/HMAC-Guarded Pillar 3 Gateways.
3. **Entrypoint Authorization Matrix**: Scannable table of every route/action, required role/tenant guard, input schema, and verification test.
4. **Vulnerability & Exploit-Proof Cards**: Plain-English cards (*How could an attacker abuse this?*, *How did we seal the boundary?*, *Negative test proving the attack is blocked*).

```bash
open "${OUT_DIR}/hedgerow-dashboard.html" 2>/dev/null || xdg-open "${OUT_DIR}/hedgerow-dashboard.html" 2>/dev/null || true
```
