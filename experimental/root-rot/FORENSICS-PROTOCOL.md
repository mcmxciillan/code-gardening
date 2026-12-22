# Root-Rot Forensic Debugging Protocol & Primary-Source Reference

Disclosed scientific debugging and automated regression-isolation reference for [`SKILL.md`](SKILL.md).

---

## 1. Primary Sources & Hard Empirical Foundations

1. **Systematic Debugging, Infection Chains & Delta Debugging**: Andreas Zeller (*Why Programs Fail: A Guide to Systematic Debugging*, Morgan Kaufmann / Saarland University; Zeller & Hildebrandt, *"Simplifying and Isolating Failure-Inducing Input"*, IEEE TSE 2002):
   - Every failure follows a causal **Infection Chain**: a static code **Defect** executes, creating a runtime state **Infection** (first divergence from sane invariants), which **Propagates** across function calls until manifesting externally as an observable **Failure**. Patching the Failure site masks the Infection and spawns secondary data corruption.
   - **Delta Debugging (`ddmin`)** reduces failure-inducing inputs or change sets in $O(\log N)$ best-case binary splits ($O(N^2)$ worst-case) to a **1-minimal** test case (removing any single remaining element makes the failure disappear).
2. **Official `git-bisect` Exit-Code Specification** (`git-scm.com/docs/git-bisect`):
   - `git bisect run <cmd>` performs binary search over the commit DAG in $\lceil \log_2(N) \rceil$ steps (`1,000` commits $\approx 10$ executions) using strict exit-code semantics:
     - **`0`**: Commit is **good** (bug absent).
     - **`1..127` (except `125`)**: Commit is **bad** (bug reproduced).
     - **`125`**: Commit **cannot be tested** (compile error, missing migration, broken intermediate build) — Git executes `git bisect skip` and tests an adjacent revision instead of misattributing blame!
     - **`128..255` (e.g., `255` from `exit -1` or `128 + SIGKILL/SIGSEGV`)**: Immediately **aborts** `git bisect run`!
3. **Google SRE Troubleshooting & Blameless Postmortems** (Beyer et al., *Site Reliability Engineering*, Google, Ch. 12 *Effective Troubleshooting* & Ch. 15 *Postmortem Culture*):
   - Replaces random trial-and-error edits with a strict **Observe → Hypothesize → Predict → Test/Falsify** loop; treats human mistakes as symptoms of missing architectural guardrails rather than root causes.

---

## 2. The 6 Forensic Laws of `/root-rot`

### Law 1: Never Mutate Source Code Before Falsifying Alternative Hypotheses
AI agents frequently fall into a **Guess-and-Patch Death Spiral**—editing 3 files on an unverified theory, failing, adding workarounds on top of the failed edit, and obscuring the original symptom.
- **Rule**: Keep `git diff` completely empty during Phases 1–3. All diagnostic probes run either via ephemeral tests, read-only queries, or inside an isolated `${OUT_DIR}/bisect-tree` worktree.

### Law 2: Safe Detached-Worktree `git bisect run` Wrapper Template
Never run `git bisect` inside the user's active checkout (which checks out historical commits over uncommitted files or active dev servers). Always run inside a temporary detached worktree and clamp exit codes strictly below `128`:

```bash
#!/usr/bin/env bash
# ${OUT_DIR}/bisect-probe.sh — POSIX-safe git bisect run harness
# Intentionally omit 'set -e' so crash signals (128..255) are captured and clamped below.
set -u
PROBE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# 1. Build / compile prerequisite; if untestable at this commit, return 125 (SKIP)
npm run build --silent >/dev/null 2>&1 || exit 125

# 2. Execute the deterministic minimal reproduction check co-located in PROBE_DIR
python3 "${PROBE_DIR}/repro_check.py"
RC=$?

if [ "${RC}" -eq 0 ]; then
  exit 0    # GOOD: regression absent
elif [ "${RC}" -eq 125 ]; then
  exit 125  # SKIP: environment/setup untestable
else
  exit 1    # BAD: clamp crashes/segfaults (128..255) to 1 so git bisect does not abort!
fi
```

### Law 3: Minimize the Reproducer First (`10s` Probe $\times 10$ Steps = `100s`; `10m` Suite $\times 10$ Steps = `100m`)
Never feed a 15-minute full E2E suite into `git bisect run`:
- Apply **Delta Debugging (`ddmin`)** upfront: strip unrelated routes, mock slow unrelated third-party calls, and shrink input records from `10,000` lines down to the `1–3` fields/events required to trigger the invariant failure in `<5 seconds`.

### Law 4: Cure the Origin Defect, Not the Downstream Crash
Before writing the fix, answer two mandatory questions:
1. **Where did program state first diverge from domain invariants (*Infection*)?**
2. **Which 8-Pillar boundary failed to prevent or contain that divergence (*Defect*)?**
   - *Example*: If `renderInvoiceTotal()` throws `TypeError: Cannot read 'cents' of undefined` because `StripeWebhookGateway` accepted a malformed refund payload without validation, adding `invoice?.amount?.cents ?? 0` in the React view hides silent \$0 invoices! The true fix belongs in **`StripeWebhookGateway` (Pillar 3)** rejecting/normalizing malformed payloads + **Pillar 1** strict non-nullable `InvoiceAmount` domain typing.

### Law 5: Binomial Confidence Gate for Flaky / Race-Condition Bugs ("Heisenbugs")
If a bug manifests with probability $p$ per execution ($0 < p < 1$), `1` passing run has false-negative probability $(1 - p)$:
- First increase $p \to 1.0$ wherever possible using deterministic concurrency barriers (e.g., launching `N` workers gated on a shared `Event`/`Promise` barrier or deterministic fake timer).
- When scheduler jitter remains part of the reproduction, require $K$ consecutive passing trials chosen so $(1 - p)^K < 0.01$ (at minimum `20` consecutive green runs for an observed `>= 15%` flake rate) before marking the defect resolved.

### Law 6: Every Incident Closes With a Blameless Class-Level Guardrail
Ask not only *"Does this specific input pass now?"* but *"Why was this bug class expressible in our seams?"* Pair every point fix with an architectural invariant (strict schema parse, non-null type, transactional constraint, or linter/anchor test) so sibling routes cannot repeat the same fault.
