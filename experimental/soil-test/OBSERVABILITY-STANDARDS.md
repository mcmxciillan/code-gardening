# Soil-Test Observability Laws & Primary-Source Reference

Disclosed reliability and observability engineering reference for [`SKILL.md`](SKILL.md).

---

## 1. Primary Sources & Hard Empirical Facts

1. **The `92%` Catastrophic Error-Handling Finding**: Ding Yuan et al. (*"Simple Testing Can Prevent Most Critical Failures: An Analysis of Production Failures in Distributed Data-Intensive Systems"*, USENIX **OSDI 2014**, analyzing 198 real production outages): **92% of catastrophic system failures** were triggered by incorrect handling of non-fatal errors explicitly signaled in code—specifically empty catch blocks, ignored return errors, `TODO`/`FIXME` exception handlers, and over-broad catch clauses aborting or corrupting state.
2. **W3C Trace Context & OpenTelemetry Specification** (`w3.org/TR/trace-context/`, `opentelemetry.io/docs/specs/otel/`):
   - Standardizes distributed correlation via the `traceparent` header (`00-<32-hex-trace-id>-<16-hex-parent-id>-<2-hex-trace-flags>`), linking logs, traces, and metrics without vendor lock-in.
   - OpenTelemetry SDK metric streams default to a hard cap (~`2,000` distinct attribute combinations per metric stream); attaching high-cardinality identifiers (`user_id`, raw URL paths, dynamic error messages) triggers `otel.metric.overflow`, heap bloat, and GC CPU stalls.
3. **Google SRE Four Golden Signals & Health Probe Separation** (Beyer et al., *Site Reliability Engineering*, Google, Ch. 6 *Monitoring Distributed Systems*; Kubernetes Official Liveness/Readiness Probe Documentation, `kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/`):
   - Measure **Latency** (distinguishing successful requests from fast-failing `500` errors!), **Traffic**, **Errors**, and **Saturation**.
   - Liveness probes that query shared databases convert transient DB slowdowns into synchronized pod kills and connection-pool thundering herds.
4. **OWASP Logging Cheat Sheet** (`cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html`): Mandates sink-level secret/PII redaction and newline/control-character sanitization to prevent log-forging (`CWE-117`) and credential exposure (`CWE-532`).

---

## 2. The 6 Soil-Test Observability Laws

### Law 1: Zero Silent Catch Blocks & Zero Cause-Stripping Re-Throws
Every caught error must do at least one of three explicit actions:
1. **Recover deterministically** from a specific expected condition (catching `ENOENT`—never bare `catch (e)`—and recording a structured fallback metric/event when degraded).
2. **Wrap with domain context while preserving `cause`** (`throw new BillingGatewayError("Stripe charge failed", { cause: err })` or Python `raise BillingGatewayError(...) from err`).
3. **Translate once at the top-level Delivery Boundary** into a deterministic client status code + correlation ID (`{ error: "SERVICE_UNAVAILABLE", requestId }`) while emitting one structured `error` log entry with full internal stack/cause details.

### Law 2: Log Once at the Boundary ("Catch & Throw" Double-Logging Ban)
Logging an exception inside a Repository, logging it again in a Service, and logging it a third time in the HTTP Route triples log volume and makes incident error-rate graphs useless:
- **Rule**: Enrich errors with structured context as they bubble upward; **emit the `error` log record once** at the outermost Delivery / Worker boundary that handles or terminates the unit of work.

### Law 3: Propagate `trace_id` / `request_id` Automatically via Context, Not Function Arguments
Do not pollute domain function signatures with `(logger, traceId)` plumbing:
- Parse incoming `traceparent` (or `x-request-id`) in a thin ingress middleware, store `{ traceId, spanId, requestId }` in runtime async context (`node:async_hooks` `AsyncLocalStorage`, Python `contextvars`, Go `context.Context`), echo `x-request-id` on the response, and forward `traceparent` on outbound **Pillar 3 Gateway** requests.

### Law 4: Enforce Sink-Level PII & Secret Redaction
Developers eventually log a full request or config object under pressure. Make the logger safe by construction:
- Recursively redact any key matching `/^(authorization|cookie|set-cookie|password|passwd|secret|token|x-api-key|api[-_]?key|id[-_]?token|access[-_]?token|refresh[-_]?token|private[-_]?key|client[-_]?secret|ssn|cvv|card[-_]?number)$/i` and scrub inline RFC 6750 `Bearer [A-Za-z0-9._~+/=-]+` / `sk_(live|test)_[A-Za-z0-9]+` patterns before serialization.
- Escape or strip raw `\r`/`\n` control characters in string fields when writing line-delimited logs.

### Law 5: Keep Metric Labels Strictly Bounded-Cardinality; Put High-Cardinality IDs in Logs/Spans
| Safe on Metrics (Bounded Cardinality `< 100` values) | Forbidden on Metrics (Put on Structured Logs / Trace Spans Instead) |
| :--- | :--- |
| `http.request.method` (`GET`, `POST`) | Raw URL with IDs (`/api/orders/9918273`) |
| `http.route` template (`/api/orders/:id`) | `user_id`, `tenant_id`, `email`, `session_id`, `request_id` |
| `http.response.status_code` (`200`, `403`, `503`) | Client IP address or `User-Agent` full string |
| `gateway.name` (`stripe`, `ses`) & `error.type` (`timeout`, `rate_limit`) | Raw `err.message` or SQL statement text |

### Law 6: Decouple Liveness (`/livez`) From Readiness (`/readyz`)
- **`GET /livez`**: Answers *"Is this OS process wedged/deadlocked?"* Returns `200 { "status": "alive" }` immediately from memory. **Never** calls SQL, Redis, queues, or external HTTP APIs.
- **`GET /readyz`**: Answers *"Should the load balancer route user traffic to this instance right now?"* Executes fast, timeout-bounded (`<= 1500ms`) checks on required local dependencies (e.g., `SELECT 1` on primary DB pool) and returns `503` when degraded—shedding traffic without restarting healthy processes.
