# Caramel AI — IT Support Assistant

**Product requirements document**
Version 1.1 · 7 September 2026 · Status: approved for build

---

## 1. Overview

Caramel AI is a conversational IT support assistant for the general public.
A user describes a problem — Wi-Fi, password, VPN, printer — and the
assistant asks a clarifying question where needed, answers with numbered
troubleshooting steps grounded in a curated knowledge base, and raises a
support ticket when the problem is outside what it can resolve.

Release 1 is deliberately small in scope and complete in engineering: a
React + TypeScript web application, a FastAPI service calling Gemma 4
through the Google AI Studio API, a test suite on both sides, linting and
type checks, continuous integration, and a container image as the
deployable artifact. Later releases add capability — semantic retrieval,
persistent tickets, authentication, streaming — behind interfaces this
release defines.

## 2. Goals and success measures

| Goal | Measure |
|---|---|
| Resolve common first-line IT issues without a human agent | Acceptance walkthrough (§12) passes for all four knowledge-base topics |
| Every answer is grounded and attributable | `source` returned on every reply that used the knowledge base and shown in the UI |
| Clean hand-off when the assistant cannot help | Ticket created through the API with name, email, summary; ID shown to the user |
| Production-quality foundation | CI green: backend tests, frontend tests, lint, type check, build; container image builds and runs the application |

## 3. Users and use cases

Members of the public with no account. Typical entry points: "My Wi-Fi
isn't working", "I forgot my password", "VPN won't connect", "Printer is
offline". Users may paste error messages verbatim and expect plain-language
steps.

## 4. Scope of this release

**In scope:** text chat; clarifying questions; grounded troubleshooting;
source attribution; conversation retained for the browser session; ticket
creation; health reporting; error handling and retry; accessibility;
development and production run modes; CI; container image.

**Out of scope (see §13 for the roadmap):** user accounts and
authentication; persistent ticket storage; integration with an external
ticketing system; semantic or vector retrieval; image or voice input;
internationalisation; analytics; administrative interface; multi-tenant or
per-client rate limiting; cloud deployment specifics.

## 5. Architecture

```text
Browser — React + TypeScript (Vite)
   │  JSON over HTTP, /api/*
   ▼
FastAPI service
   ├─ retrieval   Retriever interface → KeywordRetriever over kb/*.md
   ├─ llm         LLMClient interface → GeminiClient (google-genai)
   ├─ tickets     TicketRepository interface → InMemoryTicketRepository
   └─ api         routers, validation, error envelope, request IDs
   │
   ▼
Gemma 4 (gemma-4-26b-a4b-it) via Google AI Studio API
```

### Design principles

- **Stateless API.** No server-side conversation state. The client sends the
  full message history with every request.
- **Client-owned conversation.** The browser holds the conversation and
  persists it in `sessionStorage`, so a page refresh does not lose it and
  closing the tab does.
- **Interfaces at the seams.** Retrieval, LLM access, and ticket storage are
  each behind a small interface with one implementation in this release.
  Replacing keyword retrieval with embeddings, or in-memory tickets with a
  database, is a new implementation, not a rewrite.
- **Typed at every boundary.** Pydantic models on the API; TypeScript types
  in the client that mirror them.
- **Cohesion over size.** Modules have a single responsibility and are split
  when they acquire more than one reason to change.

### Repository layout

```text
tech-support-chatbot/
├── backend/
│   ├── app/
│   │   ├── main.py               create_app(): middleware, routers, static serving
│   │   ├── config.py             Settings (pydantic-settings, .env)
│   │   ├── logging.py            structured logging, request-ID middleware
│   │   ├── errors.py             error envelope + exception handlers
│   │   ├── schemas.py            request/response models
│   │   ├── retrieval.py          Retriever protocol, KeywordRetriever
│   │   ├── llm.py                LLMClient protocol, GeminiClient, system prompt
│   │   ├── tickets.py            TicketRepository protocol, InMemoryTicketRepository
│   │   └── routers/
│   │       ├── health.py         GET  /api/health
│   │       ├── chat.py           POST /api/chat
│   │       └── tickets.py        POST /api/tickets
│   ├── kb/                       wifi.md  password.md  vpn.md  printer.md
│   ├── tests/                    pytest + httpx; LLM mocked
│   ├── pyproject.toml            dependencies, ruff, pytest config
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── main.tsx  App.tsx
│   │   ├── types.ts              mirrors backend schemas
│   │   ├── api/client.ts         typed fetch layer; ApiError
│   │   ├── hooks/useChat.ts      conversation state, send/retry/reset, sessionStorage
│   │   ├── components/           Header, MessageList, Message, Composer,
│   │   │                         SuggestedPrompts, TicketDialog, ErrorBanner
│   │   └── styles/               CSS modules per component + tokens.css
│   ├── src/**/*.test.tsx         Vitest + Testing Library
│   ├── vite.config.ts            dev proxy /api → :8000; vitest config
│   ├── package.json  tsconfig.json  eslint.config.js
├── .github/workflows/ci.yml      backend + frontend checks on push and PR
├── Dockerfile                    multi-stage: build frontend, serve from backend
└── README.md                     run modes, configuration, contributing
```

