# Caramel AI — Copilot instructions

This repo builds **Caramel AI**, an IT-support assistant: React + TypeScript
frontend, FastAPI backend, Gemma 4 via the Google AI Studio API. Read
`prd.md` before writing any code — it is the source of truth for scope,
architecture, API, quality gates, and what is out of scope for this release.

## Spec Kit

The build is driven by Spec Kit. Stage prompts live in `spec-kit-prompts/`.
Artifacts land in `specs/<feature>/`; principles in
`.specify/memory/constitution.md`. When `spec.md`, `plan.md`, or `tasks.md`
disagree with `prd.md`, the PRD wins — say so and follow the PRD.

## Non-negotiables

- **Stack:** React + TypeScript (Vite) in `frontend/`, FastAPI in
  `backend/app/`. Dependencies are listed in `prd.md` §10; adding one
  requires a stated reason in `plan.md`.
- **Models:** `gemma-4-26b-a4b-it` (primary), `gemma-4-31b-it` (fallback),
  selected by the `MODEL` setting. Do not substitute other models.
- **Secrets and PII:** the API key is read from `backend/.env` by
  `config.py` and never reaches the client. Names and emails are never
  logged. Nothing secret in `VITE_*`.
- **Stateless API; client-owned conversation.** No server-side sessions.
- **Interfaces at the seams:** `Retriever`, `LLMClient`, `TicketRepository`
  are protocols with one implementation each in this release. Code against
  the protocol.
- **API surface is `prd.md` §7.** Error responses use the envelope defined
  there; every response carries `X-Request-ID`.
- **`api/client.ts` is the only module that calls `fetch`.**

## Engineering standards

- Single-responsibility modules; split when a module has more than one
  reason to change. Typed at every boundary: Pydantic on the API,
  TypeScript types mirroring it in `types.ts`.
- Backend: `async def` endpoints; the async `google-genai` client; routers
  in `app/routers/`; exceptions mapped to the error envelope in
  `errors.py`; structured logging with request IDs.
- Frontend: functional components and hooks; CSS modules with tokens in
  `styles/tokens.css`; native `<dialog>` for modals; no direct `fetch`
  outside `api/client.ts`.
- Tests accompany every change: pytest (LLM mocked) for the backend;
  Vitest + Testing Library for hooks, the API client, and components.
  `ruff`, `eslint`, and `tsc` must be clean. CI must be green.
- Comments explain *why*, not *what*. No dead code, no TODOs left behind.

## Skills in `.github/skills/`

| Skill | Load when |
|---|---|
| `react-frontend` | anything under `frontend/` |
| `fastapi` | routers, `main.py`, middleware, error handling, serving `dist/` |
| `python-backend` | `backend/` layout, config, protocols, retrieval, tests, ruff |
| `gemini-api` | `llm.py` — calling Gemma through `google-genai` |
| `langchain-langgraph` | not in this release — only if the PRD changes |
