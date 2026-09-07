# Step 6 — Implement

Works through `tasks.md` top to bottom. The hooks in `.github/hooks/` run
pytest (in `backend/`) every time a task is ticked `[X]` and again when the
model says it's finished; a red test blocks the next task.

## Before you paste (or before the workflow reaches this step)

- `backend/.venv` exists with `pip install -e "backend[dev]"` — the hook
  needs pytest from it.
- `frontend/node_modules` exists (`npm install`) — do this **before class**
  on corporate Wi-Fi.
- `backend/.env` has a real `GOOGLE_API_KEY`. Without it the app builds and
  tests pass (LLM is mocked), but chat returns `503 LLM_NOT_CONFIGURED`.
- Reload the VS Code window once so the hooks are loaded.

## Paste this (only if running stages by hand — the workflow runs it for you)

```text
/speckit-implement Work through tasks.md one task at a time, in order. For each task: make the change, run the tests named in the task, and only if green mark it [X] in tasks.md and move on. If red, fix it before touching the next task. Do not skip ahead, do not batch tasks, do not add anything not in tasks.md. Follow the skills in .github/skills/. Report one line per completed task.
```

## Check when it finishes

```bash
cd backend  && ruff check . && pytest -q
cd frontend && npm run lint && npx tsc --noEmit && npx vitest run && npm run build
cd backend  && uvicorn app.main:app          # open http://localhost:8000
docker build -t caramel-ai . && docker run --env-file backend/.env -p 8000:8000 caramel-ai
```

Run the acceptance walkthrough in `prd.md` section 12.

## If it goes wrong

- **Red test it can't fix.** Paste the pytest error and: `Fix only this. Do
  not change the test unless the test is wrong.` Check the diff to
  `backend/tests/` — a smaller model sometimes weakens the assertion.
- **`npm run build` fails on types.** Paste the `tsc` error. Usually
  `types.ts` drifted from `schemas.py`; fix the type, not the call site.
- **CORS error in the browser.** The frontend hit `:8000` directly instead
  of through the proxy. Check `api/client.ts` uses relative `/api/...` URLs.
- **Files not in the plan.** `Delete <file>. The file list is fixed in plan.md.`
- **429 while running the walkthrough.** Change `MODEL` in `backend/.env` to
  `gemma-4-31b-it`, or use a fresh key. Quota is per key.
- **Stuck.** `git stash`, re-run from the first unchecked task. The `[X]`
  marks are the save-points.
