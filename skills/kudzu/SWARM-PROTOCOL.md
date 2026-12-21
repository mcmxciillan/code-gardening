# Kudzu Swarm Architecture, Runner Contracts & Dashboard Specification

Authoritative disclosed reference for [`SKILL.md`](SKILL.md). Combines empirical multi-agent swarm engineering (hierarchical planner-runner separation, MAST failure prevention, Tier-0 contract freezes, disjoint path leases, and serial worktree integration) with the **8 Pillars** ([`../greenfield-architecture/PILLARS.md`](../greenfield-architecture/PILLARS.md)) and plain-English HTML dashboard standards ([`../greenfield-architecture/DASHBOARD-STYLE.md`](../greenfield-architecture/DASHBOARD-STYLE.md)).

---

## 1. The 6 Laws of High-Yield Swarm Engineering

### Law 1: Hierarchical Planner -> Bounded Runners -> Deterministic Integrator
Peer-to-peer flat swarms stall on lock contention and shy away from systemic seams. Maintain strict role separation:
- **Lead Orchestrator (Architect & Integrator)**: Freezes shared Tier-0 contracts, computes disjoint file leases, dispatches parallel waves, commits/merges verified deltas, stitches top-level barrels/routers, and compiles `kudzu-dashboard.html`.
- **Terrain Scouts (`research`)**: Perform read-only discovery in parallel so raw codebase exploration never bloats the Orchestrator's context window.
- **Swarm Runners (`self` or `research`)**: Execute exactly one bounded primary task inside an exclusive scope with zero lateral cross-talk during a wave (preventing context drift and error amplification).
- **Zero-Trust Integration Verifier (`research` or `self`)**: Audits cross-runner seam wiring from a fresh context window (**Context Wall Isolation**).

### Law 2: Aggressive 5-Axis Task Fission (Eliminate False Edges)
Maximize concurrency ($W$) by fracturing work across five orthogonal axes whenever tasks do not consume each other's runtime outputs:

| Fission Axis | When to Split Into Parallel Runners | Example Fan-Out |
| :--- | :--- | :--- |
| **1. Domain Subsystem** | Goal spans multiple business domains or packages | `auth`, `billing`, `notifications`, `audit`, `reporting` -> **5 parallel runners** |
| **2. Post-Contract 5-Tier Layer** | Shared types/interfaces are frozen in Tier 0 first | `Domain Repository` $\parallel$ `Vendor Gateway + Fake` $\parallel$ `Policy Guard` $\parallel$ `Headless State Hook` $\parallel$ `Presentational View` -> **5 parallel runners** |
| **3. Atomic File / Endpoint / Module Shard** | Homogeneous migration, refactor, pruning, or test blitz across $N$ items | 14 API routes or 12 untested modules -> **14 or 12 parallel runners** (1–2 tightly coupled files per runner) |
| **4. Verification & Edge-Case Matrix** | Implementation seams have stable signatures | Unit/Invariant Runner $\parallel$ Security/Auth Boundary Runner $\parallel$ Docs/Glossary Runner |
| **5. Research & Hypothesis Vectors (Non-Code)** | Multi-angle investigation, audit, benchmark, or synthesis | Architecture, Security, Performance, Cost, Competitors, Counter-Evidence -> **6–15+ parallel runners** |

- **Anti-Inflation Guardrail**: Every spawned agent must produce a concrete, verifiable deliverable delta. Merge two candidate tasks into one runner only when they mutate the exact same lines of a single file or share an irreducible sequential data dependency.

### Law 3: Tier-0 Contract Freeze Defeats Amdahl's Law
Sequential `Backend -> Frontend -> Tests` pipelines waste 66% of swarm concurrency. Whenever parallel layers share data shapes or interfaces, spend 1 fast Orchestrator step on `${SWARM_BRANCH}` defining and committing shared types/interfaces (`src/domains/<name>/types.ts`, OpenAPI/Zod schemas, or exported function signatures) **before** Wave 1 launches—unlocking simultaneous execution across all consuming layers.

### Law 4: Strict Isolation — Disjoint Path Leases vs. Git Worktrees
Choose the lightest isolation mechanism that guarantees zero write or runtime collisions:

1. **Disjoint Path Leases (Default — Fastest, Zero Setup Overhead)**:
   - Use whenever every runner in Wave $K$ writes to non-overlapping file paths (`OwnedPaths(i) ∩ OwnedPaths(j) = ∅`) and tests run cleanly against shared dependencies without locking exclusive ports or SQLite files.
   - Reserve shared hub files (`package.json`, root `index.ts` barrels, global router/app shell) for Tier 0 or Phase 4 Canopy Stitch.
