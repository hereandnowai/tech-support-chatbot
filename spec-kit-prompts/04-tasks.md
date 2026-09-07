# Step 4 — Tasks

Generates `tasks.md`. Each task ticked `[X]` triggers the pytest hook, so
tasks must be small, ordered, and each backed by a test.

## Paste this

```text
/speckit-tasks Generate the tasks for Caramel AI from plan.md and spec.md. Requirements for the task list:

- Tests are required. Every backend implementation task has its pytest test as the task immediately before it or in the same task. Every frontend task includes the Vitest test named in plan.md where one exists, and ends with "eslint, tsc --noEmit, and vite build pass".
- No more than 32 tasks. Each touches one or two files.
- Strictly sequential. Do not use the [P] marker anywhere.
- Every task line includes the exact file path(s).
- Phases, in this order:
  Phase 1 Setup — backend/pyproject.toml, backend/.env.example, backend/app/__init__.py, config.py; frontend scaffold via `npm create vite@latest frontend -- --template react-ts` with boilerplate removed, vitest and testing-library installed, vite.config.ts proxy and test config, eslint config; root README.md skeleton.
  Phase 2 Foundational — errors.py with test_errors.py; logging.py middleware with request-ID test; schemas.py with tests; retrieval.py protocol + KeywordRetriever with tests (kb files already exist); llm.py protocol + GeminiClient with the 503 and 429 paths tested; tickets.py protocol + InMemoryTicketRepository with tests; health router with test; main.py create_app wiring.
  Phase 3 US1 — chat router with LLMClient overridden in tests; types.ts; api/client.ts with client.test.ts; hooks/useChat.ts with useChat.test.ts including sessionStorage restore; Message, MessageList with test; Composer; SuggestedPrompts; App.tsx wiring; styles/tokens.css.
  Phase 4 US2 — tickets router with tests; TicketDialog with test; wire the button.
  Phase 5 US3 — ErrorBanner; error-code handling and retry in useChat; 429/503 rendering.
  Phase 6 US4 — Header with health indicator and New Chat; Copy; accessibility pass against FR-16.
  Phase 7 US5 — .github/workflows/ci.yml; Dockerfile; main.py serves dist at /; README complete; run the acceptance walkthrough in prd.md section 12 in all three modes and fix anything that fails.
- The last task in each phase is "run pytest and ruff in backend/, and eslint, tsc, vitest, vite build in frontend/; confirm green".

Do not add tasks for anything outside prd.md: no streaming (S-1 is stretch and gets no tasks), no database, no auth, no deployment beyond the Dockerfile.
```

## Check before moving on

- ≤ 32 tasks. If more: `Merge tasks until there are at most 32. Keep every test task.`
- No `[P]`.
- Every line has a file path.
- Backend test tasks exist and precede the code they test. If none:
  `Regenerate with TDD. Every backend implementation task needs a pytest
  test task before it.`

Optional with a smaller model: run `/speckit-analyze` here. Fix anything
marked CRITICAL; ignore the rest.
