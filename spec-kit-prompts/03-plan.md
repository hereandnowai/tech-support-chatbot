# Step 3 — Plan

Everything technical is already decided in the PRD, so this prompt hands
the model the answers and tells it to skip research.

## Paste this

```text
/speckit-plan Read prd.md and the spec in specs/. Architecture, layout, API, and dependencies are fixed in prd.md; do not research alternatives. Write research.md as a single line: "No open questions — all decisions are in prd.md."

Layout — exactly the tree in prd.md section 5.

Backend (backend/app/):
- config.py: Settings(BaseSettings) — google_api_key: str | None, model: str = "gemma-4-26b-a4b-it", log_level: str = "INFO", cors_origins: list[str] = ["http://localhost:5173"], kb_dir: Path; env_file ".env".
- logging.py: configure structured logging from settings; middleware that assigns/propagates X-Request-ID and logs method, path, status, duration_ms, request_id. Never log bodies.
- errors.py: ApiError(code, message, status) plus exception handlers that render the envelope {"error": {"code", "message", "request_id"}} for ApiError, RequestValidationError (422, code VALIDATION_ERROR), and unhandled exceptions (500, code INTERNAL_ERROR, no stack trace).
- schemas.py: Message(role: Literal["user","assistant"], content: str 1–4000); ChatRequest(history: list[Message] 1–50); ChatResponse(reply: str, source: str | None); TicketRequest(name 1–500, email: EmailStr, summary 1–500); TicketResponse(ticket_id, status: Literal["submitted"], created_at: datetime); HealthResponse(status, model, llm_configured: bool).
- retrieval.py: class Retriever(Protocol) with retrieve(query: str) -> tuple[str | None, str]; KeywordRetriever(kb_dir) loads kb/*.md at construction and scores by keyword overlap; returns (filename, text) or (None, "").
- llm.py: SYSTEM_PROMPT from prd.md section 9; class LLMClient(Protocol) with async generate(history, context) -> str; GeminiClient using google-genai client.aio with system_instruction, mapping role assistant→model; raises ApiError(429, RATE_LIMITED) on provider 429 and ApiError(503, LLM_NOT_CONFIGURED) when no key. Module-level factory that returns GeminiClient or raises the 503 at call time, so the app starts without a key.
- tickets.py: class TicketRepository(Protocol) with create(req) -> Ticket; InMemoryTicketRepository generating IT-2026- plus six digits with a uniqueness check; Ticket dataclass with created_at.
- routers/health.py, chat.py, tickets.py: thin — validate, call the protocol via FastAPI dependencies (Depends) that resolve to the release-1 implementations, return schemas. chat returns 400 code LAST_MESSAGE_NOT_USER when the history does not end with a user message.
- main.py: create_app() — logging middleware, CORS from settings, exception handlers, routers under /api, and if ../frontend/dist exists mount it at / with html=True after the routers.
- tests/: test_retrieval.py, test_chat.py (LLMClient overridden via dependency_overrides; happy path; 422; 400; 429 and 503 envelopes), test_tickets.py, test_health.py, test_errors.py (envelope shape, X-Request-ID present).
- pyproject.toml: dependencies fastapi, uvicorn[standard], google-genai, pydantic-settings, pydantic[email]; dev pytest, httpx, ruff; [tool.ruff] with line-length 100 and select E,F,I,B,UP; [tool.pytest.ini_options] asyncio_mode = "auto".

Frontend (frontend/src/):
- types.ts mirrors the backend schemas exactly, including ApiErrorBody for the envelope.
- api/client.ts: getHealth, postChat, postTicket — the only fetch calls; throws ApiError(status, code, message, requestId) parsed from the envelope; relative URLs only.
- hooks/useChat.ts: messages, status ("idle"|"sending"|"error"), error (code + message), send(text), retry(), reset(); optimistic user message; on failure keep the pending text; persist messages to sessionStorage under a versioned key and restore on mount.
- components (one folder each with .tsx, .module.css, .test.tsx where listed): Header (title, health dot from getHealth, New Chat), MessageList (role="log" aria-live="polite", auto-scroll), Message (bubble, "From: <source>", Copy), Composer (labelled textarea, Enter sends, Shift+Enter newline, disabled while sending), SuggestedPrompts (chips, only when empty), TicketDialog (native <dialog>, showModal, name/email/summary, submit via postTicket, confirmation with ticket ID), ErrorBanner (message by error code, Retry when applicable).
- styles/tokens.css: colour, spacing, radius, font tokens; light theme; WCAG AA contrast.
- tests: useChat.test.ts (send success, failure keeps pending text, retry, sessionStorage restore), client.test.ts (envelope parsing), TicketDialog.test.tsx, MessageList.test.tsx.
- vite.config.ts: server.proxy { "/api": "http://localhost:8000" }; test { environment: "jsdom", setupFiles }.
- eslint.config.js from the Vite react-ts template plus typescript-eslint recommended.

Repository root:
- .github/workflows/ci.yml: two jobs — backend (python 3.12, pip install -e backend[dev], ruff check, ruff format --check, pytest) and frontend (node 20, npm ci, eslint, tsc --noEmit, vitest run, vite build); on push and pull_request; a third job builds the Docker image on main.
- Dockerfile: multi-stage — node:20 builds frontend/dist; python:3.12-slim installs backend and copies dist; CMD uvicorn app.main:app --host 0.0.0.0 --port 8000.
- README.md: overview, configuration table, run modes, quality gates, container.

Follow the skills in .github/skills/ — react-frontend, fastapi, python-backend, gemini-api — for conventions.
```

## Check before moving on

- `plan.md` file list matches the prompt and `prd.md` §5. If it added a
  database, auth, a UI framework, or LangChain: `Remove it — not in prd.md.`
- `research.md` is one line.
- The three protocols (Retriever, LLMClient, TicketRepository) are present.