2. **Git Worktree Isolation (When Runners Need Independent Filesystems, Builds, DBs, or Ports)**:
   - Register `.kudzu/` in the repository exclude file (`git rev-parse --git-path info/exclude` works inside both primary repos and linked worktrees, keeping `.gitignore` and `git status` 100% clean while staying inside workspace sandbox boundaries):
     ```bash
     EXCLUDE_PATH="$(git rev-parse --git-path info/exclude)"
     grep -qxF '.kudzu/' "${EXCLUDE_PATH}" 2>/dev/null || echo '.kudzu/' >> "${EXCLUDE_PATH}"
     mkdir -p .kudzu/worktrees
     git worktree add ".kudzu/worktrees/runner-01" -b "kudzu/runner-01" "${SWARM_BRANCH}"
     ```
   - **Environment Parity**: Copy untracked `.env*` files if needed and symlink or install dependencies (`ln -s "$(pwd)/node_modules" ".kudzu/worktrees/runner-01/node_modules"` when read-only dependencies are unchanged) plus assign unique port/DB offsets using base-10 arithmetic (`PORT=$((3100 + 10#${ID}))`, avoiding Bash octal errors on `08`/`09`).
   - **Serial Rebase Integration**: At the Wave Barrier, rebase *inside* each passing runner worktree first (`git -C ".kudzu/worktrees/runner-01" rebase "${SWARM_BRANCH}"`), then merge onto `${SWARM_BRANCH}` (`git checkout "${SWARM_BRANCH}" && git merge --no-ff "kudzu/runner-01"`), verify checks after each merge, and clean up (`git worktree remove --force ".kudzu/worktrees/runner-01" && git branch -D "kudzu/runner-01"`).

### Law 5: Per-Runner Atomic Attribution
Every code runner's delta is committed with `[kudzu:runner-<ID>]` on `${SWARM_BRANCH}`. This gives deterministic per-agent `Before` vs. `After` diffs (`git show <RUNNER_SHA>`) for `kudzu-dashboard.html` and allows instant surgical rollback (`git revert <RUNNER_SHA>`) if an individual runner introduces a regression.

### Law 6: Canopy Stitch & Zero-Trust Verification
Isolated runners frequently pass local unit tests while leaving top-level entrypoints unwired ("the Orphaned Seam Trap"). Always execute Phase 4 **Canopy Stitch** to wire shared barrels/routes and run the full repository test, typecheck, and build anchors alongside a fresh-context **Zero-Trust Integration Verifier**.

---

## 2. Subagent Prompt Contracts

### A. Terrain Scout Contract (`Wave 0` — `TypeName: "research"`)
```text
You are Terrain Scout <AGENT_ID> (<ROLE_TITLE>) in a /kudzu swarm.

ASSIGNED SLICE: <Directories, subsystems, manifests, or research scope>
GOAL CONTEXT: <Overall user goal>

SCOUT MANDATE (READ-ONLY):
1. Map all relevant files, existing 5-Tier seams (Adapters, Guards, Repositories, Gateways, State Models), public barrels, and shared types in your slice.
2. Identify natural parallel split boundaries (independent files, endpoints, modules, or sub-questions) and any shared hub files that could cause write collisions.
3. Record exact test, typecheck, lint, and build commands if inspecting manifests.

RETURN PAYLOAD:
- Primary Task Taken: <1 plain-English sentence>
- Before State: <What was unknown/unmapped in this slice before scouting>
- After State: <Concise structured inventory of files, public seams, split candidates, and shared hub files>
```

