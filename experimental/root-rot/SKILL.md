---
name: root-rot
description: >-
  Scientific incident forensics, mysterious regression root-cause isolation,
  worktree-isolated automated git bisect (with exit code 125 skip discipline),
  delta debugging input minimization, and permanent regression anchors. Use when
  hunting unknown regressions, flaky Heisenbugs, production incidents, or running /root-rot.
---

# Root Rot (`/root-rot`) — *Experimental*

Diagnose mysterious regressions, intermittent "Heisenbugs," and production incidents whose root cause or introducing commit is unknown. While `/bushog` clears batches of *already-identified* defect tickets in parallel, `/root-rot` executes **scientific forensic root-cause isolation**—forbidding "shotgun debugging" (mutating files on unverified guesses), shrinking failing inputs via **Delta Debugging**, pinpointing exact offending commits via worktree-isolated **`git bisect run`**, tracing backward along the **Defect → Infection → Propagation → Failure** chain to fix the true origin seam, and locking a statistically verified regression anchor.

Read [`FORENSICS-PROTOCOL.md`](FORENSICS-PROTOCOL.md) for the **6 Forensic Root-Cause Laws**, official `git bisect run` exit-code physics (`0` / `1` / `125` / `<128`), Andreas Zeller's **Infection Chain & Delta Debugging**, and Google SRE's **Hypothetico-Deductive Elimination Ledger**. Reference [`../../skills/greenfield-architecture/PILLARS.md`](../../skills/greenfield-architecture/PILLARS.md) and [`../../skills/greenfield-architecture/DASHBOARD-STYLE.md`](../../skills/greenfield-architecture/DASHBOARD-STYLE.md).

```mermaid
graph TD
    Triage["Phase 1: Symptom Capture, Blast-Radius Stabilization & Minimal Repro (ddmin)"] --> Bisect["Phase 2: Detached-Worktree git bisect run (0=Good, 1=Bad, 125=Skip) & Hypothesis Ledger"]
    Bisect --> Origin["Phase 3: Trace Failure <- Propagation <- Infection <- Root Defect at 8-Pillar Seam"]
    Origin --> Fix["Phase 4: Failing Anchor (RED) -> Root-Seam Cure (GREEN) -> Multi-Trial Heisenbug Gate"]
    Fix --> Dash["Phase 5: Blameless Postmortem & Auto-Open root-rot-dashboard.html"]
```

---

## Phase 1: Symptom Stabilization & Minimal Deterministic Reproduction

1. **Freeze Evidence & Assess Immediate Blast Radius**:
   - Capture exact failure symptoms: stack traces, `trace_id` correlated logs, failing inputs, environment/config diffs, and known last-good time or Git ref (if any).
   - *(Live Incident Note)*: If the user reports an active production emergency, surface the fastest safe **containment / rollback option** first (e.g., revert commit/flag/traffic shift) before deep code surgery.
2. **Construct an Automated Minimal Reproduction Probe (`ddmin`)**:
   - Shrink large failing payloads, multi-step UI flows, or 500-line test fixtures using **Delta Debugging** (binary-halving input chunks while the failure still triggers) until you have a standalone command/test reproducing the failure in seconds.
   - **Intermittent / Concurrency Bugs**: Control non-determinism (pin clocks, PRNG seeds, network latency, or spawn concurrent `Promise.all` / thread barriers) and measure baseline failure frequency across $M$ trials (e.g., fails `7/10` runs).

---

## Phase 2: Automated `git bisect` & Hypothetico-Deductive Elimination

Never edit production source files to "see if this fixes it." Narrow the search space deterministically:

1. **Worktree-Isolated `git bisect run` (When Regression Appeared Across History)**:
   - Provision a temporary detached Git worktree outside the repo (`OUT_DIR="$HOME/private/tmp/$(basename "$(git rev-parse --show-toplevel 2>/dev/null || pwd)")"` → `git worktree add --detach "${OUT_DIR}/bisect-tree" HEAD`) so the user's active working tree is never disturbed.
   - Author an ephemeral bisect probe script (`${OUT_DIR}/bisect-probe.sh`) strictly enforcing `git-bisect` POSIX exit codes ([`FORENSICS-PROTOCOL.md`](FORENSICS-PROTOCOL.md)):
     - Exit **`0`** when the reproduction passes (**good** commit).
     - Exit **`1`** when the target regression reproduces (**bad** commit).
     - Exit **`125`** when the commit fails to compile, install, or boot for unrelated reasons (**skip** untestable commit).
     - **Clamp exit codes `< 128`** (codes `128..255` immediately abort `git bisect run`!).
   - Run `git bisect start <BAD_REF> <GOOD_REF> && git bisect run "${OUT_DIR}/bisect-probe.sh"` inside `${OUT_DIR}/bisect-tree` ($O(\log_2 N)$ steps: `1,024` commits isolated in `10` probes!), record the exact first-bad commit SHA + diff, then clean up cleanly via `git -C "${OUT_DIR}/bisect-tree" bisect reset && git worktree remove --force "${OUT_DIR}/bisect-tree" && rm -f "${OUT_DIR}/bisect-probe.sh"`.
