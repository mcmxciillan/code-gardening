#!/usr/bin/env python3
"""Unit, concurrency, and repository-integrity test suite for swarm_db.py."""

from __future__ import annotations

from contextlib import redirect_stderr, redirect_stdout
import io
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import tempfile
import unittest

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
import swarm_db  # noqa: E402


def invoke_inproc(*argv: str, stdin_text: str = "") -> tuple[int, str, str]:
    old_argv, old_stdin = sys.argv, sys.stdin
    out_buf, err_buf = io.StringIO(), io.StringIO()
    sys.argv = ["swarm_db.py", *argv]
    sys.stdin = io.StringIO(stdin_text)
    code = 0
    try:
        with redirect_stdout(out_buf), redirect_stderr(err_buf):
            swarm_db.main()
    except SystemExit as exc:
        if isinstance(exc.code, int):
            code = exc.code
        elif exc.code:
            code = 1
            err_buf.write(f"{exc.code}\n")
    finally:
        sys.argv, sys.stdin = old_argv, old_stdin
    return code, out_buf.getvalue(), err_buf.getvalue()


class SwarmDbTestSuite(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.repo = self.root / "sample-repo"
        self.repo.mkdir()
        subprocess.run(["git", "-C", str(self.repo), "init", "-b", "main"], check=True, capture_output=True)
        subprocess.run(["git", "-C", str(self.repo), "config", "user.email", "bot@example.com"], check=True)
        subprocess.run(["git", "-C", str(self.repo), "config", "user.name", "Swarm Bot"], check=True)
        (self.repo / "index.ts").write_text("export const version = 1;\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(self.repo), "add", "-A"], check=True)
        subprocess.run(["git", "-C", str(self.repo), "commit", "-m", "chore: initial"], check=True, capture_output=True)
        self.baseline_sha = (
            subprocess.run(["git", "-C", str(self.repo), "rev-parse", "HEAD"], check=True, capture_output=True, text=True)
            .stdout.strip()
        )
        subprocess.run(["git", "-C", str(self.repo), "checkout", "-b", "main-swarm"], check=True, capture_output=True)
        self.db = self.repo / ".kudzu" / "swarm.db"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def init_default_db(self) -> None:
        code, out, err = invoke_inproc(
            "init",
            "--db", str(self.db),
            "--reset",
            "--exclude-git",
            "--mode", "code",
            "--project", "sample-repo",
            "--goal", "Refactor <Billing> & 'Notifications' in parallel",
            "--base-branch", "main",
            "--swarm-branch", "main-swarm",
            "--baseline-sha", self.baseline_sha,
            "--test-cmd", "npm test",
        )
        self.assertEqual(code, 0, err)
        self.assertIn("INITIALIZED", out)

    def test_missing_db_rejected_before_init(self) -> None:
        code, _, err = invoke_inproc("status", "--db", str(self.db))
        self.assertNotEqual(code, 0)
        self.assertIn("not found", err)

    def test_git_info_exclude_keeps_working_tree_clean(self) -> None:
        self.init_default_db()
        status = subprocess.run(
            ["git", "-C", str(self.repo), "status", "--porcelain"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout
        self.assertEqual(status, "")
        conn = sqlite3.connect(str(self.db))
        mode = conn.execute("PRAGMA journal_mode;").fetchone()[0]
        conn.close()
        self.assertEqual(mode.lower(), "wal")

    def test_disjoint_lease_collision_guard_and_worktree_override(self) -> None:
        self.init_default_db()
        code, _, err = invoke_inproc(
            "assign", "--db", str(self.db),
            "--agent", "runner-01", "--role", "Billing Repo", "--wave", "1",
            "--scope", "billing", "--task", "Build repo", "--paths", "src/domains/billing",
        )
        self.assertEqual(code, 0, err)

        # Nested child path in same wave MUST fail
        code_nested, _, err_nested = invoke_inproc(
            "assign", "--db", str(self.db),
            "--agent", "runner-02", "--role", "Invoice Helper", "--wave", "1",
            "--scope", "billing", "--task", "Edit nested file", "--paths", "src/domains/billing/invoice.ts",
        )
        self.assertNotEqual(code_nested, 0)
        self.assertIn("disjoint-lease collision", err_nested)

        # Exact same path in Wave 2 (sequential wave) MUST succeed
        code_w2, _, err_w2 = invoke_inproc(
            "assign", "--db", str(self.db),
            "--agent", "runner-03", "--role", "Wave 2 Polish", "--wave", "2",
            "--scope", "billing", "--task", "Follow-up polish", "--paths", "src/domains/billing/invoice.ts",
        )
        self.assertEqual(code_w2, 0, err_w2)

        # Worktree-isolated runner in Wave 1 MUST succeed even with overlapping path
        code_wt, _, err_wt = invoke_inproc(
            "assign", "--db", str(self.db),
            "--agent", "runner-04", "--role", "Worktree Runner", "--wave", "1",
            "--scope", "billing", "--task", "Isolated worktree build",
            "--paths", "src/domains/billing/invoice.ts",
            "--worktree", ".kudzu/worktrees/runner-04",
        )
        self.assertEqual(code_wt, 0, err_wt)

        # Duplicate worktree_path in same wave MUST fail
        code_dup_wt, _, err_dup_wt = invoke_inproc(
            "assign", "--db", str(self.db),
            "--agent", "runner-05", "--role", "Duplicate Worktree Runner", "--wave", "1",
            "--scope", "billing", "--task", "Collide on worktree dir",
            "--paths", "src/other.ts",
            "--worktree", "./.kudzu/worktrees/runner-04/",
        )
        self.assertNotEqual(code_dup_wt, 0)
        self.assertIn("worktree collision", err_dup_wt)

    def test_dotfiles_parent_traversal_root_lease_and_bracket_paths(self) -> None:
        self.init_default_db()
        # Dotfiles and Next.js [param] bracket paths preserve exact characters without JSONDecodeError
        code_dot, _, err_dot = invoke_inproc(
            "assign", "--db", str(self.db),
            "--agent", "runner-01", "--role", "CI & Route Runner", "--wave", "1",
            "--scope", "infra", "--task", "Update CI and dynamic route",
            "--paths", "./.github/workflows/ci.yml, .gitignore, app/[locale]/billing/page.tsx",
        )
        self.assertEqual(code_dot, 0, err_dot)
        conn = sqlite3.connect(str(self.db))
        stored_paths = json.loads(conn.execute("SELECT owned_paths FROM assign WHERE agent_id = 'runner-01'").fetchone()[0])
        conn.close()
        self.assertEqual(stored_paths, [".github/workflows/ci.yml", ".gitignore", "app/[locale]/billing/page.tsx"])

        # Parent '..' traversal resolving to an already leased path MUST collide
        code_trav, _, err_trav = invoke_inproc(
            "assign", "--db", str(self.db),
            "--agent", "runner-02", "--role", "Traversal Colliding Runner", "--wave", "1",
            "--scope", "infra", "--task", "Sneaky parent traversal",
            "--paths", "app/settings/../[locale]/billing/page.tsx",
        )
        self.assertNotEqual(code_trav, 0)
        self.assertIn("disjoint-lease collision", err_trav)

        # Repo-root '.' lease in Wave 1 MUST collide with any existing Wave 1 file lease
        code_root, _, err_root = invoke_inproc(
            "assign", "--db", str(self.db),
            "--agent", "runner-03", "--role", "Root Lease Runner", "--wave", "1",
            "--scope", "infra", "--task", "Claim entire repo root",
            "--paths", ".",
        )
        self.assertNotEqual(code_root, 0)
        self.assertIn("disjoint-lease collision", err_root)

        # Path escaping repository root ('../outside.ts') MUST fail closed
        code_esc, _, err_esc = invoke_inproc(
            "assign", "--db", str(self.db),
            "--agent", "runner-04", "--role", "Escaping Runner", "--wave", "1",
            "--scope", "infra", "--task", "Escape repo root",
            "--paths", "../outside.ts",
        )
        self.assertNotEqual(code_esc, 0)
        self.assertIn("escapes repository root", err_esc)

        # Bracket-prefixed non-JSON --why bullets parse cleanly without JSONDecodeError
        self.assertEqual(
            swarm_db.parse_list_field("[Fast] Cuts latency, [Safe] Atomic tx"),
            ["[Fast] Cuts latency", "[Safe] Atomic tx"],
        )

    def test_gaps_found_verdict_renders_attention_kpi_and_rose_badge(self) -> None:
        self.init_default_db()
        batch = [
            {"agent_id": "runner-01", "role": "Runner", "kind": "runner", "wave": 1, "scope": "billing", "primary_task": "Build module", "owned_paths": ["src/a.ts"]},
            {"agent_id": "verifier-01", "role": "Verifier", "kind": "verifier", "wave": 99, "scope": "global", "primary_task": "Audit seams"},
        ]
        invoke_inproc("assign", "--db", str(self.db), "--batch-stdin", stdin_text=json.dumps(batch))
        invoke_inproc(
            "land", "--db", str(self.db), "--json", "-",
            stdin_text=json.dumps([
                {
                    "agent_id": "runner-01",
                    "before_summary": "Prior state",
                    "after_summary": "New module",
                    "verification_proof": "unit tests green",
                    "verdict": "VERIFIED GREEN",
                },
                {
                    "agent_id": "verifier-01",
                    "before_summary": "Candidate branch",
                    "after_summary": "Orphaned barrel export detected",
                    "verification_proof": "missing export in index.ts",
                    "verdict": "GAPS_FOUND",
                },
            ]),
        )
        out_html = self.root / "gaps-dashboard.html"
        code_dash, _, err_dash = invoke_inproc("render-dashboard", "--db", str(self.db), "--out", str(out_html))
        self.assertEqual(code_dash, 0, err_dash)
        rendered = out_html.read_text(encoding="utf-8")
        self.assertNotIn("100% GREEN", rendered)
        self.assertIn("GAPS / ATTENTION", rendered)
        self.assertIn("1/2 Verified", rendered)
        self.assertIn("bg-rose-500 text-white\">GAPS_FOUND</span>", rendered)

    def test_scoped_notes_context_isolation_and_truncation(self) -> None:
        self.init_default_db()
        invoke_inproc(
            "announce", "--db", str(self.db), "--key", "tier0_contracts", "--stdin",
            stdin_text="export interface Money { cents: number }",
        )
        invoke_inproc(
            "assign", "--db", str(self.db),
            "--agent", "runner-01", "--role", "Billing Runner", "--wave", "1",
            "--scope", "billing", "--task", "Implement billing", "--paths", "src/billing.ts",
        )
        invoke_inproc("note", "--db", str(self.db), "--agent", "scout-01", "--scope", "global", "--kind", "contract", "--body", "All timestamps UTC")
        invoke_inproc("note", "--db", str(self.db), "--agent", "scout-01", "--scope", "billing", "--kind", "discovery", "--body", "Stripe cents integer")
        invoke_inproc("note", "--db", str(self.db), "--agent", "scout-02", "--scope", "email", "--kind", "warning", "--body", "SES sandbox limit")
        long_note = "x" * (swarm_db.MAX_NOTE_CHARS + 200)
        invoke_inproc("note", "--db", str(self.db), "--agent", "scout-01", "--scope", "billing", "--kind", "blocker", "--stdin", stdin_text=long_note)

        code, ctx, err = invoke_inproc("context", "--db", str(self.db), "--agent", "runner-01")
        self.assertEqual(code, 0, err)
        self.assertIn("export interface Money", ctx)
        self.assertIn("All timestamps UTC", ctx)
        self.assertIn("Stripe cents integer", ctx)
        self.assertNotIn("SES sandbox limit", ctx)
        self.assertIn("...", ctx)

        # Empty note body rejected
        bad_code, _, bad_err = invoke_inproc("note", "--db", str(self.db), "--agent", "scout-01", "--body", "   ")
        self.assertNotEqual(bad_code, 0)
        self.assertIn("cannot be empty", bad_err)

    def test_subtask_lifecycle_and_invalid_id_rejection(self) -> None:
        self.init_default_db()
        invoke_inproc(
            "subtask-add", "--db", str(self.db), "--agent", "runner-01",
            "--kind", "canopy_stitch", "--target", "./src/index.ts", "--spec", "export * from './billing';",
        )
        code_claim, out_claim, _ = invoke_inproc("subtask-claim", "--db", str(self.db), "--agent", "orchestrator", "--kind", "canopy_stitch")
        self.assertEqual(code_claim, 0)
        claimed = json.loads(out_claim)
        self.assertEqual(claimed["id"], 1)
        self.assertEqual(claimed["target_path"], "src/index.ts")

        # Queue now empty -> returns {}
        _, out_empty, _ = invoke_inproc("subtask-claim", "--db", str(self.db), "--agent", "orchestrator", "--kind", "canopy_stitch")
        self.assertEqual(json.loads(out_empty), {})

        # Invalid subtask id rejected
        bad_done, _, err_done = invoke_inproc("subtask-done", "--db", str(self.db), "--id", "999")
        self.assertNotEqual(bad_done, 0)
        self.assertIn("not found", err_done)

        ok_done, _, _ = invoke_inproc("subtask-done", "--db", str(self.db), "--id", "1")
        self.assertEqual(ok_done, 0)
        _, listed, _ = invoke_inproc("subtask-list", "--db", str(self.db), "--status", "done")
        self.assertEqual(len(json.loads(listed)), 1)

    def test_coverage_guardrail_commit_linking_html_escaping_and_archive_cleanup(self) -> None:
        self.init_default_db()
        batch = [
            {"agent_id": "scout-01", "role": "Scout", "kind": "scout", "wave": 0, "scope": "global", "primary_task": "Map repo"},
            {"agent_id": "runner-01", "role": "Billing Runner", "kind": "runner", "wave": 1, "scope": "billing", "primary_task": "Update index", "owned_paths": ["index.ts"]},
            {"agent_id": "verifier-01", "role": "Verifier", "kind": "verifier", "wave": 99, "scope": "global", "primary_task": "Verify green"},
        ]
        code_b, _, err_b = invoke_inproc("assign", "--db", str(self.db), "--batch-stdin", stdin_text=json.dumps(batch))
        self.assertEqual(code_b, 0, err_b)

        # Unregistered agent land without role/wave rejected
        unreg_code, _, unreg_err = invoke_inproc(
            "land", "--db", str(self.db),
            "--agent", "ghost-99", "--before-summary", "a", "--after-summary", "b", "--proof", "c",
        )
        self.assertNotEqual(unreg_code, 0)
        self.assertIn("not registered", unreg_err)

        # Land only scout-01 via CLI flags; render-dashboard must fail 100% coverage check
        invoke_inproc(
            "land", "--db", str(self.db),
            "--agent", "scout-01", "--files", "index.ts",
            "--before-summary", "Unmapped files", "--before-excerpt", "0 seams mapped",
            "--after-summary", "Mapped entrypoint", "--why", "Fast split,Zero collisions",
            "--after-excerpt", "index.ts", "--proof", "Read-only scan complete",
        )
        out_html = self.root / "kudzu-dashboard.html"
        guard_code, _, guard_err = invoke_inproc("render-dashboard", "--db", str(self.db), "--out", str(out_html))
        self.assertNotEqual(guard_code, 0)
        self.assertIn("100% agent coverage guardrail", guard_err)

        # Land runner-01 (with XSS/HTML characters) & verifier-01 via JSON stdin, plus a canopy_stitch subtask
        invoke_inproc(
            "subtask-add", "--db", str(self.db), "--agent", "runner-01",
            "--kind", "canopy_stitch", "--target", "index.ts", "--spec", "export type Box<T> = { value: T };",
        )
        invoke_inproc(
            "land", "--db", str(self.db), "--json", "-",
            stdin_text=json.dumps([
                {
                    "agent_id": "runner-01",
                    "files_changed": ["index.ts"],
                    "before_summary": "Raw <script>alert(1)</script> & untyped value.",
                    "before_excerpt": "export const version: any = 1;",
                    "after_summary": "Typed Box<number> export with strict check.",
                    "why_it_helps": ["Eliminates any", "Preserves <30 line adapter"],
                    "after_excerpt": "export const box: Box<number> = { value: 2 };",
                    "mermaid_delta": 'flowchart LR\n  A["Before (<any>)"] --> B["After (Box<number>)"]',
                    "verification_proof": "npm test (3/3 passed)",
                },
                {
                    "agent_id": "verifier-01",
                    "before_summary": "Candidate branch main-swarm ready for audit.",
                    "before_excerpt": "1 runner commit pending audit",
                    "after_summary": "Verified 100% 8-Pillar compliance.",
                    "why_it_helps": ["Independent context wall"],
                    "after_excerpt": "0 orphaned modules",
                    "verification_proof": "npm test -> 100% GREEN",
                },
            ]),
        )

        # Commit real change and link SHA via update-commit
        (self.repo / "index.ts").write_text("export const version = 2;\nexport const ready = true;\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(self.repo), "add", "index.ts"], check=True)
        subprocess.run(["git", "-C", str(self.repo), "commit", "-m", "feat: typed box [kudzu:runner-01]"], check=True, capture_output=True)
        sha = subprocess.run(["git", "-C", str(self.repo), "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()
        code_sha, _, err_sha = invoke_inproc("update-commit", "--db", str(self.db), "--repo", str(self.repo), "--agent", "runner-01", "--sha", sha)
        self.assertEqual(code_sha, 0, err_sha)

        _, status_json, _ = invoke_inproc("status", "--db", str(self.db))
        self.assertEqual(json.loads(status_json)["unlanded_agents"], [])

        archive_db = self.root / "kudzu-swarm.db"
        code_dash, _, err_dash = invoke_inproc(
            "render-dashboard", "--db", str(self.db), "--repo", str(self.repo),
            "--out", str(out_html), "--archive-db", str(archive_db), "--cleanup",
        )
        self.assertEqual(code_dash, 0, err_dash)
        self.assertTrue(out_html.exists())
        self.assertTrue(archive_db.exists())
        self.assertFalse((self.repo / ".kudzu").exists())

        rendered = out_html.read_text(encoding="utf-8")
        self.assertNotIn("<script>alert(1)</script>", rendered)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", rendered)
        self.assertIn("Box&lt;number&gt;", rendered)
        self.assertIn("+2 / -1", rendered)
        self.assertIn("Per-Agent Before vs. After State Cards (3 Agents)", rendered)

        aconn = sqlite3.connect(str(archive_db))
        self.assertEqual(aconn.execute("PRAGMA integrity_check;").fetchone()[0], "ok")
        self.assertEqual(aconn.execute("SELECT COUNT(*) FROM landed;").fetchone()[0], 3)
        aconn.close()

    def test_multiprocess_concurrent_work_stealing_and_land_writes(self) -> None:
        self.init_default_db()
        workers = 16
        subtask_total = 10
        batch = [
            {
                "agent_id": f"runner-{i:02d}",
                "role": f"Concurrent Runner {i:02d}",
                "kind": "runner",
                "wave": 1,
                "scope": "billing",
                "primary_task": f"Shard {i:02d}",
                "owned_paths": [f"src/shard-{i:02d}.ts"],
            }
            for i in range(1, workers + 1)
        ]
        invoke_inproc("assign", "--db", str(self.db), "--batch-stdin", stdin_text=json.dumps(batch))
        for s in range(1, subtask_total + 1):
            invoke_inproc(
                "subtask-add", "--db", str(self.db), "--agent", "runner-01",
                "--kind", "followup_shard", "--target", f"src/sub-{s}.ts", "--spec", f"Subtask {s}",
            )

        worker_snippet = (
            "import json, subprocess, sys\n"
            "script, db, aid = sys.argv[1], sys.argv[2], sys.argv[3]\n"
            "c = subprocess.run([sys.executable, script, 'subtask-claim', '--db', db, '--agent', aid, '--kind', 'followup_shard'], text=True, capture_output=True, check=True)\n"
            "subprocess.run([sys.executable, script, 'note', '--db', db, '--agent', aid, '--scope', 'billing', '--kind', 'discovery', '--body', f'ok {aid}'], text=True, capture_output=True, check=True)\n"
            "payload = {'agent_id': aid, 'before_summary': 'before', 'after_summary': 'after', 'verification_proof': 'ok'}\n"
            "subprocess.run([sys.executable, script, 'land', '--db', db, '--json', '-'], input=json.dumps(payload), text=True, capture_output=True, check=True)\n"
            "print(c.stdout.strip())\n"
        )
        script_path = str(SCRIPT_DIR / "swarm_db.py")
        procs = [
            subprocess.Popen(
                [sys.executable, "-c", worker_snippet, script_path, str(self.db), f"runner-{i:02d}"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            for i in range(1, workers + 1)
        ]
        claimed_ids: list[int] = []
        for proc in procs:
            out, err = proc.communicate(timeout=30)
            self.assertEqual(proc.returncode, 0, err)
            data = json.loads(out)
            if "id" in data:
                claimed_ids.append(data["id"])

        self.assertEqual(len(claimed_ids), subtask_total)
        self.assertEqual(len(set(claimed_ids)), subtask_total)

    def test_repository_skill_frontmatter_and_markdown_links(self) -> None:
        repo_root = SCRIPT_DIR.parents[2]
        md_files = (
            list(repo_root.glob("*.md"))
            + list(repo_root.glob("docs/**/*.md"))
            + list(repo_root.glob("skills/**/*.md"))
            + list(repo_root.glob("experimental/**/*.md"))
        )
        self.assertGreaterEqual(len(md_files), 28)
        link_re = re.compile(r"\[[^\]]+\]\(([^)#]+)(?:#[^)]+)?\)")
        bash_block_re = re.compile(r"```bash\n(.*?)```", flags=re.S)

        for md in md_files:
            content = md.read_text(encoding="utf-8")
            if md.name == "SKILL.md":
                self.assertTrue(content.startswith("---\n"), f"Missing opening YAML frontmatter in {md}")
                parts = content.split("---\n", 2)
                self.assertEqual(len(parts), 3, f"Missing closing '---' YAML frontmatter delimiter in {md}")
                frontmatter = parts[1]
                name_match = re.search(r"^name:\s*(\S+)\s*$", frontmatter, flags=re.M)
                self.assertIsNotNone(name_match, f"Missing valid 'name:' field in {md}")
                self.assertEqual(name_match.group(1), md.parent.name, f"Frontmatter name mismatch in {md}")
                desc_match = re.search(r"^description:\s*(.+)$", frontmatter, flags=re.M)
                self.assertIsNotNone(desc_match, f"Missing 'description:' field in {md}")
                desc_head = desc_match.group(1).strip()
                if desc_head not in (">-", ">", "|-", "|") and not (desc_head.startswith('"') or desc_head.startswith("'")):
                    self.assertNotIn(": ", desc_head, f"Unquoted YAML 1.2 colon in single-line description of {md}")

            for bash_match in bash_block_re.finditer(content):
                snippet = re.sub(r"<[A-Za-z0-9_./*\s|-]+>", "placeholder", bash_match.group(1))
                chk = subprocess.run(["bash", "-n"], input=snippet, text=True, capture_output=True, check=False)
                self.assertEqual(chk.returncode, 0, f"Invalid bash syntax in {md}:\n{chk.stderr}\nSnippet:\n{snippet}")

            stripped = re.sub(r"```.*?```", "", content, flags=re.S)
            for inline_cmd in re.findall(r"`((?:basename|open|git|python3|npm)\s+[^`\n]+)`", stripped):
                sanitized = re.sub(r"<[A-Za-z0-9_./*\s|-]+>", "placeholder", inline_cmd)
                chk_in = subprocess.run(["bash", "-n"], input=sanitized, text=True, capture_output=True, check=False)
                self.assertEqual(chk_in.returncode, 0, f"Invalid inline bash in {md}: `{inline_cmd}` -> {chk_in.stderr}")

            for match in link_re.finditer(stripped):
                target = match.group(1).strip()
                if target.startswith(("http://", "https://", "mailto:", "<")):
                    continue
                resolved = (md.parent / target).resolve()
                self.assertTrue(resolved.exists(), f"Broken link in {md}: {target} -> {resolved}")

    def test_installer_separates_experimental_skills_unless_opted_in(self) -> None:
        repo_root = SCRIPT_DIR.parents[2]
        installer = repo_root / "install.sh"
        exp_skills = ("graft", "hedgerow", "irrigation", "soil-test", "topiary", "root-rot")
        link_re = re.compile(r"\[[^\]]+\]\(([^)#]+)(?:#[^)]+)?\)")

        chk_inst = subprocess.run(["bash", "-n", str(installer)], capture_output=True, text=True, check=False)
        self.assertEqual(chk_inst.returncode, 0, chk_inst.stderr)

        default_target = self.root / "default install" / "custom-dir"
        env_default = {**os.environ, "CODE_GARDENING_SKILLS_DIR": str(default_target)}
        res_default = subprocess.run(["bash", str(installer)], env=env_default, capture_output=True, text=True, check=False)
        self.assertEqual(res_default.returncode, 0, res_default.stderr)
        installed_default = sorted(p.name for p in default_target.iterdir() if p.is_dir())
        self.assertEqual(len(installed_default), 11)
        for exp in exp_skills:
            self.assertNotIn(exp, installed_default)

        # Test spaces in path AND non-'skills' basename + idempotent second run + post-install link validity
        optin_target = self.root / "optin install" / "custom-agent-dir"
        env_optin = {**os.environ, "CODE_GARDENING_SKILLS_DIR": str(optin_target)}
        for _ in range(2):
            res_optin = subprocess.run(
                ["bash", str(installer), "--experimental"],
                env=env_optin,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res_optin.returncode, 0, res_optin.stderr)

        installed_optin = sorted(p.name for p in optin_target.iterdir() if p.is_dir())
        self.assertEqual(len(installed_optin), 17)
        for exp in exp_skills:
            self.assertIn(exp, installed_optin)
            self.assertTrue((optin_target / exp / "SKILL.md").exists())

        for installed_md in optin_target.glob("**/*.md"):
            stripped = re.sub(r"```.*?```", "", installed_md.read_text(encoding="utf-8"), flags=re.S)
            for match in link_re.finditer(stripped):
                target = match.group(1).strip()
                if target.startswith(("http://", "https://", "mailto:", "<")):
                    continue
                resolved = (installed_md.parent / target).resolve()
                self.assertTrue(resolved.exists(), f"Broken post-install link in {installed_md}: {target} -> {resolved}")

        res_help = subprocess.run(["bash", str(installer), "--help"], env=env_default, capture_output=True, text=True, check=False)
        self.assertEqual(res_help.returncode, 0)
        self.assertIn("--experimental", res_help.stdout)

        res_bad = subprocess.run(
            ["bash", str(installer), "--unknown-flag"],
            env=env_default,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(res_bad.returncode, 0)
        self.assertIn("unknown flag", res_bad.stderr)


if __name__ == "__main__":
    unittest.main()
