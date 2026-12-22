---
name: soil-test
description: >-
  Observability, silent-failure elimination, PII-redacted structured logging,
  W3C trace correlation, bounded-cardinality metrics, and non-cascading
  liveness/readiness health probes. Use when eliminating swallowed errors,
  instrumenting production telemetry, hardening health checks, or running /soil-test.
---

# Soil Test (`/soil-test`) — *Experimental*

Measure what is actually happening beneath the surface of a running codebase. Systems regularly pass happy-path tests while failing blind in production due to empty `catch` blocks, unstructured `console.log` noise, leaked PII in error dumps, unbounded metric labels that OOM processes, or liveness probes that trigger database restart storms. `/soil-test` audits error-handling integrity and instruments clean, zero-PII structured telemetry across **Pillar 1 Delivery Adapters** and **Pillar 3 Gateways**.

Read [`OBSERVABILITY-STANDARDS.md`](OBSERVABILITY-STANDARDS.md) for the **6 Soil-Test Observability Laws**, Yuan et al.'s OSDI '14 `92%` error-handling study, OpenTelemetry / W3C `traceparent` rules, and the Kubernetes Liveness-vs-Readiness anti-cascade pattern. Reference [`../../skills/greenfield-architecture/PILLARS.md`](../../skills/greenfield-architecture/PILLARS.md) and [`../../skills/greenfield-architecture/DASHBOARD-STYLE.md`](../../skills/greenfield-architecture/DASHBOARD-STYLE.md) for seam placement and dashboard formatting.

```mermaid
graph TD
    Scan["Phase 1: Subsurface Scan (Swallowed Catches, Ad-Hoc Logs, PII Sinks, Health Probes)"] --> Classify["Phase 2: Error Taxonomy & Golden-Signal Boundary Map"]
    Classify --> Wire["Phase 3: Seal Silent Catches, Wire Trace-Correlated Redacted Logger & Split /livez vs /readyz"]
    Wire --> Test["Phase 4: Fault-Injection, Redaction & Cardinality Anchor Tests"]
    Test --> Dash["Phase 5: Render & Auto-Open soil-test-dashboard.html"]
```

---

## Phase 1: Subsurface Blind-Spot & Hazard Scan

Audit the repository across five failure-visibility dimensions:
1. **Silent Error Swallowing (The `92%` Outage Vector)**:
   - Hunt empty `catch {}` / `except Exception: pass` blocks, floating unhandled promises (`void asyncFn()` without `.catch`), `catch (e) { return null; }` hiding corrupt state vs. expected `NotFound`, and `TODO`/`FIXME` placeholders inside error branches.
2. **Unstructured & Uncorrelated Logging**:
   - Hunt raw `console.log` / `print` statements lacking structured JSON context (`level`, `timestamp`, `event`, `trace_id`, `error.type`), or boundary calls (HTTP routes, queues, Pillar 3 Gateways) that drop incoming W3C `traceparent` / `x-request-id` correlation headers.
3. **PII & Secret Leakage into Logs/Spans**:
   - Flag logger calls passing raw `req.headers`, `req.body`, full user records, JWTs, API keys, passwords, emails, or payment objects without a sink-level redaction filter.
4. **High-Cardinality Metric Bombs**:
   - Flag custom metrics (`counter`, `histogram`) attaching unbounded attributes such as raw URL paths (`/users/10482/orders` instead of `/users/{id}/orders`), `user_id`, `tenant_id`, IP addresses, or raw exception message strings.
5. **Cascading Health-Probe Traps**:
   - Inspect `/health`, `/healthz`, `/livez`, and `/readyz` routes: flag any **liveness** endpoint that queries a database, Redis cache, or third-party vendor API (which turns a brief downstream blip into a container restart storm and connection thundering herd).

---

## Phase 2: Error Taxonomy & Boundary Instrumentation Plan

Keep domain logic clean—centralize telemetry at architectural boundaries rather than littering every 5-line helper with log statements:
1. **Typed Domain vs. Infrastructure Errors**:
   - Distinguish expected domain rejections (`NotFound`, `ValidationFailed`, `Forbidden`, `Conflict` → `4xx`, logged at `info`/`warn` without stack-trace alarm noise) from unexpected fault conditions (`UpstreamTimeout`, `StorageUnavailable`, `InvariantViolation` → `5xx`, logged at `error` with `trace_id` and structured cause chain).
