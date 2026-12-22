# Hedgerow Perimeter Security Laws & Primary-Source Reference

Disclosed security engineering reference for [`SKILL.md`](SKILL.md).

---

## 1. Primary Sources & Hard Empirical Facts

1. **OWASP Top 10 (2021) & OWASP API Security Top 10 (2023)** (`owasp.org/Top10`, `owasp.org/API-Security`):
   - **Broken Access Control (`A01:2021`)** was observed in **94% of tested applications** across OWASP's primary dataset—ranking #1 above all cryptographic and injection flaws.
   - In API-driven systems, **`API1:2023` Broken Object Level Authorization (BOLA / IDOR)**, **`API3:2023` Broken Object Property Level Authorization (Mass Assignment)**, and **`API6:2023` Unrestricted Access to Sensitive Business Flows** represent the dominant real-world breach vectors.
2. **Empirical Research on AI-Generated Code Security**:
   - **Perry et al. (Stanford University, ACM CCS 2023 — *"Do Users Write More Insecure Code with AI Assistants?"*)** and **ETH Zurich `BaxBench` (2025, 392 backend tasks across 14 frameworks)** demonstrated that functionally passing LLM-generated backend endpoints frequently omit object-level ownership checks, path-containment checks, and race-condition locks because standard happy-path unit tests never send adversarial inputs.
3. **MITRE CWE Top 25 & OWASP ASVS v4.0.3** (`cwe.mitre.org`, `owasp.org/www-project-application-security-verification-standard`): Mandate centralized fail-closed server-side enforcement, parameterized data interpreters, strict allowlist validation, and constant-time cryptographic verification.

---

## 2. The 6 Hedgerow Perimeter Laws

### Law 1: Mandatory Dual-Key Tenant Isolation (Defeating BOLA / IDOR)
Checking *"is the user logged in?"* (`401`) does **not** verify *"does this user own object `#9482`?"* (`403`).
- **Forbidden**: `invoiceRepo.findById(req.params.id)` or `DELETE FROM invoices WHERE id = $1`.
- **Enforced**: Require the server-verified `tenantId` / `actorId` (extracted exclusively from the verified session/token, **never** from `req.body` or query params) as a mandatory parameter on Pillar 2 Repository methods:
  ```sql
  SELECT id, total_cents, status
  FROM invoices
  WHERE id = $1 AND tenant_id = $2;
  ```
  *(When supported on PostgreSQL, pair repository scoping with `ENABLE ROW LEVEL SECURITY` + `FORCE ROW LEVEL SECURITY` as defense-in-depth.)*

### Law 2: Strict Allowlist Parsing at Every Entry Boundary (Defeating Mass Assignment)
- Never bind raw client JSON/form objects into database models or internal entities.
- Validate every request body, query string, and webhook payload against an explicit allowlist schema (`z.object({ title: z.string().max(200) }).strict()` or Pydantic `extra="forbid"`). Privileged attributes (`role`, `tenantId`, `permissions`, `credits`, `emailVerified`) must only be set by dedicated server-side domain methods.

### Law 3: Zero String-Interpolated Interpreters & Canonical Path Containment
- **SQL / ORM**: 100% parameterized binds (`$1`, `?`). For dynamic `ORDER BY` column names (which cannot be bind parameters), map against a frozen `frozenset` / `Record<AllowedSortKey, SqlColumn>` allowlist.
- **OS Subprocesses**: Invoke `execFile` / `subprocess.run([bin, arg1, arg2], shell=False)`—never interpolate external strings into a shell command string.
- **Filesystem Paths (`CWE-22`)**: Resolve symlinks and `..` segments against the base directory and assert containment before opening:
  ```python
  target = ( ALLOWED_ROOT / untrusted_rel_path ).resolve()
  if not target.is_relative_to(ALLOWED_ROOT.resolve()):
      raise PermissionError("Path escapes allowed root")
  ```
- **HTML / DOM (`CWE-79`)**: Escape `<`, `>`, `&`, `"`, `'` on untrusted text, forbid `javascript:` / `data:text/html` URL schemes in user-supplied `href`/`src` links, and configure a strict `Content-Security-Policy`.

### Law 4: SSRF Network Guards & Constant-Time Webhook Verification
- **Outbound URL Fetching (`CWE-918`)**: Whenever an endpoint fetches a user-influenced URL (webhooks, link previews, imports, avatars):
  1. Allow `https:` (and `http:` only if explicitly required) schemes only.
  2. Resolve DNS once, unwrap IPv4-mapped IPv6 addresses (`::ffff:169.254.169.254`), and enforce global-unicast allowlisting (`ip.is_global`)—explicitly blocking non-global ranges (`0.0.0.0/8`, `127.0.0.0/8`, `10.0.0.0/8`, `100.64.0.0/10` CGNAT, `172.16.0.0/12`, `192.168.0.0/16`, `169.254.0.0/16` AWS/GCP/Azure IMDS, `::/128`, `::1`, `fc00::/7`, `fe80::/10`, `fd00:ec2::254`). Disable automatic cross-host redirects (or re-validate each redirect hop) and connect directly to the validated IP to prevent DNS-rebinding bypasses.
- **Inbound Webhooks (`CWE-345` / `CWE-208`)**: Verify HMAC signatures against the **exact raw request bytes** using `crypto.timingSafeEqual` / `hmac.compare_digest` (checking buffer byte-lengths first), reject timestamps older than `300s`, and track processed webhook event IDs idempotently to block replay attacks.

### Law 5: Atomic Conditional Mutations on Sensitive Business Flows (Defeating TOCTOU)
Checking a balance or quota in application memory (`if (wallet.balance >= amount)`) and updating it on the next line loses under concurrent requests (`Promise.all` burst attack):
- Enforce invariants atomically inside the database statement or `FOR UPDATE` transaction:
  ```sql
  UPDATE wallets
  SET balance_cents = balance_cents - $1
  WHERE id = $2 AND tenant_id = $3 AND balance_cents >= $1
  RETURNING balance_cents;
  ```
  Assert `rowcount == 1`; if `0`, fail closed with `409 Conflict` / `422 Insufficient Funds`.

### Law 6: Negative Exploit-Anchor Tests Are Mandatory
A security fix without an adversarial test silently regresses on the next refactor. Every `/hedgerow` remediation must leave behind an automated test asserting the **attack fails closed**:

| Vulnerability Class | Required Negative Exploit-Anchor Assertion |
| :--- | :--- |
| **BOLA / Cross-Tenant IDOR** | Seed Tenant B resource → Authenticate as Tenant A → Assert `403`/`404` **and** assert Tenant B's DB row is unchanged. |
| **Missing Function-Level Role Guard** | Authenticate as `member` (and unauthenticated `anon`) → Call `admin` endpoint → Assert `403` / `401`. |
| **Mass Assignment** | Send valid update + `"role": "admin"` / `"tenantId": "other"` → Assert `400` (strict schema) or assert privileged columns remain untouched. |
| **Path Traversal / Injection** | Send `../../.env`, `' OR 1=1--`, `<img src=x onerror=alert(1)>` → Assert rejection or harmless literal escaping. |
| **Webhook Replay / Forgery** | Send altered body with valid header, stale timestamp (`t - 600s`), and wrong-length signature → Assert `401` with `0` side effects. |
| **TOCTOU Concurrency Burst** | Fire `10` concurrent requests against a `1-use` coupon or `100-cent` balance → Assert exactly `1` succeeds and `9` reject (`balance == 0`, never negative). |