### B. Code Runner Contract (`Wave 1..M` — `TypeName: "self"`)
```text
You are Swarm Runner <AGENT_ID> (<ROLE_TITLE>) executing in Wave <WAVE_NUM> of a /kudzu swarm on branch <SWARM_BRANCH>.

PRIMARY TASK: <1–2 sentence self-contained objective>
ACCEPTANCE CRITERIA:
- <AC-1: Checkable Given / When / Then behavior>
- <AC-2: Edge case, error handling, or invariant requirement>

EXCLUSIVE WRITE LEASE (OWNED PATHS):
- <path/to/owned-file-or-dir-1>
- <path/to/owned-file-or-dir-2>
READ-ONLY SHARED CONTRACTS: <Tier-0 types, public barrels, GLOSSARY.md if present>
WORKING DIRECTORY: <Repository root, or .kudzu/worktrees/runner-ID if worktree-isolated>

EXECUTION MANDATE:
1. CAPTURE BEFORE STATE: Inspect your Owned Paths before editing and note exact prior behavior, structure, and line count (or confirm net-new file creation).
2. ARCHITECTURAL & CONCISENESS LAWS:
   - Honor `~/.gemini/config/skills/greenfield-architecture/PILLARS.md` (or `skills/greenfield-architecture/PILLARS.md`): keep delivery adapters <30 lines, enforce declarative Pillar 4 guards, encapsulate invariants/transactions in Pillar 2 repositories, isolate external calls in Pillar 3 gateways with test fakes, and keep complex UI state in Pillar 5 headless models.
   - If `GLOSSARY.md` exists, use its canonical domain and seam names.
   - Write flat, idiomatic `/bonsai` expressions (`12 -> 3 lines`: early-return guards, lookup maps, native runtime primitives, zero heavy dependencies).
3. STRICT BOUNDARY DISCIPLINE:
   - Create or modify ONLY files inside your `EXCLUSIVE WRITE LEASE`.
   - Keep git branch state untouched (never run `git checkout`, `git switch`, or `git reset`; if running inside an assigned `.kudzu/worktrees/runner-ID` worktree, commit your verified changes to your worktree branch before finishing; if running in shared Path-Lease mode, leave your clean verified edits in your leased files for the Orchestrator's wave barrier commit).
   - If a shared hub file outside your lease needs a 1-line export or route registration, report the exact export/registration snippet under `Canopy Stitch Needs` rather than editing outside your lease.
4. VERIFY GREEN: Write or update deterministic tests covering your acceptance criteria and run `<TARGETED_TEST_AND_TYPECHECK_CMD>` until 100% GREEN.

RETURN PAYLOAD (REQUIRED FOR KUDZU DASHBOARD):
- Agent ID & Role: `<AGENT_ID> — <ROLE_TITLE>`
- Primary Task: <1–2 plain-English sentences without academic jargon>
- Owned Files Changed: <List of created/modified/deleted files>
- Before State:
  - Plain-English Summary: <What existed or was broken/missing before your change>
  - Concrete Baseline Excerpt: <Key 4–12 line code/signature snapshot or "Net-new capability (0 prior files)">
- After State:
  - Plain-English Summary & Why It Helps: <What exists now + 2–3 short value bullets>
  - Concrete Post-Change Excerpt: <Key 4–12 line public interface / implementation / test anchor snapshot>
  - Structural Mermaid Snippet (Optional, if seam changed): `Before -> After` flow nodes
- Verification Proof: <Exact command run and pass summary>
- Canopy Stitch Needs: <"None" or exact barrel/router line for Phase 4>
```

### C. Non-Code / Research & Synthesis Runner Contract (`TypeName: "research"` or `"self"`)
```text
You are Swarm Runner <AGENT_ID> (<ROLE_TITLE>) executing in Wave <WAVE_NUM> of a /kudzu swarm.

PRIMARY TASK: <Specific research vector, audit angle, hypothesis test, or document section>
ASSIGNED SCOPE & DELIVERABLE: <Exact questions to answer, sources/files to analyze, or artifact path to write>

EXECUTION MANDATE:
1. Investigate your assigned vector exhaustively using primary sources, repository evidence, or deterministic checks.
2. Separate verified facts (with exact file:line or URL citations) from open risks or counter-evidence.
3. Produce a structured, high-signal deliverable with zero filler.

RETURN PAYLOAD (REQUIRED FOR KUDZU DASHBOARD):
- Agent ID & Role: `<AGENT_ID> — <ROLE_TITLE>`
- Primary Task: <1–2 plain-English sentences>
- Deliverable / Scope: <Artifact section, cited sources, or audited subsystem>
- Before State: <Initial gap, unverified assumption, or raw unstructured state>
- After State: <Verified findings, concrete metrics/decisions unlocked, and key citations>
- Verification Proof: <Cross-checks, primary citations, or deterministic validation performed>
```