2. **Hypothetico-Deductive Elimination Ledger (When Non-Regression or Config/State Fault)**:
   - List top `2–4` falsifiable hypotheses (`H1..Hk`). For each, state *"If `Hi` is true, observing `X` must show `Y`"* and run a read-only diagnostic check to mark `FALSIFIED` or `CONFIRMED`—retaining every falsified hypothesis in the ledger so dead ends are never repeated.

---

## Phase 3: Backward Infection-Chain Trace (Refuse Symptom Band-Aids)

Once the offending commit or state transition is isolated, trace Andreas Zeller's **4-Stage Infection Chain** backward:
- **Failure** (*observable crash or wrong output*) $\leftarrow$ **Propagation** (*corrupted value passed across callers*) $\leftarrow$ **Infection** (*first moment internal invariant violated*) $\leftarrow$ **Defect** (*root architectural or logic flaw*).
- **Anti-Band-Aid Rule**: Never slap a defensive `if (!obj) return null` guard at the downstream **Failure** site if `obj` became `null` due to an unvalidated **Pillar 3 Gateway** payload or non-transactional **Pillar 2 Repository** partial write upstream! Fix the **Defect** where the invariant first broke.

---

## Phase 4: Root-Seam Cure, Statistical Anti-Flake Gate & Clean Teardown

1. **Commit-Ready Regression Anchor (`RED` → `GREEN`)**:
   - Codify the minimal reproduction from Phase 1 into the repository's permanent test suite; confirm it fails (`RED`), apply the surgical root-seam fix, and verify it turns `GREEN`.
2. **Statistical Cure Proof for Intermittent / Race Bugs**:
   - If the pre-fix defect failed intermittently (e.g., `p = 30%` per trial), passing `1` test run proves nothing ($70\%$ false-cure probability!). Execute enough repeated trials ($e.g., 20\times$ consecutive passes: $(0.7)^{20} < 0.0008$, $>99.9\%$ confidence) plus full repository regression tests (`100% GREEN`).
3. **Zero Forensic Debris**:
   - Verify all temporary bisect worktrees, probe scripts, and diagnostic `console.log`/`print` statements are `100%` removed (`git status --porcelain` shows only the clean root fix and permanent regression test).

---

## Phase 5: Blameless Forensic Report & Dashboard (`root-rot-dashboard.html`)

Set `PROJECT_NAME` (`basename "$(git rev-parse --show-toplevel 2>/dev/null || pwd)"`) and `OUT_DIR="$HOME/private/tmp/${PROJECT_NAME}"`.

Compile `${OUT_DIR}/root-rot-dashboard.html` following [`../../skills/greenfield-architecture/DASHBOARD-STYLE.md`](../../skills/greenfield-architecture/DASHBOARD-STYLE.md):
1. **Forensic Resolution Scorecard**: Root commit / trigger identified, hypotheses falsified vs. confirmed, infection-chain depth, repeat-run cure confidence (`100%` across $N$ runs), and permanent regression test path.
2. **Infection-Chain & Bisect Timeline Diagram (`<pre class="mermaid">`)**: Visual flowchart tracing `Origin Defect` → `First State Infection` → `Cross-Seam Propagation` → `Observed Symptom` alongside the severed seam fix.
3. **Hypothesis Elimination Table**: Every tested hypothesis, diagnostic probe run, and empirical proof of falsification/confirmation.
4. **Blameless 5-Whys & Systemic Guardrail Card**: Plain-English explanation of *What broke*, *Why existing tests missed it*, and *How the new deep-seam invariant prevents the entire bug class*.

```bash
open "${OUT_DIR}/root-rot-dashboard.html" 2>/dev/null || xdg-open "${OUT_DIR}/root-rot-dashboard.html" 2>/dev/null || true
```