## 6. Functional requirements

### Conversation

| ID | Requirement |
|---|---|
| FR-1 | The user can send a text message and receive a reply. Enter sends; Shift+Enter inserts a newline. The composer is disabled while a request is in flight and a typing indicator is shown. |
| FR-2 | The assistant asks at most one clarifying question before giving steps, and gives short, numbered, non-technical instructions. |
| FR-3 | The assistant retains context within the conversation: the full history is sent with each request. |
| FR-4 | The conversation is persisted in `sessionStorage` and restored on page refresh. New Chat clears it. |
| FR-5 | Suggested prompts are shown when the conversation is empty. Each assistant message has a Copy action. |

### Retrieval and grounding

| ID | Requirement |
|---|---|
| FR-6 | For each request the service selects the best-matching knowledge-base document by keyword overlap with the latest user message and supplies its content to the model as context. |
| FR-7 | The reply includes `source` — the document used, or `null` — and the UI shows it beneath the reply. |
| FR-8 | When no document matches, the assistant says so and suggests Talk to a Human. |

### Escalation

| ID | Requirement |
|---|---|
| FR-9 | Talk to a Human opens a dialog with name, email, and a summary pre-filled from the latest user message. |
| FR-10 | Submitting creates a ticket via `POST /api/tickets`; the UI shows a confirmation with the ticket ID (`IT-2026-NNNNNN`). |
| FR-11 | Tickets are stored through `TicketRepository`. Release 1 ships an in-memory implementation; data does not survive a restart, and the API documents this. |

### Health and failure handling

| ID | Requirement |
|---|---|
| FR-12 | `GET /api/health` reports service status, the configured model, and whether the LLM is configured. The header shows a status indicator driven by it. |
| FR-13 | If the LLM is not configured, `POST /api/chat` returns `503 LLM_NOT_CONFIGURED`; the UI shows a clear message. The application otherwise runs normally. |
| FR-14 | If the model provider rate-limits (HTTP 429), the service returns `429 RATE_LIMITED` with a retry-after hint; the UI offers Retry. |
| FR-15 | Any failed request shows an inline error with Retry. The user's message is preserved and resent on retry. |

### Accessibility

| ID | Requirement |
|---|---|
| FR-16 | The message list is an `aria-live="polite"` region; all controls are labelled and keyboard-operable; the ticket dialog uses native `<dialog>` semantics (focus trap, Escape to close); colour contrast meets WCAG AA. |

### Stretch

| ID | Requirement |
|---|---|
| S-1 | Stream replies over Server-Sent Events (`POST /api/chat/stream`) and render progressively. Optional in this release. |

## 7. API

```text
GET  /api/health
     200 { "status": "ok", "model": "gemma-4-26b-a4b-it", "llm_configured": true }

POST /api/chat
     body { "history": [ { "role": "user"|"assistant", "content": "..." } ] }
     200  { "reply": "...", "source": "wifi.md" | null }
     422  validation error       429 RATE_LIMITED        503 LLM_NOT_CONFIGURED

POST /api/tickets
     body { "name": "...", "email": "...", "summary": "..." }
     201  { "ticket_id": "IT-2026-004182", "status": "submitted", "created_at": "…" }
     422  validation error

GET  /                            built frontend (production mode)
```

**Validation.** `content` 1–4000 characters; `history` 1–50 messages, last
role `user`; `email` RFC-5322 valid; `name` and `summary` 1–500 characters.

**Error envelope.** All non-2xx responses use
`{ "error": { "code": "RATE_LIMITED", "message": "…", "request_id": "…" } }`.
`code` is a stable string; `message` is safe to show to users.

**Request IDs.** Every response carries `X-Request-ID`; the service logs it
with each request.

**Versioning.** Paths are unversioned in release 1; `/api/v1` is introduced
when the first breaking change is planned (§13).

## 8. Data

| Entity | Fields | Storage |
|---|---|---|
| Message | `role`, `content` | Client only (`sessionStorage`) |
| Ticket | `ticket_id`, `name`, `email`, `summary`, `created_at` | `TicketRepository` — in-memory in release 1 |
| Knowledge-base document | filename, markdown text | `backend/kb/*.md`, read at start-up |

**Personal data.** Name and email are collected only on ticket submission,
held in memory, and never written to logs. Request logs record method, path,
status, latency, and request ID — not bodies.

## 9. Model and prompt

| | Model ID | Rationale |
|---|---|---|
| Primary | `gemma-4-26b-a4b-it` | Mixture-of-experts, ~4B active parameters per token — lowest latency at comparable quality |
| Fallback | `gemma-4-31b-it` | Dense 30.7B — marginally stronger, higher latency |

