---
name: fastapi
description: Build the Caramel AI FastAPI backend — app factory, routers under /api, Pydantic schemas, CORS for the Vite dev server, serving frontend/dist in production. Use when creating main.py, defining Pydantic request/response models, writing an async POST endpoint that calls an LLM, serving static/index.html from the same server, mounting StaticFiles, reading .env with python-dotenv, handling validation errors, or running uvicorn. Covers route ordering, CORS (and why you usually don't need it), lifespan, HTTPException, and the 422 error.
---

# FastAPI — one endpoint, one page, one port

## When to use

Writing or changing `main.py`: the `/api/chat` endpoint, serving the frontend,
config loading, error responses.

## Install and run

```bash
pip install -e ".[dev]"                # from backend/ — deps and dev tools from pyproject.toml
uvicorn main:app --reload --port 8000
```

`--reload` watches `.py` files only. Editing `.env` or `kb/*.md` does **not**
restart the server — restart it by hand or the change is invisible.

## Shape — app factory + routers

```python
# app/main.py
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from .routers import chat, health, tickets

DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"

def create_app() -> FastAPI:
    app = FastAPI(title="Caramel AI")
    app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins,
                       allow_methods=["GET", "POST"], allow_headers=["Content-Type"])
    app.include_router(health.router, prefix="/api")
    app.include_router(chat.router, prefix="/api")
    app.include_router(tickets.router, prefix="/api")
    if DIST.is_dir():                                   # production-style mode
        app.mount("/", StaticFiles(directory=DIST, html=True), name="frontend")
    return app

app = create_app()
```

```python
# app/routers/chat.py
from fastapi import APIRouter, Depends
from ..deps import get_llm, get_retriever
from ..errors import ApiError
from ..llm import LLMClient
from ..retrieval import Retriever
from ..schemas import ChatRequest, ChatResponse

router = APIRouter(tags=["chat"])

@router.post("/chat", response_model=ChatResponse)
async def chat(
    req: ChatRequest,
    retriever: Retriever = Depends(get_retriever),
    llm: LLMClient = Depends(get_llm),
) -> ChatResponse:
    if req.history[-1].role != "user":
        raise ApiError(400, "LAST_MESSAGE_NOT_USER", "The last message must be from the user.")
    source, context = retriever.retrieve(req.history[-1].content)
    reply = await llm.generate([m.model_dump() for m in req.history], context)
    return ChatResponse(reply=reply, source=source)
```

Pydantic models in `schemas.py` are the input validation — `Field(min_length=1,
max_length=4000)` on content, `min_length=1, max_length=50` on history,
`EmailStr` on tickets. Do not write manual validators.

## Error envelope and request IDs

```python
# app/errors.py
class ApiError(Exception):
    def __init__(self, status: int, code: str, message: str):
        self.status, self.code, self.message = status, code, message

def install_handlers(app: FastAPI) -> None:
    @app.exception_handler(ApiError)
    async def _api(request: Request, exc: ApiError):
        return envelope(request, exc.status, exc.code, exc.message)

    @app.exception_handler(RequestValidationError)
    async def _val(request: Request, exc: RequestValidationError):
        return envelope(request, 422, "VALIDATION_ERROR", "Request failed validation.")

    @app.exception_handler(Exception)
    async def _any(request: Request, exc: Exception):
        log.exception("unhandled", extra={"request_id": request.state.request_id})
        return envelope(request, 500, "INTERNAL_ERROR", "Something went wrong.")

def envelope(request: Request, status: int, code: str, message: str) -> JSONResponse:
    body = {"error": {"code": code, "message": message, "request_id": request.state.request_id}}
    return JSONResponse(body, status_code=status, headers={"X-Request-ID": request.state.request_id})
```

Request-ID middleware (in `logging.py`) sets `request.state.request_id`
from the incoming `X-Request-ID` or a new `uuid4`, and logs method, path,
status, and duration on the way out. Never log bodies.

Never raise `HTTPException` in routers — raise `ApiError` with a stable
`code`; the frontend switches on it.



Run from `backend/`: `uvicorn app.main:app --reload`.

## Route ordering

Include routers **before** `app.mount("/", ...)`. A mount at `/` with
`html=True` swallows every path declared after it, and the symptom is a 404 on
`/api/chat` with no useful error. In `create_app()` above the mount is last
and conditional on `dist/` existing — dev mode never mounts it.

## Async endpoints and blocking calls

`async def` endpoints run on one event loop. A synchronous SDK call inside one
blocks every other request until it returns. Either:

- use the SDK's async client (`client.aio.models.generate_content` for
  google-genai) — preferred, or
- declare the endpoint `def` instead of `async def` and let FastAPI run it in a
  threadpool.

Never mix: `async def` + blocking call is the worst of both.

## CORS

Needed in **dev only**, because the Vite dev server on `:5173` is a different
origin from FastAPI on `:8000`. The Vite proxy (`/api` → `:8000`) avoids the
browser ever seeing a cross-origin request, so the middleware is belt-and-
braces — keep it, driven by `settings.cors_origins`, for clients that bypass the proxy. In
production mode FastAPI serves `dist/` itself and CORS never triggers.

## Config and startup

Settings come from `app/config.py` (`pydantic-settings`, reads `backend/.env`).
Import `settings` from there; never `os.environ` in a router. Create the
`google-genai` client once at module level in `llm.py`, not per request.

## Common errors

| Symptom | Cause |
|---|---|
| `422 Unprocessable Entity` | JSON shape doesn't match `ChatRequest`. The response body says exactly which field. Read it before changing code. |
| `404` on `/api/chat` | Route declared after a `/` mount, or a typo in the fetch URL. |
| `405 Method Not Allowed` | Browser did `GET`; endpoint is `POST`. Usually a missing `method:` in `fetch`. |
| `500` with no detail | Exception inside the endpoint. Look at the uvicorn terminal, not the browser. |
| Page loads, fetch hangs | Blocking SDK call inside `async def`. |
| Edited `.env`, nothing changed | `--reload` ignores `.env`. Restart uvicorn. |

## Gotchas

- `http://localhost:8000/docs` is free interactive docs. Use it to test
  `/api/chat` before the frontend exists — it removes half the debugging.
- Return `ChatResponse`, not a dict. `response_model` then validates output too
  and the docs page shows the real schema.
- Don't log request bodies — they contain whatever the user typed.
- Tests: `from app.main import create_app`; `app.dependency_overrides[get_llm] =
  lambda: FakeLLM()` so no test touches the network; assert the envelope shape
  and `X-Request-ID` on error paths.
- Run `pytest` from `backend/` so `.env` and relative imports resolve.
