# Step 6 — Implement

Builds the app by working through `tasks.md` top to bottom. The hooks in
`.github/hooks/` run pytest every time a task is ticked `[X]` and again when
the model says it's finished; a red test blocks the next task.

## Before you paste

- `pip install pytest` in the venv (the hook needs it; the task list installs
  the rest).
- `.env` exists with a real `GOOGLE_API_KEY`. Without it the app still builds
  and the tests still pass — the model call is monkeypatched in tests — but
  the live demo returns the canned reply.
- Reload the VS Code window once so the hooks are loaded.

## Paste this

```text
/speckit-implement Work through tasks.md one task at a time, in order. For each task: make the change, run pytest, and only if it is green mark the task [X] in tasks.md and move to the next. If pytest is red, fix it before touching the next task. Do not skip ahead, do not batch several tasks into one edit, and do not add anything that is not in tasks.md. Follow the skills in .github/skills/ for code conventions. Report one line per completed task.
```

## What you'll see

The model works through the phases. After each `[X]` the hook reports
`tests after ticking task N: … passed` in the chat. On a failure you'll see
`TESTS FAILED after ticking task N` with the pytest output, and the model
fixes it before continuing. Sixteen tasks takes a while — this is the part
of class where learners watch and you narrate.

At the end, the Stop hook runs the full suite once more.

## Check when it finishes

```bash
uvicorn main:app --reload
```

Open `http://localhost:8000` and run the seven-step demo from `prd.md`
section 10. Then `pytest -q` — all green.

## If it goes wrong

- **It stopped mid-way with a red test it can't fix.** Reply with the exact
  pytest error and: `Fix only this. Do not change the test unless the test
  is wrong.` A smaller model sometimes "fixes" a failure by weakening the
  assertion — check the diff to `tests/`.
- **It marked tasks [X] without running tests.** The hook still ran them.
  If they were red, the model saw the failure. Reply: `Go back to the first
  task with a failing test and fix it.`
- **It added files not in the plan.** Reply: `Delete <file>. The file list is
  fixed in plan.md.`
- **Rate limit (429) during the demo.** Switch `MODEL` in `main.py` to
  `gemma-4-31b-it`, or use a fresh API key. The quota is per key.
- **Everything is stuck.** `git stash`, re-run `/speckit-implement` from the
  first unchecked task. The `[X]` marks are the save-points.
