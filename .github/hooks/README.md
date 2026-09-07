# Hooks — run tests after every Spec Kit task

Two gates, one script.

| Fires | When | What it does |
|---|---|---|
| `postToolUse` | after every Copilot tool call | If `specs/**/tasks.md` just gained a new `[X]`, run `pytest`. Otherwise exit in milliseconds. |
| `agentStop` / `Stop` | when Copilot says it has finished the turn | Run the full suite. |

Either gate: tests green → Copilot sees "tests … passed" and continues.
Tests red → hook exits `2`, the last 40 lines of pytest output go back to
Copilot as a blocking error, and it must fix before the next task.

## Why two JSON files

- `test-after-task.json` — GitHub Copilot CLI / cloud-agent format. VS Code
  reads this format too and converts `postToolUse` → `PostToolUse`.
- `test-on-stop.json` — VS Code's native `Stop` event. VS Code has no
  `agentStop`; the CLI has no `Stop`. Each surface ignores the one it doesn't
  know. If VS Code ever maps both, the stop gate runs twice — harmless, the
  second run is a no-op on `stop_hook_active`.

## Requirements

- `pytest` installed in `backend/.venv` (it is in `backend/requirements.txt`). Missing → the
  hook says so and continues; it never blocks on setup problems.
- Tests under `backend/tests/test_*.py` (or `tests/` if no `backend/`). None yet → "no tests/ folder yet, continuing".
  Spec Kit's TDD ordering creates them before the code they cover.
- Spec Kit tasks in `specs/<feature>/tasks.md` using `- [ ]` / `- [X]`.

## Try it by hand before class

```bash
# 1. pretend Copilot ticked a task
echo '{"tool_name":"editFiles","tool_input":{"filePath":"specs/001/tasks.md"},"cwd":"."}' \
  | python3 .github/hooks/scripts/run_tests.py post-tool ; echo "exit=$?"

# 2. pretend Copilot finished
echo '{"cwd":"."}' | python3 .github/hooks/scripts/run_tests.py stop ; echo "exit=$?"
```

`exit=0` and a JSON line = continue. `exit=2` and pytest output = blocked.

The "did a task get ticked" check compares against a count cached in the OS
temp dir. To reset it (e.g. after re-running `/speckit.tasks`), delete
`$TMPDIR/copilot-task-hook-*.json`.

## Known limits

- VS Code ignores hook `matcher` fields, so the script filters by tool name
  itself. Tool names containing `bash`, `shell`, `terminal`, `execute` are
  skipped — that's what stops it running tests inside Copilot's own test run.
- `postToolUse` exit `2` blocks in VS Code; the Copilot CLI treats it as a
  warning (still shown to the model). The `Stop` gate blocks on both.
- Payload field names come from the docs, not from a captured session. The
  script reads both `tool_name`/`toolName` shapes and falls back to searching
  the raw payload for `tasks.md`, so minor drift won't break it. Rehearse once.