Both are available on the Google AI Studio API. The model is configuration
(`MODEL`), not code. Free-tier quota is enforced per API key.

```text
You are Caramel AI, a friendly first-level IT support assistant.
Use the CONTEXT below as your source of truth for troubleshooting steps.
Ask at most one clarifying question before giving steps.
Give short, numbered, non-technical instructions.
If the CONTEXT does not cover the problem, say so plainly and suggest
the user click "Talk to a Human".

CONTEXT:
{context}
```

## 10. Non-functional requirements

**Security.** The API key is read from `backend/.env` by `config.py` and
never reaches the client; `VITE_*` variables carry no secrets. Input is
validated at the API boundary. CORS allows the development origin only.
`.env` is git-ignored; `.env.example` documents every variable.

**Reliability.** The service starts and serves health, tickets, and a clear
error for chat when the LLM is unconfigured. Provider errors map to typed
error codes; nothing leaks a stack trace to the client.

**Performance.** Typing indicator within 100 ms of send; first reply from
the primary model within a few seconds under normal provider latency.

**Observability.** Structured logs with request ID, method, path, status,
and duration; health endpoint suitable for a load-balancer check.

**Accessibility.** WCAG 2.1 AA for the chat screen and dialog.

**Maintainability.** Single-responsibility modules; interfaces at the seams
(§5); typed boundaries; no dead code; README kept current.

**Quality gates.** All must pass locally and in CI before merge:

| Backend | Frontend |
|---|---|
| `pytest` — retrieval, chat (LLM mocked), tickets, health, error envelope | `vitest` — `useChat`, `api/client`, `TicketDialog`, `MessageList` |
| `ruff check` and `ruff format --check` | `eslint` and `tsc --noEmit` |
| | `vite build` |

**Dependencies.** Backend: fastapi, uvicorn, google-genai, pydantic-settings,
pydantic[email]; dev: pytest, httpx, ruff. Frontend: react, react-dom,
typescript, vite; dev: vitest, @testing-library/react, eslint. Styling uses
CSS modules with design tokens — no additional UI framework is required for
this release. Any new dependency is recorded with its reason in `plan.md`.

## 11. Build, run, and deliver

```bash
# development — hot reload, two processes
cd backend  && uvicorn app.main:app --reload         # :8000
cd frontend && npm run dev                           # :5173, proxies /api → :8000

# production — single process
cd frontend && npm run build                         # → frontend/dist
cd backend  && uvicorn app.main:app                  # serves dist at /

# container — the deployable artifact
docker build -t caramel-ai .
docker run --env-file backend/.env -p 8000:8000 caramel-ai
```

**Configuration** (`backend/.env`): `GOOGLE_API_KEY`, `MODEL`
(default `gemma-4-26b-a4b-it`), `LOG_LEVEL` (default `INFO`),
`CORS_ORIGINS` (default `http://localhost:5173`).

**CI** (`.github/workflows/ci.yml`): on push and pull request — backend
job (ruff, pytest) and frontend job (eslint, tsc, vitest, build). Both must
pass; the container build runs on `main`.

## 12. Acceptance walkthrough

1. User: "My laptop can't connect to Wi-Fi."
2. Assistant asks whether the device is Windows or macOS.
3. User: "Windows 11."
4. Assistant returns numbered steps; "From: wifi.md" appears beneath the reply.
5. User refreshes the page; the conversation is intact.
6. User: "None of that worked."
7. Assistant states it cannot resolve the issue and points to Talk to a Human.
8. User opens Talk to a Human — name, email, summary pre-filled — submits, and sees the ticket ID.
9. Backend is stopped; the next send shows an error with Retry. Backend is started; Retry succeeds.
10. Health indicator is green; CI is green; the container image runs the walkthrough.

Passes in development mode, production mode, and the container.

## 13. Roadmap

| Release | Capability | Enabled by |
|---|---|---|
| 1.1 | Streaming replies (S-1) | SSE endpoint; progressive rendering |
| 2 | Persistent tickets | `TicketRepository` → PostgreSQL implementation; migrations |
| 2 | Semantic retrieval | `Retriever` → embedding implementation; larger knowledge base |
| 2 | API versioning `/api/v1` | Introduced with the first breaking change |
| 3 | Authentication, user history | Identity provider; conversation persistence |
| 3 | External ticketing integration | `TicketRepository` adapter to the vendor API |
| 3 | Image input | Multimodal model call |

## 14. Definition of done

- [ ] All FR-1 to FR-16 implemented and covered by tests
- [ ] `pytest`, `ruff`, `vitest`, `eslint`, `tsc`, and `vite build` pass locally and in CI
- [ ] Acceptance walkthrough (§12) passes in development, production, and container modes
- [ ] `docker build` succeeds; the image serves the application on port 8000
- [ ] README documents configuration, run modes, and quality gates
- [ ] No secret or personal data in logs, the client bundle, or version control
