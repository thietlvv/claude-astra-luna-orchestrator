#!/usr/bin/env python3
"""Sum token usage for one Claude Code session, split by main thread and subagent.

Claude Code writes transcripts to ~/.claude/projects/<project>/<session>.jsonl,
and each subagent to <session>/subagents/agent-<id>.jsonl (with a matching
agent-<id>.meta.json). Assistant lines carry message.model and message.usage.
One API response can span several lines that repeat its usage, so responses
are de-duplicated by (message.id, requestId), keeping the largest usage.

Read-only, standard library only.

  scripts/token_usage.py --list                 recent sessions
  scripts/token_usage.py --latest               newest session
  scripts/token_usage.py --session 3f2a         session by id prefix
  scripts/token_usage.py --latest --format json
  scripts/token_usage.py --project myapp --list only projects whose folder contains "myapp"
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

FIELDS = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")


def empty() -> dict[str, int]:
    return {k: 0 for k in FIELDS}


def read_lines(path: Path):
    try:
        with path.open(encoding="utf-8", errors="replace") as fh:
            for raw in fh:
                raw = raw.strip()
                if not raw:
                    continue
                try:
                    yield json.loads(raw)
                except json.JSONDecodeError:
                    continue
    except OSError:
        return


def thread_usage(path: Path) -> dict:
    """Return {'usage': totals, 'models': {model: totals}, 'responses': n, 'first': ts, 'last': ts}."""
    best: dict[tuple, tuple[str, dict]] = {}
    first = last = None
    for d in read_lines(path):
        ts = d.get("timestamp")
        if ts:
            first = ts if first is None or ts < first else first
            last = ts if last is None or ts > last else last
        if d.get("type") != "assistant":
            continue
        msg = d.get("message") or {}
        usage = msg.get("usage") or {}
        if not usage:
            continue
        key = (msg.get("id"), d.get("requestId")) if msg.get("id") or d.get("requestId") else (id(d),)
        u = {k: int(usage.get(k) or 0) for k in FIELDS}
        prev = best.get(key)
        if prev is None or sum(u.values()) >= sum(prev[1].values()):
            best[key] = (msg.get("model") or "unknown", u)
    total, models = empty(), defaultdict(empty)
    for model, u in best.values():
        for k in FIELDS:
            total[k] += u[k]
            models[model][k] += u[k]
    return {"usage": total, "models": dict(models), "responses": len(best), "first": first, "last": last}


def agent_role(jsonl: Path) -> str:
    meta = jsonl.with_name(jsonl.stem + ".meta.json")
    try:
        data = json.loads(meta.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return "subagent"
    for k in ("agentType", "agent_type", "subagent_type", "subagentType", "name"):
        if isinstance(data.get(k), str) and data[k]:
            return data[k]
    return "subagent"


def find_sessions(projects_dir: Path, project_filter: str | None) -> list[Path]:
    out = []
    if not projects_dir.is_dir():
        return out
    for proj in projects_dir.iterdir():
        if not proj.is_dir() or (project_filter and project_filter not in proj.name):
            continue
        out.extend(p for p in proj.glob("*.jsonl") if p.is_file())
    return sorted(out, key=lambda p: p.stat().st_mtime, reverse=True)


def analyze(session_file: Path) -> list[dict]:
    threads = [{"thread": "main", "role": "root", **thread_usage(session_file)}]
    sub_dir = session_file.with_suffix("") / "subagents"
    for f in sorted(sub_dir.glob("agent-*.jsonl")) if sub_dir.is_dir() else []:
        threads.append({"thread": f.stem, "role": agent_role(f), **thread_usage(f)})
    return threads


def fmt(n: int) -> str:
    return f"{n:,}"


def render_md(session_file: Path, threads: list[dict]) -> str:
    rows = ["| Thread | Role | Model | Input | Cache write | Cache read | Output |", "|---|---|---|---:|---:|---:|---:|"]
    grand, by_role = empty(), defaultdict(empty)
    for t in threads:
        for model, u in sorted(t["models"].items()):
            rows.append(f"| {t['thread']} | {t['role']} | {model} | {fmt(u['input_tokens'])} | "
                        f"{fmt(u['cache_creation_input_tokens'])} | {fmt(u['cache_read_input_tokens'])} | {fmt(u['output_tokens'])} |")
        for k in FIELDS:
            grand[k] += t["usage"][k]
            by_role[t["role"]][k] += t["usage"][k]
    rows.append(f"| **total** | | | {fmt(grand['input_tokens'])} | {fmt(grand['cache_creation_input_tokens'])} | "
                f"{fmt(grand['cache_read_input_tokens'])} | {fmt(grand['output_tokens'])} |")
    all_in = grand["input_tokens"] + grand["cache_creation_input_tokens"] + grand["cache_read_input_tokens"]
    lines = [f"# Session {session_file.stem}", "", f"Project folder: `{session_file.parent.name}`",
             f"Threads: {len(threads)} (subagents: {len(threads) - 1})", ""] + rows + [""]
    if all_in:
        lines.append(f"Cache read share of input: {100 * grand['cache_read_input_tokens'] / all_in:.1f}%")
    lines.append("")
    lines.append("By role: " + ", ".join(f"{r} {fmt(sum(u.values()))}" for r, u in sorted(by_role.items())))
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--projects-dir", default=os.environ.get("CLAUDE_CONFIG_DIR", str(Path.home() / ".claude")) + "/projects")
    ap.add_argument("--project", help="only project folders whose name contains this text")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--list", action="store_true")
    g.add_argument("--latest", action="store_true")
    g.add_argument("--session", help="session id or unique prefix")
    ap.add_argument("--limit", type=int, default=15)
    ap.add_argument("--format", choices=("md", "json"), default="md")
    a = ap.parse_args(argv)

    sessions = find_sessions(Path(a.projects_dir), a.project)
    if not sessions:
        print(f"No sessions found under {a.projects_dir}", file=sys.stderr)
        return 1
    if a.list:
        for s in sessions[: a.limit]:
            n_sub = len(list((s.with_suffix("") / "subagents").glob("agent-*.jsonl")))
            print(f"{s.stem}  subagents={n_sub}  project={s.parent.name}")
        return 0
    if a.latest:
        target = sessions[0]
    else:
        matches = [s for s in sessions if s.stem.startswith(a.session)]
        if len(matches) != 1:
            print(f"{len(matches)} sessions match '{a.session}'", file=sys.stderr)
            return 1
        target = matches[0]
    threads = analyze(target)
    if a.format == "json":
        print(json.dumps({"session": target.stem, "project": target.parent.name, "threads": threads}, indent=2))
    else:
        print(render_md(target, threads), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
