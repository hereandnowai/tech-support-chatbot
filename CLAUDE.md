# Caramel AI — tech-support-chatbot

Prototype IT-support chatbot ("Caramel AI"), scoped to be built **live in a
two-hour GitHub Copilot training class**. This repo is standalone — it began
as a subfolder of the HERE AND NOW AI / GL Copilot training-materials repo
but now has its own git history and its own public GitHub repo. Its `.github/`
and memory are independent of that parent repo's.

**Read `prd.md` first.** It is the source of truth for scope, stack, and what
is deliberately left out. Everything else in this repo exists to help a
smaller Copilot model build exactly that PRD without drifting.

## Status

Planning and scaffolding only. **No application code exists yet** — no
`main.py`, no `static/`, no `kb/*.md`. The build happens by running the
prompts in `spec-kit-prompts/` against GitHub Copilot in class.

## Layout

```
prd.md                    the spec — stack, scope, cut list, demo script, timing
.github/copilot-instructions.md   always-loaded rules for Copilot
.github/skills/            on-demand reference: gemini-api, fastapi, python-backend
                            (react-frontend, langchain-langgraph — only if the
                            PRD is changed to need them; not the current path)
.github/hooks/              runs pytest after each Spec Kit task is ticked [X],
                            and again when the agent stops; blocks on red tests
spec-kit-prompts/           six copy-paste prompts driving the Spec Kit build:
                            constitution -> specify -> plan -> tasks ->
                            tasks-to-issues (optional) -> implement
```

## Stack (fixed by the PRD — don't add to it)

FastAPI + vanilla JS single HTML page (no React, no build step, no database).
Keyword-scoring retrieval over `kb/*.md` (no embeddings, no vector store).
Models: `gemma-4-26b-a4b-it` (primary, MoE, fast) / `gemma-4-31b-it`
(fallback, dense) via the Google AI Studio free tier. Backend is stateless —
the browser holds the conversation history and resends it every turn.

## Running the build

1. `specify init . --integration copilot --script sh --force` — installs
   Spec Kit's templates/scripts, merges safely into the existing `.github/`.
2. Put a real key in `.env` (`GOOGLE_API_KEY=...`).
3. Paste the prompts in `spec-kit-prompts/01-constitution.md` through
   `06-implement.md`, in order, into Copilot Chat.

Once code exists: `uvicorn main:app --reload`, `pytest -q`.

## Conventions

- Classroom code: readable top-to-bottom over "correct." No abstraction with
  one caller. One file (`main.py`) until it passes ~150 lines.
- `prd.md` outranks `spec.md`/`plan.md`/`tasks.md` if Spec Kit's artifacts
  ever drift from it.
- Never rename the models away from `gemma-4-26b-a4b-it` /
  `gemma-4-31b-it` — see `.claude/memory/decisions.md`.

## Project memory

@.claude/memory/session-state.md
@.claude/memory/decisions.md
@.claude/memory/architecture.md
@.claude/memory/gotchas.md
