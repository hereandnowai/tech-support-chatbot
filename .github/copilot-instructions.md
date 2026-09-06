# Caramel AI — Copilot instructions

This repo builds **Caramel AI**, a small IT-support chatbot, live in a two-hour
training class. Read `prd.md` before writing any code — it is the source of
truth for scope, stack, and what is deliberately left out.

## Spec Kit

The build is driven by Spec Kit. Stage prompts live in `spec-kit-prompts/`
(paste in order). Artifacts land in `specs/<feature>/`; principles in
`.specify/memory/constitution.md`. When `spec.md`, `plan.md`, or `tasks.md`
disagree with `prd.md`, the PRD wins — say so and follow the PRD.

## Hard rules

- The Google API key lives in `.env`, is read server-side, and never reaches the
  browser. Never paste a key into code, HTML, or a commit.
- Models: `gemma-4-26b-a4b-it` (primary), `gemma-4-31b-it` (fallback). Do not
  substitute other models.
- No database, no vector store, no embeddings, no auth. Retrieval is keyword
  scoring over `kb/*.md`. If you find yourself adding `pip install chromadb`,
  stop — that is a later phase.
- The backend is stateless: the browser sends the full message history on every
  turn. Do not add session storage or session IDs.
- One endpoint: `POST /api/chat`. Do not add more unless `prd.md` changes.

## Style

- This is classroom code. Prefer the version a learner can read top-to-bottom in
  one screen over the version that is more "correct."
- Small functions, plain names, no abstractions with one caller.
- Comments only where the *why* is non-obvious. No docstrings on 3-line functions.
- Pin nothing exotic in `requirements.txt`; every dependency must justify its
  install time on a corporate laptop.

## Skills in `.github/skills/`

| Skill | Load when |
|---|---|
| `gemini-api` | calling Gemma / Gemini through `google-genai` |
| `fastapi` | writing the backend endpoint or serving the page |
| `python-backend` | project layout, `.env`, venv, retrieval function |
| `react-frontend` | only if the PRD is changed from vanilla HTML to React |
| `langchain-langgraph` | only if the PRD is changed to use LangChain / LangGraph |

The last two are *not* in the current PRD. Use them when explicitly asked, not
by default.
