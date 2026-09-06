# Step 4 — Tasks

Generates `tasks.md`, the checklist `/speckit-implement` will work through.
This is where the test-after-every-task hook gets its trigger: each task
ticked `[X]` runs pytest. So the tasks must be small, ordered, and each
backed by a test.

## Paste this

```text
/speckit-tasks Generate the tasks for Caramel AI from plan.md and spec.md. Requirements for the task list:

- Use a TDD approach: tests are required. For every implementation task, the test that proves it is either the task immediately before it or part of the same task.
- No more than 16 tasks in total. Small tasks: each one touches one file and can be finished in under ten minutes.
- Run strictly in sequence. Do not use the [P] parallel marker anywhere.
- Every task line includes the exact file path it edits.
- Order the phases to match the class timing in prd.md section 11:
  Phase 1 Setup — requirements.txt, .env.example, .gitignore, kb/*.md, empty tests/ folder, FastAPI app that serves a placeholder index.html.
  Phase 2 Foundational — retrieval function with its test; SYSTEM_PROMPT constant; history-to-contents conversion with its test.
  Phase 3 US1 — POST /api/chat with monkeypatched model test; real model call; static/index.html chat loop (messages, input, send, fetch).
  Phase 4 US2 — Talk to a Human button, name/email form, ticket ID, confirmation card. Frontend only.
  Phase 5 US3 — chips, typing indicator, New Chat, Copy.
  Phase 6 Polish — run the seven-step demo from prd.md section 10 by hand and fix anything that breaks.
- The last task in each phase is "run pytest and confirm green".

Do not add tasks for anything outside prd.md: no Docker, no CI, no linting setup, no README, no deployment.
```

## What you'll see

`specs/001-caramel-ai/tasks.md` with phases and lines like:

```text
- [ ] T003 Create kb/wifi.md with 6 numbered Wi-Fi troubleshooting steps
- [ ] T007 Write tests/test_retrieval.py covering best-match and zero-score cases
- [ ] T008 Implement retrieve() in main.py to make T007 pass
```

## Check before moving on

- Count the tasks. Sixteen or fewer. If more, reply: `Merge tasks until there
  are at most 16. Keep every test task.`
- Search for `[P]`. There should be none.
- Every task line has a file path. If any don't, reply: `Add the file path to
  every task line.`
- Test tasks exist and come *before* the code they test. If there are no
  test tasks at all, the model skipped TDD — reply: `Regenerate with TDD.
  Every implementation task needs a pytest test task before it.`

## If it goes wrong

Optional but useful with a smaller model: run `/speckit-analyze` here with no
arguments. It cross-checks spec, plan, and tasks and lists gaps. Fix anything
marked CRITICAL before step 6; ignore the rest.