2. **Boundary-Only Golden Signals**:
   - Instrument **Latency, Traffic, Errors, and Saturation** once at **Pillar 1 Delivery Entry Middleware** and **Pillar 3 External Gateways** (recording upstream vendor name, operation, duration `ms`, retry count, and bounded outcome code).

---

## Phase 3: Deep-Seam Remediation & Probe Hardening

1. **Eliminate Swallowed Failures**:
   - Replace every silent `catch` with either explicit typed recovery (e.g., cache-miss fallback emitting a structured `cache.degraded` warning metric/log) or causal re-throw (`new GatewayError("...", { cause: err })` / `raise ... from err`) preserving the original stack trace.
2. **Centralized Redacted Structured Logger & Trace Context**:
   - Wire or harden one shared structured logger module (`AsyncLocalStorage` / `contextvars` propagating `trace_id` and `request_id` from incoming W3C `traceparent` headers, generating a fresh ID at ingress when absent).
   - Enforce automatic recursive key/pattern redaction (`authorization`, `cookie`, `password`, `secret`, `token`, `api_key`, `card`, bearer strings, and CRLF log-injection characters) at the logger sink so callers cannot accidentally leak secrets.
3. **Split Liveness (`/livez`) from Readiness (`/readyz`)**:
   - **`/livez` (Liveness)**: Shallow in-process check returning `200 OK` immediately (`0` DB/network calls, excluded from high-volume request metrics).
   - **`/readyz` (Readiness)**: Bounded-timeout (`<= 1–2s`) check of critical local persistence/config readiness returning `503` when unable to serve traffic so load balancers drain gracefully without killing the process.

---

## Phase 4: Fault-Injection & Redaction Anchor Verification

Write deterministic automated tests verifying observability invariants before finishing:
1. **Fault-Propagation Anchor**: Inject a simulated Pillar 3 Gateway timeout/500 and assert the error is logged once with `trace_id`, `error.type`, and causal chain (zero silent `200 OK` empty responses, zero leaked raw stack traces in external HTTP JSON responses).
2. **PII / Secret Redaction Anchor**: Pass a mock payload containing `Authorization: Bearer sk_live_123`, `password`, and `cookie` into the logger and assert `[REDACTED]` replaces every sensitive value in captured output (`0` raw secret substrings).
3. **Liveness Isolation Anchor**: Simulate a down database connection and assert `/livez` still returns `200 OK` while `/readyz` returns `503 Service Unavailable`.

---

## Phase 5: Visual HTML Soil-Test Dashboard (`soil-test-dashboard.html`)

Set `PROJECT_NAME` (`basename "$(git rev-parse --show-toplevel 2>/dev/null || pwd)")`) and `OUT_DIR="$HOME/private/tmp/${PROJECT_NAME}"`.

Compile `${OUT_DIR}/soil-test-dashboard.html` following [`../../skills/greenfield-architecture/DASHBOARD-STYLE.md`](../../skills/greenfield-architecture/DASHBOARD-STYLE.md):
1. **Subsurface Health Scorecard**: Silent `catch` blocks eliminated, trace correlation coverage across routes & gateways, PII/secret redaction status (`100%`), metric cardinality safety, and `/livez` vs. `/readyz` separation.
2. **Signal & Trace Propagation Diagram (`<pre class="mermaid">`)**: Visual flow showing `Ingress (traceparent)` → `Delivery Middleware (Golden Signals)` → `Domain Seam` → `Pillar 3 Gateway Span` → `Redacted Structured Log Sink`.
3. **Blind-Spot Remediation Cards**: Plain-English cards (*What failure was previously invisible or unsafe?*, *How is it surfaced and protected now?*, *Fault-injection & redaction test proof*).

```bash
open "${OUT_DIR}/soil-test-dashboard.html" 2>/dev/null || xdg-open "${OUT_DIR}/soil-test-dashboard.html" 2>/dev/null || true
```
