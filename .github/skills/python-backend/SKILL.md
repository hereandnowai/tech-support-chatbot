---
name: python-backend
description: Python conventions for the Caramel AI backend — pyproject with ruff and pytest config, pydantic-settings, the Retriever/LLMClient/TicketRepository protocols and Depends-based injection, KeywordRetriever, structured logging without PII, module layout. Use when setting up backend/, adding a module, choosing dependencies, or writing tests with dependency_overrides.
---

# Python backend — conventions

## When to use

Project setup, helper functions, dependency choices, "where does this go"
questions. For the HTTP layer load `fastapi`; for the model call load
`gemini-api`.

## Setup (first ten minutes of class)

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
cp .env.example .env               # then paste the key in
```

`backend/pyproject.toml` — runtime and dev groups; install with `pip install -e ".[dev]"`:

```toml
[project]
name = "caramel-ai-backend"
version = "1.0.0"
requires-python = ">=3.12"
dependencies = ["fastapi", "uvicorn[standard]", "google-genai", "pydantic-settings", "pydantic[email]"]

[project.optional-dependencies]
dev = ["pytest", "pytest-asyncio", "httpx", "ruff"]

[tool.ruff]
line-length = 100
[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP"]

[tool.pytest.ini_options]
asyncio_mode = "auto"
```

Pinning versions is right for production and wrong for a class: a pin that
was correct last month fails `pip install` today on someone's machine, and
that is fifteen minutes gone. Unpinned installs the current release, which is
what the docs describe.

`.gitignore` — must exist before the first commit:

```text
.venv/
.env
__pycache__/
```

`.env.example` is committed with a placeholder for every variable. `.env`
never is.

## Layout

```text
backend/
  app/
    __init__.py
    main.py        create_app(): middleware, CORS, handlers, routers, mount ../frontend/dist if present
    config.py      Settings(BaseSettings) — GOOGLE_API_KEY, MODEL, LOG_LEVEL, CORS_ORIGINS, KB_DIR
    logging.py     structured logging + X-Request-ID middleware
    errors.py      ApiError + handlers rendering the error envelope
    schemas.py     Pydantic models for every request/response
    retrieval.py   Retriever protocol, KeywordRetriever
    llm.py         LLMClient protocol, GeminiClient, SYSTEM_PROMPT
    tickets.py     TicketRepository protocol, InMemoryTicketRepository
    routers/       health.py chat.py tickets.py — thin, use Depends() for the protocols
  kb/*.md
  tests/           test_retrieval.py test_chat.py test_tickets.py test_health.py test_errors.py
  pyproject.toml   deps, [project.optional-dependencies] dev, [tool.ruff], [tool.pytest.ini_options]
  .env.example
```

One responsibility per module; split when a module gains a second reason
to change. Do not add `services/`, `repositories/`, or `core/` layers — the
protocols below already give each seam its own module.

Run from `backend/`:

```bash
uvicorn app.main:app --reload
pytest -q
```

## Config — `config.py`

```python
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    google_api_key: str | None = None
    model: str = "gemma-4-26b-a4b-it"
    kb_dir: Path = Path(__file__).resolve().parent.parent / "kb"

settings = Settings()
```

`google_api_key` is optional on purpose: with no key the app starts and
`GeminiClient.generate` raises `ApiError(503, "LLM_NOT_CONFIGURED")`, health
reports `llm_configured: false`, and the UI shows a clear message. Read
settings from this module; never `os.environ` elsewhere.

## Protocols at the seams

```python
from typing import Protocol

class Retriever(Protocol):
    def retrieve(self, query: str) -> tuple[str | None, str]: ...

class LLMClient(Protocol):
    async def generate(self, history: list[dict], context: str) -> str: ...

class TicketRepository(Protocol):
    def create(self, req: TicketRequest) -> Ticket: ...
```

Routers depend on the protocol through `Depends()`; tests swap the
implementation with `app.dependency_overrides[get_llm] = lambda: FakeLLM()`.
That is what makes the chat tests network-free and the release-2 swaps
(embeddings, PostgreSQL) one-file changes.

## Retrieval — `KeywordRetriever`

Keyword overlap is the release-1 implementation: four documents, all in
context. Keep it readable; the protocol is what matters.

```python
from pathlib import Path

def retrieve(query: str, kb_dir: Path) -> tuple[str | None, str]:
    """Return (filename, text) of the kb file sharing the most words with the query."""
    words = set(query.lower().split())
    best: tuple[str | None, str] = (None, "")
    best_score = 0
    for path in sorted(kb_dir.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        score = sum(1 for w in words if w in text.lower())
        if score > best_score:
            best, best_score = (path.name, text), score
    return best
```

Load `kb/*.md` once in `__init__` (the set is static for the process);
score on each call. No stemming or TF-IDF in release 1 — the roadmap swaps
the implementation for embeddings behind the same protocol.

## Prompt building

```python
SYSTEM_PROMPT = """You are Caramel AI, a friendly first-level IT support assistant.
Use the CONTEXT below as your source of truth for troubleshooting steps.
Ask at most one clarifying question before giving steps.
Give short, numbered, non-technical instructions.
If the CONTEXT does not cover the problem, say so plainly and suggest
the user click "Talk to a Human".

CONTEXT:
{context}"""

def build_system_prompt(history: list[dict]) -> str:
    return SYSTEM_PROMPT.format(context=retrieve(history[-1]["content"]))
```

Module-level constant, `.format(context=...)` at call time.

## Style

- Type hints on function signatures. Not on locals.
- `pathlib.Path`, never string concatenation for paths.
- `logging.getLogger(__name__)`; never `print`. Never log request bodies —
  tickets contain names and emails.
- Constants in `UPPER_CASE` at the top of the file, after imports.
- Classes for implementations of the protocols and for stateful things
  (the retriever's loaded documents, the ticket store); functions elsewhere.
- No `try/except Exception: pass`. Catch the specific error or let it raise so
  the terminal shows the traceback.

## Gotchas

- `pydantic-settings` reads `.env` relative to the **current working
  directory**, so run `uvicorn` and `pytest` from `backend/`, not the repo
  root. Symptom of getting this wrong: `503 LLM_NOT_CONFIGURED` with a key
  that is definitely set.
- `Path.read_text()` uses the platform default encoding. Add
  `encoding="utf-8"` if a KB file has curly quotes and someone is on Windows.
- Running `python app/main.py` does nothing for a FastAPI app. It's
  `uvicorn app.main:app --reload` from `backend/`.
