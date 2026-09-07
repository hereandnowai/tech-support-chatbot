#!/usr/bin/env python3
"""Copilot hook: run pytest after each Spec Kit task is ticked, and when the agent stops.

Runs in backend/ if that folder exists (monorepo layout), otherwise the repo root.

Usage (called by .github/hooks/*.json, not by hand):
    run_tests.py post-tool   # after every tool call; runs tests only if tasks.md gained an [X]
    run_tests.py stop        # when the agent says it is done; runs the full suite

Reads the hook payload from stdin. Handles both payload shapes:
    VS Code : {"tool_name": ..., "tool_input": {...}, "cwd": ...}
    CLI     : {"toolName": ..., "toolArgs": ..., "cwd": ...}

Exit 0 = continue.  Exit 2 = blocking: the message on stderr is shown to the model.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

TAIL_LINES = 40                      # how much pytest output to hand back to the model
SHELL_TOOLS = ("bash", "shell", "terminal", "execute", "run_command", "runcommand")
DONE = re.compile(r"^\s*[-*]\s*\[[xX]\]", re.MULTILINE)


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) > 1 else "post-tool"
    payload = read_payload()
    root = Path(payload.get("cwd") or os.getcwd()).resolve()

    if mode == "post-tool":
        return on_post_tool(payload, root)
    if mode == "stop":
        return on_stop(payload, root)
    return ok(f"run_tests.py: unknown mode {mode!r}, ignoring")


# ---------------------------------------------------------------- events

def on_post_tool(payload: dict, root: Path) -> int:
    tool = str(payload.get("tool_name") or payload.get("toolName") or "").lower()
    if any(s in tool for s in SHELL_TOOLS):
        return 0                                   # never run tests inside the agent's own test run

    raw = json.dumps(payload)
    if "tasks.md" not in raw:
        return 0                                   # not a tasks.md edit — exit fast

    done_now = count_done_tasks(root)
    done_before = read_cache(root)
    write_cache(root, done_now)
    if done_now <= done_before:
        return 0                                   # tasks.md edited but nothing newly ticked

    newly = done_now - done_before
    label = f"task {done_now}" if newly == 1 else f"tasks {done_before + 1}-{done_now}"
    return run_pytest(root, f"after ticking {label}", blocking=True)


def on_stop(payload: dict, root: Path) -> int:
    if payload.get("stop_hook_active"):
        return 0                                   # we already blocked once this turn; don't loop
    return run_pytest(root, "at agent stop (full suite)", blocking=True)


# ---------------------------------------------------------------- pytest

def run_pytest(root: Path, why: str, blocking: bool) -> int:
    test_root = root / "backend" if (root / "backend").is_dir() else root
    py = venv_python(test_root) if (test_root / ".venv").exists() else venv_python(root)
    if not tests_present(test_root):
        return ok(f"tests {why}: no tests/ folder yet, continuing")

    cmd = [str(py), "-m", "pytest", "-q", "-x", "--no-header", "-p", "no:cacheprovider"]
    try:
        proc = subprocess.run(cmd, cwd=test_root, capture_output=True, text=True, timeout=170)
    except FileNotFoundError:
        return ok(f"tests {why}: python not found at {py}, continuing")
    except subprocess.TimeoutExpired:
        return fail(f"tests {why}: pytest timed out after 170s", blocking)

    out = (proc.stdout + proc.stderr).strip()
    if proc.returncode == 0:
        summary = out.splitlines()[-1] if out else "passed"
        return ok(f"tests {why}: {summary}")
    if proc.returncode == 5:
        return ok(f"tests {why}: no tests collected, continuing")
    if "No module named pytest" in out:
        return ok(f"tests {why}: pytest not installed (pip install pytest), continuing")

    tail = "\n".join(out.splitlines()[-TAIL_LINES:])
    todo = "finishing" if why.startswith("at agent stop") else "starting the next task"
    return fail(f"TESTS FAILED {why}. Fix these before {todo}.\n\n{tail}", blocking)


def venv_python(root: Path) -> Path:
    for cand in (root / ".venv/bin/python", root / ".venv/Scripts/python.exe"):
        if cand.exists():
            return cand
    return Path(sys.executable)


def tests_present(root: Path) -> bool:
    return any(root.glob("tests/test_*.py")) or any(root.glob("test_*.py"))


# ---------------------------------------------------------------- tasks.md bookkeeping

def count_done_tasks(root: Path) -> int:
    total = 0
    for path in root.glob("specs/**/tasks.md"):
        total += len(DONE.findall(path.read_text(encoding="utf-8", errors="replace")))
    return total


def cache_path(root: Path) -> Path:
    key = hashlib.sha1(str(root).encode()).hexdigest()[:12]
    return Path(tempfile.gettempdir()) / f"copilot-task-hook-{key}.json"


def read_cache(root: Path) -> int:
    try:
        return int(json.loads(cache_path(root).read_text())["done"])
    except Exception:
        return 0


def write_cache(root: Path, done: int) -> None:
    try:
        cache_path(root).write_text(json.dumps({"done": done}))
    except OSError:
        pass


# ---------------------------------------------------------------- output

def read_payload() -> dict:
    try:
        return json.loads(sys.stdin.read() or "{}")
    except json.JSONDecodeError:
        return {}


def ok(msg: str) -> int:
    print(json.dumps({"continue": True, "systemMessage": msg}))
    return 0


def fail(msg: str, blocking: bool) -> int:
    print(msg, file=sys.stderr)
    return 2 if blocking else 0


if __name__ == "__main__":
    sys.exit(main())
