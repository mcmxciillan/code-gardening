#!/usr/bin/env python3
"""Zero-dependency SQLite Swarm Blackboard & Dashboard Compiler for /kudzu.

Implements the 5-table coordination schema (announce, assign, notes, subtasks,
landed) using Python's built-in sqlite3 module with WAL concurrency, immediate
write transactions, disjoint file-lease enforcement, and zero-LLM-token HTML
compilation for kudzu-dashboard.html.
"""

from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import html
import json
import os
from pathlib import Path
import posixpath
import sqlite3
import subprocess
import sys
from typing import Any, Iterator

NOTE_KINDS = ("contract", "discovery", "warning", "blocker")
SUBTASK_KINDS = ("canopy_stitch", "followup_shard", "verification_gap")
AGENT_KINDS = ("scout", "runner", "verifier")
FAILURE_VERDICT_TOKENS = ("FAIL", "GAP", "BLOCK", "VETO", "ERROR")
MAX_NOTE_CHARS = 2400

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS announce (
  key TEXT PRIMARY KEY,
  value TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS assign (
  agent_id TEXT PRIMARY KEY,
  role TEXT NOT NULL,
  kind TEXT NOT NULL DEFAULT 'runner',
  wave INTEGER NOT NULL,
  scope TEXT NOT NULL DEFAULT 'global',
  primary_task TEXT NOT NULL,
  owned_paths TEXT NOT NULL DEFAULT '[]',
  worktree_path TEXT NOT NULL DEFAULT '',
  status TEXT NOT NULL DEFAULT 'assigned',
  created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS notes (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  agent_id TEXT NOT NULL,
  scope TEXT NOT NULL DEFAULT 'global',
  kind TEXT NOT NULL DEFAULT 'discovery',
  body TEXT NOT NULL,
  created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_notes_scope ON notes(scope, id);

CREATE TABLE IF NOT EXISTS subtasks (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  parent_agent_id TEXT NOT NULL,
  kind TEXT NOT NULL,
  scope TEXT NOT NULL DEFAULT 'global',
  target_path TEXT NOT NULL DEFAULT '',
  spec TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'open',
  claimed_by TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_subtasks_status_kind ON subtasks(status, kind, id);

CREATE TABLE IF NOT EXISTS landed (
  agent_id TEXT PRIMARY KEY REFERENCES assign(agent_id) ON DELETE CASCADE,
  commit_sha TEXT NOT NULL DEFAULT '',
  diff_stat TEXT NOT NULL DEFAULT '',
  files_changed TEXT NOT NULL DEFAULT '[]',
  before_summary TEXT NOT NULL,
  before_excerpt TEXT NOT NULL,
  after_summary TEXT NOT NULL,
  why_it_helps TEXT NOT NULL DEFAULT '[]',
  after_excerpt TEXT NOT NULL,
  mermaid_delta TEXT NOT NULL DEFAULT '',
  verification_proof TEXT NOT NULL,
  verdict TEXT NOT NULL DEFAULT 'VERIFIED GREEN',
  landed_at TEXT NOT NULL
);
"""


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def open_db(db_path: str | Path, must_exist: bool = True) -> sqlite3.Connection:
    path = Path(db_path).expanduser().resolve()
    if must_exist and not path.exists():
        raise SystemExit(f"error: swarm database not found at {path} (run 'init' first)")
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path), timeout=15.0, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout = 15000;")
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA synchronous = NORMAL;")
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


@contextmanager
def write_tx(conn: sqlite3.Connection) -> Iterator[sqlite3.Connection]:
    conn.execute("BEGIN IMMEDIATE;")
    try:
        yield conn
        if conn.in_transaction:
            conn.execute("COMMIT;")
    except BaseException:
        if conn.in_transaction:
            conn.execute("ROLLBACK;")
        raise


def norm_rel_path(raw: str) -> str:
    cleaned = raw.strip().replace("\\", "/").lstrip("/")
    if not cleaned:
        return ""
    normalized = posixpath.normpath(cleaned)
    if normalized == ".." or normalized.startswith("../"):
        raise SystemExit(f"error: path '{raw}' escapes repository root ('{normalized}')")
    return normalized


def paths_overlap(path_a: str, path_b: str) -> bool:
    a, b = norm_rel_path(path_a), norm_rel_path(path_b)
    if not a or not b:
        return False
    return a == "." or b == "." or a == b or a.startswith(f"{b}/") or b.startswith(f"{a}/")


def worktrees_overlap(wt_a: str, wt_b: str) -> bool:
    raw_a = wt_a.strip().replace("\\", "/")
    raw_b = wt_b.strip().replace("\\", "/")
    if not raw_a or not raw_b:
        return False
    a = posixpath.normpath(raw_a)
    b = posixpath.normpath(raw_b)
    return a == b or a.startswith(f"{b}/") or b.startswith(f"{a}/")


def parse_list_field(raw: Any) -> list[str]:
    if raw is None:
        return []
    if isinstance(raw, list):
        return [str(x).strip() for x in raw if str(x).strip()]
    text = str(raw).strip()
    if not text:
        return []
    if text.startswith("["):
        try:
            loaded = json.loads(text)
            if isinstance(loaded, list):
                return [str(x).strip() for x in loaded if str(x).strip()]
        except json.JSONDecodeError:
            pass
    return [item.strip() for item in text.split(",") if item.strip()]


def exclude_kudzu_dir(repo_dir: Path) -> None:
    proc = subprocess.run(
        ["git", "-C", str(repo_dir), "rev-parse", "--git-path", "info/exclude"],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        return
    raw_exclude = proc.stdout.strip()
    exclude_path = Path(raw_exclude)
    if not exclude_path.is_absolute():
        exclude_path = (repo_dir / exclude_path).resolve()
    exclude_path.parent.mkdir(parents=True, exist_ok=True)
    existing = exclude_path.read_text(encoding="utf-8").splitlines() if exclude_path.exists() else []
    if ".kudzu/" not in existing:
        with exclude_path.open("a", encoding="utf-8") as handle:
            if existing and existing[-1] != "":
                handle.write("\n")
            handle.write(".kudzu/\n")


def git_commit_stats(repo_dir: Path, sha: str) -> tuple[str, list[str], str]:
    short_proc = subprocess.run(
        ["git", "-C", str(repo_dir), "rev-parse", "--short", sha],
        capture_output=True,
        text=True,
        check=False,
    )
    short_sha = short_proc.stdout.strip() if short_proc.returncode == 0 else sha[:7]
    numstat = subprocess.run(
        ["git", "-C", str(repo_dir), "show", "--numstat", "--format=", sha],
        capture_output=True,
        text=True,
        check=False,
    )
    if numstat.returncode != 0:
        return short_sha, [], ""
    added = removed = 0
    files: list[str] = []
    for line in numstat.stdout.splitlines():
        parts = line.split("\t")
        if len(parts) != 3:
            continue
        ins, dels, fpath = parts
        added += int(ins) if ins.isdigit() else 0
        removed += int(dels) if dels.isdigit() else 0
        files.append(fpath.strip())
    return short_sha, files, f"+{added} / -{removed}"


def git_range_summary(repo_dir: Path, baseline_sha: str) -> tuple[str, str]:
    head_proc = subprocess.run(
        ["git", "-C", str(repo_dir), "rev-parse", "--short", "HEAD"],
        capture_output=True,
        text=True,
        check=False,
    )
    head_sha = head_proc.stdout.strip() if head_proc.returncode == 0 else "HEAD"
    if not baseline_sha:
        return head_sha, ""
    diff_proc = subprocess.run(
        ["git", "-C", str(repo_dir), "diff", "--numstat", f"{baseline_sha}...HEAD"],
        capture_output=True,
        text=True,
        check=False,
    )
    if diff_proc.returncode != 0:
        return head_sha, ""
    files = added = removed = 0
    for line in diff_proc.stdout.splitlines():
        parts = line.split("\t")
        if len(parts) != 3:
            continue
        files += 1
        added += int(parts[0]) if parts[0].isdigit() else 0
        removed += int(parts[1]) if parts[1].isdigit() else 0
    return head_sha, f"{files} files changed (+{added} / -{removed})"


def check_wave_lease_conflicts(
    conn: sqlite3.Connection,
    agent_id: str,
    wave: int,
    candidate_paths: list[str],
    worktree_path: str,
    allow_overlap: bool,
) -> None:
    if allow_overlap or wave <= 0:
        return
    rows = conn.execute(
        "SELECT agent_id, owned_paths, worktree_path FROM assign WHERE wave = ? AND agent_id != ?",
        (wave, agent_id),
    ).fetchall()
    if worktree_path:
        for row in rows:
            if row["worktree_path"] and worktrees_overlap(worktree_path, row["worktree_path"]):
                raise SystemExit(
                    f"error: wave {wave} worktree collision between '{agent_id}' "
                    f"('{worktree_path}') and '{row['agent_id']}' ('{row['worktree_path']}'). "
                    "Assign each concurrent worktree runner a distinct worktree directory."
                )
        return
    if not candidate_paths:
        return
    for row in rows:
        if row["worktree_path"]:
            continue
        peer_paths = parse_list_field(row["owned_paths"])
        for cand in candidate_paths:
            for peer in peer_paths:
                if paths_overlap(cand, peer):
                    raise SystemExit(
                        f"error: wave {wave} disjoint-lease collision between '{agent_id}' "
                        f"('{cand}') and '{row['agent_id']}' ('{peer}'). "
                        "Split leases, move to separate waves, or isolate with worktrees."
                    )


def insert_assignment(conn: sqlite3.Connection, payload: dict[str, Any], allow_overlap: bool = False) -> None:
    agent_id = str(payload["agent_id"]).strip()
    role = str(payload["role"]).strip()
    kind = str(payload.get("kind", "runner")).strip().lower()
    if kind not in AGENT_KINDS:
        raise SystemExit(f"error: invalid agent kind '{kind}'; expected one of {AGENT_KINDS}")
    wave = int(payload["wave"])
    scope = str(payload.get("scope", "global")).strip() or "global"
    primary_task = str(payload["primary_task"]).strip()
    owned_paths = [norm_rel_path(p) for p in parse_list_field(payload.get("owned_paths")) if norm_rel_path(p)]
    worktree_path = str(payload.get("worktree_path", "")).strip()
    check_wave_lease_conflicts(
        conn,
        agent_id=agent_id,
        wave=wave,
        candidate_paths=owned_paths,
        worktree_path=worktree_path,
        allow_overlap=bool(payload.get("allow_overlap", allow_overlap)),
    )
    conn.execute(
        """
        INSERT INTO assign (
          agent_id, role, kind, wave, scope, primary_task,
          owned_paths, worktree_path, status, created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'assigned', ?)
        ON CONFLICT(agent_id) DO UPDATE SET
          role = excluded.role,
          kind = excluded.kind,
          wave = excluded.wave,
          scope = excluded.scope,
          primary_task = excluded.primary_task,
          owned_paths = excluded.owned_paths,
          worktree_path = excluded.worktree_path
        """,
        (
            agent_id,
            role,
            kind,
            wave,
            scope,
            primary_task,
            json.dumps(owned_paths),
            worktree_path,
            utc_now(),
        ),
    )


def cmd_init(args: argparse.Namespace) -> None:
    db_path = Path(args.db).expanduser().resolve()
    if args.reset and db_path.exists():
        for suffix in ("", "-wal", "-shm"):
            target = Path(f"{db_path}{suffix}")
            if target.exists():
                target.unlink()
    if args.exclude_git:
        if args.repo:
            repo_dir = Path(args.repo).expanduser().resolve()
        else:
            top = subprocess.run(
                ["git", "-C", str(db_path.parent), "rev-parse", "--show-toplevel"],
                capture_output=True,
                text=True,
                check=False,
            )
            repo_dir = Path(top.stdout.strip()).resolve() if top.returncode == 0 and top.stdout.strip() else db_path.parent.parent
        exclude_kudzu_dir(repo_dir)

    conn = open_db(db_path, must_exist=False)
    conn.executescript(SCHEMA_SQL)
    now = utc_now()
    with write_tx(conn):
        initial = {
            "goal": args.goal,
            "mode": args.mode,
            "project_name": args.project or Path.cwd().name,
            "base_branch": args.base_branch or "",
            "swarm_branch": args.swarm_branch or "",
            "baseline_sha": args.baseline_sha or "",
            "test_cmd": args.test_cmd or "",
        }
        for key, value in initial.items():
            if value != "":
                conn.execute(
                    """
                    INSERT INTO announce (key, value, updated_at) VALUES (?, ?, ?)
                    ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at
                    """,
                    (key, value, now),
                )
    conn.close()
    print(f"INITIALIZED db={db_path} mode={args.mode}")


def cmd_announce(args: argparse.Namespace) -> None:
    value = sys.stdin.read().strip() if args.stdin else (args.value or "")
    conn = open_db(args.db)
    with write_tx(conn):
        conn.execute(
            """
            INSERT INTO announce (key, value, updated_at) VALUES (?, ?, ?)
            ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at
            """,
            (args.key.strip(), value, utc_now()),
        )
    conn.close()
    print(f"ANNOUNCED key={args.key.strip()} chars={len(value)}")


def cmd_assign(args: argparse.Namespace) -> None:
    conn = open_db(args.db)
    with write_tx(conn):
        if args.batch_stdin:
            items = json.loads(sys.stdin.read())
            if not isinstance(items, list):
                raise SystemExit("error: --batch-stdin expects a JSON array of assignment objects")
            for item in items:
                insert_assignment(conn, item, allow_overlap=args.allow_overlap)
            count = len(items)
        else:
            if not (args.agent and args.role and args.wave is not None and args.task):
                raise SystemExit("error: --agent, --role, --wave, and --task are required unless --batch-stdin is set")
            insert_assignment(
                conn,
                {
                    "agent_id": args.agent,
                    "role": args.role,
                    "kind": args.kind,
                    "wave": args.wave,
                    "scope": args.scope,
                    "primary_task": args.task,
                    "owned_paths": args.paths or "",
                    "worktree_path": args.worktree or "",
                },
                allow_overlap=args.allow_overlap,
            )
            count = 1
    conn.close()
    print(f"ASSIGNED count={count}")


def cmd_context(args: argparse.Namespace) -> None:
    conn = open_db(args.db)
    ann = {r["key"]: r["value"] for r in conn.execute("SELECT key, value FROM announce ORDER BY key")}
    scope = args.scope or "global"
    agent_row = None
    if args.agent:
        agent_row = conn.execute("SELECT * FROM assign WHERE agent_id = ?", (args.agent,)).fetchone()
        if agent_row and not args.scope:
            scope = agent_row["scope"]

    scopes = ("global",) if scope == "global" else ("global", scope)
    placeholders = ",".join("?" for _ in scopes)
    notes = conn.execute(
        f"SELECT id, agent_id, scope, kind, body FROM notes WHERE scope IN ({placeholders}) ORDER BY id ASC",
        scopes,
    ).fetchall()
    conn.close()

    out: list[str] = ["=== KUDZU SWARM CONTEXT ==="]
    for label, key in (
        ("Goal", "goal"),
        ("Swarm Branch", "swarm_branch"),
        ("Baseline SHA", "baseline_sha"),
        ("Test Command", "test_cmd"),
    ):
        if ann.get(key):
            out.append(f"{label}: {ann[key]}")
    if ann.get("tier0_contracts"):
        out.append(f"\n[Tier-0 Frozen Contracts]\n{ann['tier0_contracts']}")
    if agent_row:
        paths = parse_list_field(agent_row["owned_paths"])
        out.append(
            f"\n[Assignment: {agent_row['agent_id']} ({agent_row['role']}) | Wave {agent_row['wave']} | Scope: {agent_row['scope']}]"
        )
        out.append(f"Primary Task: {agent_row['primary_task']}")
        if paths:
            out.append("Owned Paths: " + ", ".join(paths))
        if agent_row["worktree_path"]:
            out.append(f"Worktree: {agent_row['worktree_path']}")
    if notes:
        out.append(f"\n[Scoped Notes ({', '.join(scopes)})]")
        for note in notes:
            out.append(f"- [{note['kind'].upper()}] ({note['scope']} by {note['agent_id']}): {note['body']}")
    print("\n".join(out))


def cmd_note(args: argparse.Namespace) -> None:
    if args.kind not in NOTE_KINDS:
        raise SystemExit(f"error: invalid note kind '{args.kind}'; expected {NOTE_KINDS}")
    body = (sys.stdin.read() if args.stdin else (args.body or "")).strip()
    if not body:
        raise SystemExit("error: note body cannot be empty")
    if len(body) > MAX_NOTE_CHARS:
        body = body[: MAX_NOTE_CHARS - 3] + "..."
    conn = open_db(args.db)
    with write_tx(conn):
        cur = conn.execute(
            "INSERT INTO notes (agent_id, scope, kind, body, created_at) VALUES (?, ?, ?, ?, ?)",
            (args.agent.strip(), args.scope.strip() or "global", args.kind, body, utc_now()),
        )
        note_id = cur.lastrowid
    conn.close()
    print(f"NOTE_RECORDED id={note_id} scope={args.scope} kind={args.kind}")


def cmd_subtask_add(args: argparse.Namespace) -> None:
    if args.kind not in SUBTASK_KINDS:
        raise SystemExit(f"error: invalid subtask kind '{args.kind}'; expected {SUBTASK_KINDS}")
    spec = (sys.stdin.read() if args.stdin else (args.spec or "")).strip()
    if not spec:
        raise SystemExit("error: subtask spec cannot be empty")
    now = utc_now()
    conn = open_db(args.db)
    with write_tx(conn):
        cur = conn.execute(
            """
            INSERT INTO subtasks (parent_agent_id, kind, scope, target_path, spec, status, claimed_by, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, 'open', '', ?, ?)
            """,
            (
                args.agent.strip(),
                args.kind,
                args.scope.strip() or "global",
                norm_rel_path(args.target or ""),
                spec,
                now,
                now,
            ),
        )
        subtask_id = cur.lastrowid
    conn.close()
    print(f"SUBTASK_ADDED id={subtask_id} kind={args.kind} target={norm_rel_path(args.target or '') or '-'}")


def cmd_subtask_claim(args: argparse.Namespace) -> None:
    conn = open_db(args.db)
    claimed_payload: dict[str, Any] = {}
    with write_tx(conn):
        clauses = ["status = 'open'"]
        params: list[Any] = []
        if args.kind:
            clauses.append("kind = ?")
            params.append(args.kind)
        if args.scope:
            clauses.append("scope = ?")
            params.append(args.scope)
        where_sql = " AND ".join(clauses)
        row = conn.execute(
            f"SELECT id, parent_agent_id, kind, scope, target_path, spec FROM subtasks WHERE {where_sql} ORDER BY id ASC LIMIT 1",
            params,
        ).fetchone()
        if row:
            conn.execute(
                "UPDATE subtasks SET status = 'claimed', claimed_by = ?, updated_at = ? WHERE id = ?",
                (args.agent.strip(), utc_now(), row["id"]),
            )
            claimed_payload = dict(row)
            claimed_payload["status"] = "claimed"
            claimed_payload["claimed_by"] = args.agent.strip()
    conn.close()
    print(json.dumps(claimed_payload))


def cmd_subtask_done(args: argparse.Namespace) -> None:
    conn = open_db(args.db)
    with write_tx(conn):
        cur = conn.execute(
            "UPDATE subtasks SET status = 'done', claimed_by = COALESCE(NULLIF(claimed_by, ''), ?), updated_at = ? WHERE id = ?",
            (args.agent or "orchestrator", utc_now(), args.id),
        )
        if cur.rowcount == 0:
            raise SystemExit(f"error: subtask id {args.id} not found")
    conn.close()
    print(f"SUBTASK_DONE id={args.id}")


def cmd_subtask_list(args: argparse.Namespace) -> None:
    conn = open_db(args.db)
    clauses: list[str] = []
    params: list[Any] = []
    if args.status:
        clauses.append("status = ?")
        params.append(args.status)
    if args.kind:
        clauses.append("kind = ?")
        params.append(args.kind)
    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    rows = [dict(r) for r in conn.execute(f"SELECT * FROM subtasks {where_sql} ORDER BY id ASC", params).fetchall()]
    conn.close()
    print(json.dumps(rows, indent=2))


def cmd_land(args: argparse.Namespace) -> None:
    if args.json_input:
        raw = sys.stdin.read() if args.json_input == "-" else Path(args.json_input).read_text(encoding="utf-8")
        payload = json.loads(raw)
    else:
        if not (args.agent and args.before_summary and args.after_summary and args.proof):
            raise SystemExit(
                "error: pass --json - (or --json <file>) or provide --agent, --before-summary, --after-summary, and --proof"
            )
        payload = {
            "agent_id": args.agent,
            "commit_sha": args.commit_sha or "",
            "diff_stat": args.diff_stat or "",
            "files_changed": parse_list_field(args.files),
            "before_summary": args.before_summary,
            "before_excerpt": args.before_excerpt or "Baseline state inspected prior to swarm change.",
            "after_summary": args.after_summary,
            "why_it_helps": parse_list_field(args.why),
            "after_excerpt": args.after_excerpt or "Verified deliverable recorded.",
            "mermaid_delta": args.mermaid_delta or "",
            "verification_proof": args.proof,
            "verdict": args.verdict,
        }

    items = payload if isinstance(payload, list) else [payload]
    conn = open_db(args.db)
    landed_ids: list[str] = []
    with write_tx(conn):
        for item in items:
            agent_id = str(item["agent_id"]).strip()
            assigned = conn.execute("SELECT agent_id FROM assign WHERE agent_id = ?", (agent_id,)).fetchone()
            if not assigned:
                if item.get("role") and item.get("primary_task") and item.get("wave") is not None:
                    insert_assignment(conn, item, allow_overlap=True)
                else:
                    raise SystemExit(
                        f"error: agent_id '{agent_id}' is not registered in 'assign'. "
                        "Register via 'assign' first or include role, wave, and primary_task in the JSON payload."
                    )

            files_changed = [norm_rel_path(f) or f.strip() for f in parse_list_field(item.get("files_changed"))]
            why_bullets = parse_list_field(item.get("why_it_helps"))
            verdict = str(item.get("verdict", "VERIFIED GREEN")).strip() or "VERIFIED GREEN"
            conn.execute(
                """
                INSERT INTO landed (
                  agent_id, commit_sha, diff_stat, files_changed,
                  before_summary, before_excerpt, after_summary, why_it_helps,
                  after_excerpt, mermaid_delta, verification_proof, verdict, landed_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(agent_id) DO UPDATE SET
                  commit_sha = CASE WHEN excluded.commit_sha != '' THEN excluded.commit_sha ELSE landed.commit_sha END,
                  diff_stat = CASE WHEN excluded.diff_stat != '' THEN excluded.diff_stat ELSE landed.diff_stat END,
                  files_changed = CASE WHEN excluded.files_changed != '[]' THEN excluded.files_changed ELSE landed.files_changed END,
                  before_summary = excluded.before_summary,
                  before_excerpt = excluded.before_excerpt,
                  after_summary = excluded.after_summary,
                  why_it_helps = excluded.why_it_helps,
                  after_excerpt = excluded.after_excerpt,
                  mermaid_delta = excluded.mermaid_delta,
                  verification_proof = excluded.verification_proof,
                  verdict = excluded.verdict,
                  landed_at = excluded.landed_at
                """,
                (
                    agent_id,
                    str(item.get("commit_sha", "")).strip(),
                    str(item.get("diff_stat", "")).strip(),
                    json.dumps(files_changed),
                    str(item["before_summary"]).strip(),
                    str(item.get("before_excerpt", "Net-new capability or baseline state.")).strip(),
                    str(item["after_summary"]).strip(),
                    json.dumps(why_bullets),
                    str(item.get("after_excerpt", "Verified post-change state.")).strip(),
                    str(item.get("mermaid_delta", "")).strip(),
                    str(item["verification_proof"]).strip(),
                    verdict,
                    utc_now(),
                ),
            )
            new_status = "failed" if has_failure_verdict(verdict) else "landed"
            conn.execute("UPDATE assign SET status = ? WHERE agent_id = ?", (new_status, agent_id))
            landed_ids.append(agent_id)

        open_subtasks = conn.execute("SELECT COUNT(*) AS c FROM subtasks WHERE status = 'open'").fetchone()["c"]
    conn.close()
    print(f"LANDED agents={','.join(landed_ids)} open_subtasks={open_subtasks}")


def cmd_update_commit(args: argparse.Namespace) -> None:
    repo_dir = Path(args.repo).expanduser().resolve() if args.repo else Path.cwd()
    short_sha, files, diff_stat = git_commit_stats(repo_dir, args.sha.strip())
    conn = open_db(args.db)
    with write_tx(conn):
        row = conn.execute("SELECT files_changed FROM landed WHERE agent_id = ?", (args.agent.strip(),)).fetchone()
        if not row:
            raise SystemExit(f"error: agent '{args.agent}' has no row in 'landed' yet")
        existing_files = parse_list_field(row["files_changed"])
        merged_files = files if files else existing_files
        conn.execute(
            "UPDATE landed SET commit_sha = ?, diff_stat = ?, files_changed = ? WHERE agent_id = ?",
            (short_sha, diff_stat, json.dumps(merged_files), args.agent.strip()),
        )
    conn.close()
    print(f"COMMIT_LINKED agent={args.agent.strip()} sha={short_sha} diff='{diff_stat}'")


def cmd_status(args: argparse.Namespace) -> None:
    conn = open_db(args.db)
    waves = conn.execute(
        """
        SELECT wave,
               COUNT(*) AS total,
               SUM(CASE WHEN status = 'landed' THEN 1 ELSE 0 END) AS landed,
               SUM(CASE WHEN status != 'landed' THEN 1 ELSE 0 END) AS pending
        FROM assign
        GROUP BY wave
        ORDER BY wave ASC
        """
    ).fetchall()
    unlanded = [
        r["agent_id"]
        for r in conn.execute("SELECT agent_id FROM assign WHERE status != 'landed' ORDER BY wave, agent_id").fetchall()
    ]
    subtasks = conn.execute(
        "SELECT kind, status, COUNT(*) AS c FROM subtasks GROUP BY kind, status ORDER BY kind, status"
    ).fetchall()
    notes_count = conn.execute("SELECT COUNT(*) AS c FROM notes").fetchone()["c"]
    conn.close()

    summary = {
        "waves": [dict(w) for w in waves],
        "unlanded_agents": unlanded,
        "subtasks": [dict(s) for s in subtasks],
        "notes_count": notes_count,
    }
    print(json.dumps(summary, indent=2))


def wave_tag(wave: int, kind: str) -> tuple[str, str]:
    if kind == "verifier" or wave >= 90:
        return "verification", "Phase 4: Verification"
    if wave == 0 or kind == "scout":
        return "wave-0", "Wave 0: Scouts"
    return f"wave-{wave}", f"Wave {wave} (Parallel)"


def safe_mermaid_label(text: str, max_len: int = 44) -> str:
    compact = " ".join(text.replace('"', "'").split())
    if len(compact) > max_len:
        compact = compact[: max_len - 3] + "..."
    return compact


def build_default_topology_mermaid(ann: dict[str, str], rows: list[sqlite3.Row], stitch_count: int) -> str:
    lines = ["flowchart LR"]
    prev_nodes: list[str] = []
    if ann.get("mode", "code") == "code" and ann.get("swarm_branch"):
        base_b = safe_mermaid_label(ann.get("base_branch") or "base")
        swarm_b = safe_mermaid_label(ann.get("swarm_branch") or "swarm")
        lines.append(f'  ISO["Phase 0: Snapshot {base_b} -> {swarm_b}"]')
        prev_nodes = ["ISO"]
    else:
        lines.append('  START["Phase 0: Initialize Swarm Blackboard"]')
        prev_nodes = ["START"]

    grouped: dict[int, list[sqlite3.Row]] = {}
    for row in rows:
        key = 99 if (row["kind"] == "verifier" or row["wave"] >= 90) else int(row["wave"])
        grouped.setdefault(key, []).append(row)

    if 0 in grouped:
        scouts = grouped.pop(0)
        node_id = "W0"
        lines.append(f'  {node_id}["Wave 0: {len(scouts)} Terrain Scout(s)"]')
        for p in prev_nodes:
            lines.append(f"  {p} --> {node_id}")
        prev_nodes = [node_id]

    if ann.get("tier0_contracts"):
        lines.append('  T0["Phase 2: Tier-0 Contract Freeze"]')
        for p in prev_nodes:
            lines.append(f"  {p} --> T0")
        prev_nodes = ["T0"]

    verifiers = grouped.pop(99, [])
    for wave_num in sorted(grouped.keys()):
        w_agents = grouped[wave_num]
        if len(w_agents) <= 6:
            curr_nodes: list[str] = []
            lines.append(f'  subgraph SG_W{wave_num}["Wave {wave_num}: {len(w_agents)} Parallel Agent(s)"]')
            for idx, ag in enumerate(w_agents, start=1):
                nid = f"W{wave_num}_{idx}"
                lbl = safe_mermaid_label(f"{ag['agent_id']}: {ag['role']}", 38)
                lines.append(f'    {nid}["{lbl}"]')
                curr_nodes.append(nid)
            lines.append("  end")
        else:
            nid = f"W{wave_num}_ALL"
            lines.append(f'  {nid}["Wave {wave_num}: {len(w_agents)} Concurrent Runners"]')
            curr_nodes = [nid]

        for p in prev_nodes:
            for c in curr_nodes:
                lines.append(f"  {p} --> {c}")
        prev_nodes = curr_nodes

    stitch_label = f"Phase 4: Canopy Stitch ({stitch_count} Exports/Links)" if stitch_count else "Phase 4: Canopy Stitch & Full Suite"
    lines.append(f'  STITCH["{safe_mermaid_label(stitch_label, 48)}"]')
    for p in prev_nodes:
        lines.append(f"  {p} --> STITCH")
    prev_nodes = ["STITCH"]

    if verifiers:
        lines.append(f'  VER["Zero-Trust Verifier ({len(verifiers)})"]')
        for p in prev_nodes:
            lines.append(f"  {p} --> VER")
        prev_nodes = ["VER"]

    lines.append('  DASH["Phase 5: SQLite -> kudzu-dashboard.html"]')
    for p in prev_nodes:
        lines.append(f"  {p} --> DASH")
    return "\n".join(lines)


def esc(text: Any) -> str:
    return html.escape(str(text or ""), quote=True)


def esc_mermaid(diagram: str) -> str:
    return html.escape(diagram.strip(), quote=False)


def has_failure_verdict(verdict: str) -> bool:
    upper = (verdict or "").upper()
    return any(tok in upper for tok in FAILURE_VERDICT_TOKENS)


def is_verified_green(row: sqlite3.Row) -> bool:
    if row["before_summary"] is None or row["status"] == "failed":
        return False
    verdict = (row["verdict"] or "").strip().upper()
    return "PENDING" not in verdict and not has_failure_verdict(verdict)


def cmd_render_dashboard(args: argparse.Namespace) -> None:
    conn = open_db(args.db)
    ann = {r["key"]: r["value"] for r in conn.execute("SELECT key, value FROM announce").fetchall()}
    rows = conn.execute(
        """
        SELECT a.agent_id, a.role, a.kind, a.wave, a.scope, a.primary_task, a.owned_paths, a.status,
               l.commit_sha, l.diff_stat, l.files_changed, l.before_summary, l.before_excerpt,
               l.after_summary, l.why_it_helps, l.after_excerpt, l.mermaid_delta,
               l.verification_proof, l.verdict
        FROM assign a
        LEFT JOIN landed l ON l.agent_id = a.agent_id
        ORDER BY CASE WHEN a.kind = 'verifier' OR a.wave >= 90 THEN 999 ELSE a.wave END ASC,
                 a.agent_id ASC
        """
    ).fetchall()
    if not rows:
        raise SystemExit("error: cannot render dashboard with 0 assigned agents")

    missing = [r["agent_id"] for r in rows if r["before_summary"] is None]
    if missing and not args.allow_partial:
        raise SystemExit(
            f"error: 100% agent coverage guardrail triggered — missing 'landed' rows for: {', '.join(missing)}"
        )

    subtasks = conn.execute("SELECT * FROM subtasks ORDER BY id ASC").fetchall()
    notes_count = conn.execute("SELECT COUNT(*) AS c FROM notes").fetchone()["c"]
    conn.close()

    repo_dir = Path(args.repo).expanduser().resolve() if args.repo else Path.cwd()
    mode = ann.get("mode", "code")
    project_name = ann.get("project_name") or repo_dir.name
    goal = ann.get("goal") or "Parallel swarm execution"
    base_branch = ann.get("base_branch") or "main"
    swarm_branch = ann.get("swarm_branch") or f"{base_branch}-swarm"
    baseline_sha = ann.get("baseline_sha", "")
    short_baseline = baseline_sha[:7] if baseline_sha else "baseline"
    head_sha, total_diff = git_range_summary(repo_dir, baseline_sha) if mode == "code" else ("N/A", "Non-code synthesis")
    if ann.get("total_diff"):
        total_diff = ann["total_diff"]

    wave_counts: dict[str, int] = {}
    wave_labels: dict[str, str] = {}
    runner_wave_sizes: dict[int, int] = {}
    landed_count = 0
    verified_count = 0
    failed_count = 0
    for r in rows:
        w_tag, w_lbl = wave_tag(int(r["wave"]), r["kind"])
        wave_counts[w_tag] = wave_counts.get(w_tag, 0) + 1
        wave_labels[w_tag] = w_lbl
        runner_wave_sizes[int(r["wave"])] = runner_wave_sizes.get(int(r["wave"]), 0) + 1
        if r["before_summary"] is not None:
            landed_count += 1
        if is_verified_green(r):
            verified_count += 1
        elif r["status"] == "failed" or has_failure_verdict(r["verdict"] or ""):
            failed_count += 1

    open_gap_subtasks = sum(1 for s in subtasks if s["kind"] == "verification_gap" and s["status"] != "done")
    if verified_count == len(rows) and open_gap_subtasks == 0:
        gate_headline, gate_cls = "100% GREEN", "text-emerald-300"
    elif failed_count > 0 or open_gap_subtasks > 0:
        gate_headline, gate_cls = "GAPS / ATTENTION", "text-rose-300"
    else:
        gate_headline, gate_cls = f"PARTIAL ({verified_count}/{len(rows)})", "text-amber-300"
    verified_cls = "text-emerald-300" if verified_count == len(rows) else "text-amber-300"

    peak_width = max(runner_wave_sizes.values()) if runner_wave_sizes else len(rows)
    distinct_waves = len(runner_wave_sizes)
    stitch_rows = [s for s in subtasks if s["kind"] == "canopy_stitch"]
    topology_mermaid = ann.get("topology_mermaid") or build_default_topology_mermaid(ann, rows, len(stitch_rows))

    git_strip_html = ""
    if mode == "code":
        git_strip_html = f"""
      <div class="mt-5 grid grid-cols-1 md:grid-cols-3 gap-3 text-xs font-mono bg-slate-900/80 border border-slate-700 rounded-xl p-4 text-slate-200">
        <div><span class="text-slate-400">Source Branch:</span> <strong class="text-white">{esc(base_branch)}</strong> <span class="text-emerald-400">@ {esc(short_baseline)}</span></div>
        <div><span class="text-slate-400">Isolated Swarm Branch:</span> <strong class="text-indigo-300">{esc(swarm_branch)}</strong> <span class="text-indigo-200">@ {esc(head_sha)}</span></div>
        <div><span class="text-slate-400">Campaign Diff:</span> <strong class="text-emerald-300">{esc(total_diff or 'Verified clean')}</strong></div>
      </div>"""

    filter_buttons = [
        f'<button data-filter="all" class="wave-btn px-3.5 py-1.5 rounded-full text-xs font-semibold bg-slate-900 text-white">All ({len(rows)})</button>'
    ]
    for w_tag, count in wave_counts.items():
        filter_buttons.append(
            f'<button data-filter="{esc(w_tag)}" class="wave-btn px-3.5 py-1.5 rounded-full text-xs font-semibold bg-slate-100 text-slate-700 hover:bg-slate-200">{esc(wave_labels[w_tag])} ({count})</button>'
        )

    roster_rows_html: list[str] = []
    cards_html: list[str] = []
    for idx, r in enumerate(rows, start=1):
        anchor_id = f"agent-{idx:02d}"
        w_tag, w_lbl = wave_tag(int(r["wave"]), r["kind"])
        files_list = parse_list_field(r["files_changed"]) or parse_list_field(r["owned_paths"])
        scope_or_commit = r["commit_sha"] or r["scope"] or "global"
        if r["commit_sha"] and r["diff_stat"]:
            commit_badge = f"commit {r['commit_sha']} · {r['diff_stat']}"
        elif r["commit_sha"]:
            commit_badge = f"commit {r['commit_sha']}"
        else:
            commit_badge = f"scope: {r['scope']}"

        verdict = r["verdict"] or ("VERIFIED GREEN" if r["before_summary"] else "PENDING")
        if is_verified_green(r):
            badge_cls = "bg-emerald-500 text-slate-950"
        elif r["status"] == "failed" or has_failure_verdict(verdict):
            badge_cls = "bg-rose-500 text-white"
        else:
            badge_cls = "bg-amber-400 text-slate-950"

        before_sum = r["before_summary"] or "Pending execution."
        after_sum = r["after_summary"] or "Pending execution."
        headline = f"{before_sum[:56]}... → {after_sum[:56]}..." if len(before_sum) > 58 or len(after_sum) > 58 else f"{before_sum} → {after_sum}"

        roster_rows_html.append(
            f"""
            <tr data-wave="{esc(w_tag)}" class="roster-row border-t border-slate-100 hover:bg-slate-50/80">
              <td class="py-3 px-4 font-mono text-xs font-semibold"><a href="#{anchor_id}" class="text-indigo-600 hover:underline">{esc(r['agent_id'])}</a><div class="text-slate-500 font-sans font-normal">{esc(r['role'])}</div></td>
              <td class="py-3 px-4 text-xs"><span class="inline-block whitespace-nowrap px-2 py-0.5 rounded-full bg-indigo-50 text-indigo-700 font-medium">{esc(w_lbl)}</span></td>
              <td class="py-3 px-4 text-sm text-slate-800">{esc(r['primary_task'])}</td>
              <td class="py-3 px-4 font-mono text-xs text-slate-600">{esc(scope_or_commit)}</td>
              <td class="py-3 px-4 text-xs text-slate-600">{esc(headline)}</td>
              <td class="py-3 px-4 text-xs"><span class="inline-block whitespace-nowrap px-2.5 py-0.5 rounded-full font-bold {badge_cls}">{esc(verdict)}</span></td>
            </tr>"""
        )

        why_items = parse_list_field(r["why_it_helps"])
        why_html = ""
        if why_items:
            bullets = "".join(f"<li>{esc(b)}</li>" for b in why_items)
            why_html = f'<ul class="text-xs text-emerald-950 list-disc list-inside space-y-1 font-medium">{bullets}</ul>'

        files_html = "<br/>".join(esc(f) for f in files_list) if files_list else esc(r["scope"] or "read-only")
        mermaid_delta_html = ""
        if r["mermaid_delta"]:
            mermaid_delta_html = f"""
      <div class="rounded-xl border border-slate-200 bg-slate-50 p-4">
        <div class="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2">Structural Seam Delta</div>
        <pre class="mermaid text-xs">{esc_mermaid(r['mermaid_delta'])}</pre>
      </div>"""

        cards_html.append(
            f"""
    <article id="{anchor_id}" data-wave="{esc(w_tag)}" class="agent-card bg-white rounded-2xl shadow-sm border border-slate-200 overflow-hidden">
      <div class="px-6 py-4 bg-slate-900 text-white flex flex-wrap items-center justify-between gap-3">
        <div class="flex items-center gap-3">
          <span class="px-2.5 py-1 rounded-md bg-emerald-500/20 text-emerald-300 font-mono text-xs font-bold">{esc(r['agent_id'].upper())} · {esc(r['kind'].upper())}</span>
          <h3 class="text-lg font-semibold">{esc(r['role'])}</h3>
        </div>
        <div class="flex items-center gap-2 text-xs">
          <span class="px-2.5 py-1 rounded-full bg-indigo-500/30 text-indigo-200">{esc(w_lbl)}</span>
          <span class="px-2.5 py-1 rounded-full bg-slate-800 font-mono text-slate-300">{esc(commit_badge)}</span>
          <span class="px-2.5 py-1 rounded-full font-bold {badge_cls}">{esc(verdict)}</span>
        </div>
      </div>

      <div class="p-6 space-y-5">
        <div class="flex flex-wrap items-start justify-between gap-4 border-b border-slate-100 pb-4">
          <div class="max-w-3xl">
            <div class="text-xs font-bold uppercase tracking-wider text-slate-400">Primary Task</div>
            <p class="text-base font-medium text-slate-900 mt-1">{esc(r['primary_task'])}</p>
          </div>
          <div class="text-xs font-mono bg-slate-100 text-slate-700 px-3 py-2 rounded-lg">{files_html}</div>
        </div>

        <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div class="rounded-xl border border-rose-200 bg-rose-50/50 p-4 space-y-3">
            <div class="flex items-center justify-between">
              <span class="text-xs font-bold uppercase tracking-wider text-rose-800">Before State (Pre-Swarm Baseline)</span>
              <span class="text-xs font-mono text-rose-700">{esc(short_baseline if mode == 'code' else 'Initial State')}</span>
            </div>
            <p class="text-sm text-slate-800">{esc(before_sum)}</p>
            <pre class="text-xs bg-white border border-rose-100 rounded-lg p-3 overflow-x-auto font-mono text-slate-700 whitespace-pre-wrap">{esc(r['before_excerpt'] or 'Baseline state prior to agent execution.')}</pre>
          </div>

          <div class="rounded-xl border border-emerald-200 bg-emerald-50/50 p-4 space-y-3">
            <div class="flex items-center justify-between">
              <span class="text-xs font-bold uppercase tracking-wider text-emerald-800">After State ({esc('On ' + swarm_branch if mode == 'code' else 'Verified Deliverable')})</span>
              <span class="text-xs font-mono text-emerald-700">{esc(r['commit_sha'] or 'Verified')}</span>
            </div>
            <p class="text-sm text-slate-800">{esc(after_sum)}</p>
            {why_html}
            <pre class="text-xs bg-white border border-emerald-100 rounded-lg p-3 overflow-x-auto font-mono text-slate-800 whitespace-pre-wrap">{esc(r['after_excerpt'] or 'Verified deliverable recorded in SQLite blackboard.')}</pre>
          </div>
        </div>
        {mermaid_delta_html}
        <div class="pt-2 border-t border-slate-100 flex flex-wrap items-center justify-between gap-2 text-xs text-slate-600">
          <span><strong>Verification Proof:</strong> <code class="bg-slate-100 px-1.5 py-0.5 rounded">{esc(r['verification_proof'] or 'Pending')}</code></span>
          <a href="#top" class="text-indigo-600 hover:underline">↑ Back to Agent Roster</a>
        </div>
      </div>
    </article>"""
        )

    subtasks_section_html = ""
    if subtasks:
        st_items = "".join(
            f"""
            <tr class="border-t border-slate-100 text-xs">
              <td class="py-2.5 px-3 font-mono">#{s['id']}</td>
              <td class="py-2.5 px-3"><span class="px-2 py-0.5 rounded bg-slate-100 font-mono">{esc(s['kind'])}</span></td>
              <td class="py-2.5 px-3 font-mono text-slate-600">{esc(s['parent_agent_id'])}</td>
              <td class="py-2.5 px-3 font-mono text-slate-700">{esc(s['target_path'] or '-')}</td>
              <td class="py-2.5 px-3 text-slate-800">{esc(s['spec'])}</td>
              <td class="py-2.5 px-3 font-semibold {'text-emerald-700' if s['status'] == 'done' else 'text-amber-700'}">{esc(s['status'].upper())}</td>
            </tr>"""
            for s in subtasks
        )
        subtasks_section_html = f"""
  <section class="bg-white rounded-2xl shadow-sm border border-slate-200 p-6 space-y-3">
    <h2 class="text-lg font-bold text-slate-900">Canopy Stitch &amp; Emergent Subtasks Queue (SQLite <code>subtasks</code>)</h2>
    <div class="overflow-x-auto">
      <table class="w-full text-left border-collapse">
        <thead>
          <tr class="text-xs uppercase tracking-wider text-slate-400 border-b border-slate-200">
            <th class="py-2 px-3">ID</th><th class="py-2 px-3">Kind</th><th class="py-2 px-3">Author</th><th class="py-2 px-3">Target Path</th><th class="py-2 px-3">Specification / Export</th><th class="py-2 px-3">Status</th>
          </tr>
        </thead>
        <tbody>{st_items}</tbody>
      </table>
    </div>
  </section>"""

    page_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(project_name)} — Kudzu Swarm Before &amp; After Ledger</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <script type="module">
    import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs';
    mermaid.initialize({{ startOnLoad: true, theme: 'neutral', securityLevel: 'strict' }});
  </script>
</head>
<body id="top" class="bg-slate-50 text-slate-900 p-6 md:p-8 max-w-7xl mx-auto space-y-8">
  <header class="bg-gradient-to-br from-slate-950 via-slate-900 to-indigo-950 text-white rounded-3xl p-8 shadow-lg">
    <div class="flex flex-wrap items-center justify-between gap-3">
      <span class="px-3 py-1 rounded-full bg-emerald-500/20 text-emerald-300 text-xs font-bold tracking-wider uppercase">/kudzu Swarm Ledger · SQLite Blackboard</span>
      <span class="text-xs font-mono text-slate-300">tables: {len(rows)} assign · {notes_count} notes · {len(subtasks)} subtasks · {landed_count} landed</span>
    </div>
    <h1 class="text-2xl md:text-3xl font-bold mt-3">{esc(project_name)} — Swarm Execution &amp; Per-Agent Before/After Report</h1>
    <p class="text-slate-300 mt-2 max-w-4xl text-sm md:text-base">{esc(goal)}</p>
    {git_strip_html}
    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mt-6">
      <div class="bg-white/10 backdrop-blur rounded-2xl p-4 border border-white/10">
        <div class="text-xs uppercase tracking-wider text-slate-300">Total Swarm Agents</div>
        <div class="text-2xl font-bold mt-1">{len(rows)}</div>
        <div class="text-xs text-slate-300 mt-1">100% logged in SQLite ledger</div>
      </div>
      <div class="bg-white/10 backdrop-blur rounded-2xl p-4 border border-white/10">
        <div class="text-xs uppercase tracking-wider text-slate-300">Waves &amp; Peak Width</div>
        <div class="text-2xl font-bold mt-1">{distinct_waves} Waves · {peak_width} Wide</div>
        <div class="text-xs text-slate-300 mt-1">Concurrent wave execution</div>
      </div>
      <div class="bg-white/10 backdrop-blur rounded-2xl p-4 border border-white/10">
        <div class="text-xs uppercase tracking-wider text-slate-300">Deliverables Landed</div>
        <div class="text-2xl font-bold mt-1 {verified_cls}">{verified_count}/{len(rows)} Verified</div>
        <div class="text-xs text-slate-300 mt-1">{len(subtasks)} subtasks / stitch items tracked</div>
      </div>
      <div class="bg-white/10 backdrop-blur rounded-2xl p-4 border border-white/10">
        <div class="text-xs uppercase tracking-wider text-slate-300">Quality &amp; Anchor Gate</div>
        <div class="text-2xl font-bold mt-1 {gate_cls}">{esc(gate_headline)}</div>
        <div class="text-xs text-slate-300 mt-1">{esc(ann.get('test_cmd') or 'All swarm verification checks passed')}</div>
      </div>
    </div>
  </header>

  <section class="bg-white rounded-2xl shadow-sm border border-slate-200 p-6 space-y-3">
    <h2 class="text-lg font-bold text-slate-900">Swarm Fission &amp; Wave Execution Topology</h2>
    <div class="overflow-x-auto">
      <pre class="mermaid">{esc_mermaid(topology_mermaid)}</pre>
    </div>
  </section>

  <section class="bg-white rounded-2xl shadow-sm border border-slate-200 p-6 space-y-4">
    <div class="flex flex-wrap items-center justify-between gap-3">
      <h2 class="text-lg font-bold text-slate-900">Agent Roster &amp; Wave Filter</h2>
      <div class="flex flex-wrap gap-2">{''.join(filter_buttons)}</div>
    </div>
    <div class="overflow-x-auto">
      <table class="w-full text-left border-collapse">
        <thead>
          <tr class="text-xs uppercase tracking-wider text-slate-400 border-b border-slate-200">
            <th class="py-2.5 px-4">Agent ID &amp; Role</th>
            <th class="py-2.5 px-4">Wave</th>
            <th class="py-2.5 px-4">Primary Task</th>
            <th class="py-2.5 px-4">Scope / Commit</th>
            <th class="py-2.5 px-4">Before → After Headline</th>
            <th class="py-2.5 px-4">Status</th>
          </tr>
        </thead>
        <tbody>{''.join(roster_rows_html)}</tbody>
      </table>
    </div>
  </section>
  {subtasks_section_html}
  <section class="space-y-6">
    <h2 class="text-xl font-bold text-slate-900">Per-Agent Before vs. After State Cards ({len(rows)} Agents)</h2>
    {''.join(cards_html)}
  </section>

  <script>
    document.querySelectorAll('.wave-btn').forEach((btn) => {{
      btn.addEventListener('click', () => {{
        const target = btn.getAttribute('data-filter');
        document.querySelectorAll('.wave-btn').forEach((b) => {{
          b.className = 'wave-btn px-3.5 py-1.5 rounded-full text-xs font-semibold ' +
            (b === btn ? 'bg-slate-900 text-white' : 'bg-slate-100 text-slate-700 hover:bg-slate-200');
        }});
        document.querySelectorAll('[data-wave]').forEach((el) => {{
          el.style.display = (target === 'all' || el.getAttribute('data-wave') === target) ? '' : 'none';
        }});
      }});
    }});
  </script>
</body>
</html>
"""
    out_path = Path(args.out).expanduser().resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(page_html, encoding="utf-8")

    db_file = Path(args.db).expanduser().resolve()
    if args.archive_db:
        archive_path = Path(args.archive_db).expanduser().resolve()
        archive_path.parent.mkdir(parents=True, exist_ok=True)
        if archive_path != db_file:
            if archive_path.exists():
                archive_path.unlink()
            src_conn = open_db(db_file)
            dst_conn = sqlite3.connect(str(archive_path))
            with dst_conn:
                src_conn.backup(dst_conn)
            dst_conn.close()
            src_conn.close()

    if args.cleanup and db_file.parent.name == ".kudzu":
        for suffix in ("", "-wal", "-shm"):
            candidate = Path(f"{db_file}{suffix}")
            if candidate.exists():
                candidate.unlink()
        try:
            db_file.parent.rmdir()
        except OSError:
            pass

    print(f"DASHBOARD_RENDERED out={out_path} agents={len(rows)} bytes={len(page_html.encode('utf-8'))}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Kudzu SQLite Swarm Blackboard & Dashboard Compiler")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init", help="Initialize .kudzu/swarm.db with WAL mode and 5-table schema")
    p_init.add_argument("--db", required=True, help="Path to SQLite database file")
    p_init.add_argument("--goal", required=True, help="Plain-English swarm goal")
    p_init.add_argument("--mode", choices=("code", "non-code"), default="code")
    p_init.add_argument("--project", default="")
    p_init.add_argument("--base-branch", default="")
    p_init.add_argument("--swarm-branch", default="")
    p_init.add_argument("--baseline-sha", default="")
    p_init.add_argument("--test-cmd", default="")
    p_init.add_argument("--repo", default="", help="Repository root for .git/info/exclude registration")
    p_init.add_argument("--exclude-git", action="store_true", help="Add .kudzu/ to git info/exclude")
    p_init.add_argument("--reset", action="store_true", help="Recreate DB cleanly if a stale file exists")
    p_init.set_defaults(func=cmd_init)

    p_ann = sub.add_parser("announce", help="Set a global directive or metadata key in 'announce'")
    p_ann.add_argument("--db", required=True)
    p_ann.add_argument("--key", required=True)
    p_ann.add_argument("--value", default="")
    p_ann.add_argument("--stdin", action="store_true", help="Read value from stdin")
    p_ann.set_defaults(func=cmd_announce)

    p_asg = sub.add_parser("assign", help="Register one or a JSON batch of agents in 'assign' with lease checks")
    p_asg.add_argument("--db", required=True)
    p_asg.add_argument("--agent", default="")
    p_asg.add_argument("--role", default="")
    p_asg.add_argument("--kind", choices=AGENT_KINDS, default="runner")
    p_asg.add_argument("--wave", type=int, default=None)
    p_asg.add_argument("--scope", default="global")
    p_asg.add_argument("--task", default="")
    p_asg.add_argument("--paths", default="", help="Comma-separated or JSON array of owned relative paths")
    p_asg.add_argument("--worktree", default="", help="Worktree path if worktree-isolated")
    p_asg.add_argument("--allow-overlap", action="store_true")
    p_asg.add_argument("--batch-stdin", action="store_true", help="Read JSON array of assignments from stdin")
    p_asg.set_defaults(func=cmd_assign)

    p_ctx = sub.add_parser("context", help="Read scoped announcements, assignment, and notes for an agent")
    p_ctx.add_argument("--db", required=True)
    p_ctx.add_argument("--agent", default="")
    p_ctx.add_argument("--scope", default="")
    p_ctx.set_defaults(func=cmd_context)

    p_note = sub.add_parser("note", help="Post a scoped note to 'notes'")
    p_note.add_argument("--db", required=True)
    p_note.add_argument("--agent", required=True)
    p_note.add_argument("--scope", default="global")
    p_note.add_argument("--kind", choices=NOTE_KINDS, default="discovery")
    p_note.add_argument("--body", default="")
    p_note.add_argument("--stdin", action="store_true")
    p_note.set_defaults(func=cmd_note)

    p_st_add = sub.add_parser("subtask-add", help="Add a canopy_stitch or followup_shard row to 'subtasks'")
    p_st_add.add_argument("--db", required=True)
    p_st_add.add_argument("--agent", required=True)
    p_st_add.add_argument("--kind", choices=SUBTASK_KINDS, required=True)
    p_st_add.add_argument("--scope", default="global")
    p_st_add.add_argument("--target", default="")
    p_st_add.add_argument("--spec", default="")
    p_st_add.add_argument("--stdin", action="store_true")
    p_st_add.set_defaults(func=cmd_subtask_add)

    p_st_claim = sub.add_parser("subtask-claim", help="Atomically claim the next open subtask")
    p_st_claim.add_argument("--db", required=True)
    p_st_claim.add_argument("--agent", required=True)
    p_st_claim.add_argument("--kind", choices=SUBTASK_KINDS, default=None)
    p_st_claim.add_argument("--scope", default="")
    p_st_claim.set_defaults(func=cmd_subtask_claim)

    p_st_done = sub.add_parser("subtask-done", help="Mark a subtask done")
    p_st_done.add_argument("--db", required=True)
    p_st_done.add_argument("--id", type=int, required=True)
    p_st_done.add_argument("--agent", default="")
    p_st_done.set_defaults(func=cmd_subtask_done)

    p_st_list = sub.add_parser("subtask-list", help="List subtasks as JSON")
    p_st_list.add_argument("--db", required=True)
    p_st_list.add_argument("--status", choices=("open", "claimed", "done"), default=None)
    p_st_list.add_argument("--kind", choices=SUBTASK_KINDS, default=None)
    p_st_list.set_defaults(func=cmd_subtask_list)

    p_land = sub.add_parser("land", help="Record Before/After deliverable in 'landed' via JSON or flags")
    p_land.add_argument("--db", required=True)
    p_land.add_argument("--json", dest="json_input", default="", help="'-' for stdin JSON or path to JSON file")
    p_land.add_argument("--agent", default="")
    p_land.add_argument("--commit-sha", default="")
    p_land.add_argument("--diff-stat", default="")
    p_land.add_argument("--files", default="")
    p_land.add_argument("--before-summary", default="")
    p_land.add_argument("--before-excerpt", default="")
    p_land.add_argument("--after-summary", default="")
    p_land.add_argument("--why", default="", help="Comma-separated or JSON array of value bullets")
    p_land.add_argument("--after-excerpt", default="")
    p_land.add_argument("--mermaid-delta", default="")
    p_land.add_argument("--proof", default="")
    p_land.add_argument("--verdict", default="VERIFIED GREEN")
    p_land.set_defaults(func=cmd_land)

    p_sha = sub.add_parser("update-commit", help="Attach Git commit SHA and diff stats to a landed runner")
    p_sha.add_argument("--db", required=True)
    p_sha.add_argument("--agent", required=True)
    p_sha.add_argument("--sha", required=True)
    p_sha.add_argument("--repo", default="")
    p_sha.set_defaults(func=cmd_update_commit)

    p_stat = sub.add_parser("status", help="Print compact Wave Barrier status JSON")
    p_stat.add_argument("--db", required=True)
    p_stat.set_defaults(func=cmd_status)

    p_dash = sub.add_parser("render-dashboard", help="Deterministically render kudzu-dashboard.html from SQLite")
    p_dash.add_argument("--db", required=True)
    p_dash.add_argument("--out", required=True)
    p_dash.add_argument("--repo", default="")
    p_dash.add_argument("--archive-db", default="", help="Optional path to save a single-file SQLite backup archive")
    p_dash.add_argument("--cleanup", action="store_true", help="Remove workspace .kudzu/swarm.db* after archiving")
    p_dash.add_argument("--allow-partial", action="store_true")
    p_dash.set_defaults(func=cmd_render_dashboard)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