### D. Zero-Trust Integration Verifier Contract (`Phase 4` — Fresh Context)
```text
You are the independent Zero-Trust Integration Verifier for a /kudzu swarm on branch <SWARM_BRANCH> (baseline commit: <BASELINE_SHA>).

YOUR MANDATE:
Actively attempt to DISPROVE that the parallel runners' changes integrate cleanly and satisfy the goal and the 8 Pillars (`PILLARS.md`).
1. Run `git diff <BASELINE_SHA>...HEAD --stat` and inspect cross-runner boundaries: verify every newly created module, gateway, guard, hook, or view is wired into its real callers/barrels (0 orphaned seams, 0 stubbed TODOs, 0 duplicate helpers).
2. Audit modified files against the 8 Pillars (adapters <30 lines, zero raw storage/SDK leaks in routes/views, declarative guards, canonical `GLOSSARY.md` terms when present).
3. Run the full test, typecheck, and build commands and confirm `git status --porcelain` is empty.

RETURN PAYLOAD:
- Verdict: `APPROVED` | `GAPS_FOUND`
- Before State: <Pre-verification candidate state across N runner commits>
- After State: <Verified end-to-end integration status + exact test/build proof, or list of `[BLOCKER]` gaps with file:line fixes>
```

---

## 3. `kudzu-dashboard.html` Specification (Per-Agent Before & After Ledger)

Build `${OUT_DIR}/kudzu-dashboard.html` on top of [`../greenfield-architecture/DASHBOARD-STYLE.md`](../greenfield-architecture/DASHBOARD-STYLE.md) (plain English, zero academic jargon, Tailwind CSS CDN + Mermaid v11 ESM, opens directly via `open "${OUT_DIR}/kudzu-dashboard.html"`).

### Required Sections & Visual Structure

1. **Top Hero & Git Isolation Proof Banner**:
   - **Title & Plain-English Goal Outcome**: What the swarm accomplished in 1–2 clear sentences.
   - **Git Isolation Strip** *(Code Mode)*:
     - `Source Branch`: `<BASE_BRANCH>` (Pre-swarm state safely committed at `<SHORT_BASELINE_SHA>`)
     - `Isolated Swarm Branch`: `<SWARM_BRANCH>` (`HEAD` at `<SHORT_FINAL_SHA>`)
     - `Total Diff`: `<F> files changed (+<INS> / -<DEL>)` · `Verification: 100% GREEN`
   - **4 Swarm KPI Cards**:
     1. **Total Swarm Agents**: `<N>` *(Scouts + Runners + Verifier)*
     2. **Parallel Waves & Peak Width**: `<M> Waves · Up to <W> Concurrent Agents`
     3. **Deliverables Completed**: `<N>/<N> Tasks Verified`
     4. **Quality & Anchor Gate**: `100% Passing Tests & Typecheck` (or `100% Citations Verified` for non-code)

2. **Swarm Fission & Wave Topology Diagram (`<pre class="mermaid">`)**:
   - Visual `flowchart LR` or `flowchart TD` showing `Pre-Swarm Snapshot (<BASE_BRANCH>)` $\rightarrow$ `Branch <SWARM_BRANCH>` $\rightarrow$ `Wave 0 Scouts` $\rightarrow$ `Tier-0 Contract Freeze` $\rightarrow$ `Parallel Wave 1..M Runners` $\rightarrow$ `Canopy Stitch & Zero-Trust Verifier` (quote all labels containing parentheses, slashes, or `<`/`>`).

3. **Interactive Agent Roster & Wave Filter Bar**:
   - Lightweight filter buttons (`All (<N>)`, `Wave 0: Scouts`, `Wave 1`, `Wave 2`, ..., `Verification`) toggling `[data-wave]` cards via ~10 lines of inline vanilla JS.
   - Compact **Agent Task Matrix Table** listing every agent (`#agent-01` .. `#agent-N`):
     `Agent ID & Role` | `Wave` | `Primary Task (Plain English)` | `Scope / Commit` | `Before → After Headline` | `Status`

4. **Per-Agent `Before State` vs. `After State` Delta Cards (`100%` of Swarm Agents)**:
   Render one dedicated card (`id="agent-01"`, `data-wave="wave-1"`) for **every agent in the swarm** using this exact visual anatomy:

```html
<article id="agent-01" data-wave="wave-1" class="bg-white rounded-2xl shadow-sm border border-slate-200 overflow-hidden">
  <!-- Agent Header & Primary Task -->
  <div class="px-6 py-4 bg-slate-900 text-white flex flex-wrap items-center justify-between gap-3">
    <div class="flex items-center gap-3">
      <span class="px-2.5 py-1 rounded-md bg-emerald-500/20 text-emerald-300 font-mono text-xs font-bold">AGENT 01 · RUNNER</span>
      <h3 class="text-lg font-semibold">[Role Title, e.g., Stripe Webhook Gateway Runner]</h3>
    </div>
    <div class="flex items-center gap-2 text-xs">
      <span class="px-2.5 py-1 rounded-full bg-indigo-500/30 text-indigo-200">Wave 1 (Parallel)</span>
      <span class="px-2.5 py-1 rounded-full bg-slate-800 font-mono text-slate-300">commit a1b2c3d · +84 / -12</span>
      <span class="px-2.5 py-1 rounded-full bg-emerald-500 text-slate-950 font-bold">VERIFIED GREEN</span>
    </div>
  </div>

  <div class="p-6 space-y-5">
    <!-- Primary Task & Owned Files -->
    <div class="flex flex-wrap items-start justify-between gap-4 border-b border-slate-100 pb-4">
      <div>
        <div class="text-xs font-bold uppercase tracking-wider text-slate-400">Primary Task</div>
        <p class="text-base font-medium text-slate-900 mt-1">[Plain-English description of the exact task this agent took on.]</p>
      </div>
      <div class="text-xs font-mono bg-slate-100 text-slate-700 px-3 py-2 rounded-lg">
        src/gateways/stripe/webhook-gateway.ts<br/>
        src/gateways/stripe/webhook-gateway.test.ts
      </div>
    </div>

    <!-- 2-Column Side-by-Side BEFORE vs AFTER State -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <!-- BEFORE STATE -->
      <div class="rounded-xl border border-rose-200 bg-rose-50/50 p-4 space-y-3">
        <div class="flex items-center justify-between">
          <span class="text-xs font-bold uppercase tracking-wider text-rose-800">Before State (Pre-Swarm Baseline)</span>
          <span class="text-xs font-mono text-rose-700">[Baseline SHA or Prior Metric]</span>
        </div>
        <p class="text-sm text-slate-800">[Plain-English explanation of what existed, was missing, or hurt before this specific agent's change.]</p>
        <pre class="text-xs bg-white border border-rose-100 rounded-lg p-3 overflow-x-auto font-mono text-slate-700">[Real baseline code/state excerpt from BASELINE_SHA, or "Net-new module — did not exist prior to swarm run"]</pre>
      </div>

      <!-- AFTER STATE -->
      <div class="rounded-xl border border-emerald-200 bg-emerald-50/50 p-4 space-y-3">
        <div class="flex items-center justify-between">
          <span class="text-xs font-bold uppercase tracking-wider text-emerald-800">After State (On &lt;branch&gt;-swarm)</span>
          <span class="text-xs font-mono text-emerald-700">[Runner Commit SHA / Verified Output]</span>
        </div>
        <p class="text-sm text-slate-800">[Plain-English explanation of the completed change and how it works now.]</p>
        <ul class="text-xs text-emerald-950 list-disc list-inside space-y-1 font-medium">
          <li>[Short plain-English benefit 1]</li>
          <li>[Short plain-English benefit 2]</li>
        </ul>
        <pre class="text-xs bg-white border border-emerald-100 rounded-lg p-3 overflow-x-auto font-mono text-slate-800">[Real post-change signature/code/artifact excerpt]</pre>
      </div>
    </div>

    <!-- Optional Structural Before/After Mermaid Diagram + Verification Proof Footer -->
    <div class="pt-2 border-t border-slate-100 flex flex-wrap items-center justify-between gap-2 text-xs text-slate-600">
      <span><strong>Verification Proof:</strong> <code class="bg-slate-100 px-1.5 py-0.5 rounded">[e.g., pnpm test webhook-gateway.test.ts — 9/9 passed]</code></span>
      <a href="#top" class="text-indigo-600 hover:underline">↑ Back to Agent Roster</a>
    </div>
  </div>
</article>
```

### Dashboard Ground-Truth Guardrails
1. **100% Agent Coverage**: Every scout, parallel runner, and verifier spawned during `/kudzu` must appear in both the Agent Roster Table and its own Before/After Delta Card (`0` omitted agents).
2. **Real Baseline Excerpts**: Escape `<`, `>`, and `&` inside `<pre>` code blocks (`&lt;`, `&gt;`, `&amp;`) and quote all Mermaid node labels containing special characters so every diagram and diff snippet renders cleanly on first open.
