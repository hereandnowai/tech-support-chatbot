---
name: fastapi
description: Build a small FastAPI backend that serves a static HTML page and exposes a JSON chat endpoint. Use when creating main.py, defining Pydantic request/response models, writing an async POST endpoint that calls an LLM, serving static/index.html from the same server, mounting StaticFiles, reading .env with python-dotenv, handling validation errors, or running uvicorn. Covers route ordering, CORS (and why you usually don't need it), lifespan, HTTPException, and the 422 error.
---

# FastAPI — one endpoint, one page, one port

## When to use

Writing or changing `main.py`: the `/api/chat` endpoint, serving the frontend,
config loading, error responses.

## Install and run

```bash
pip install fastapi "uvicorn[standard]" python-dotenv
uvicorn main:app --reload --port 8000
```

`--reload` watches `.py` files only. Editing `.env` or `kb/*.md` does **not**
restart the server — restart it by hand or the change is invisible.

## Minimal shape

```python
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

app = FastAPI(title="Caramel AI")
STATIC = Path(__file__).parent / "static"

class Message(BaseModel):
    role: str = Field(pattern="^(user|assistant)$")
    content: str = Field(min_length=1, max_length=4000)

class ChatRequest(BaseModel):
    history: list[Message] = Field(min_length=1, max_length=50)

class ChatResponse(BaseModel):
    reply: str

@app.post("/api/chat", response_model=ChatResponse)
async def chat(req: ChatRequest) -> ChatResponse:
    if req.history[-1].role != "user":
        raise HTTPException(400, "last message must be from the user")
    reply = await ask_model([m.model_dump() for m in req.history])
    return ChatResponse(reply=reply)

@app.get("/")
async def index():
    return FileResponse(STATIC / "index.html")

app.mount("/static", StaticFiles(directory=STATIC), name="static")
```

Pydantic does the input validation the PRD asks for. `max_length` on the
message and on the list is the whole "validate user input" requirement — do
not write a manual validator.

## Route ordering

Declare API routes **before** `app.mount(...)`. A mount at `/` with
`html=True` swallows every path declared after it, and the symptom is a 404 on
`/api/chat` with no useful error. Mounting at `/static` and serving `/` with
`FileResponse` avoids the trap entirely.

## Async endpoints and blocking calls

`async def` endpoints run on one event loop. A synchronous SDK call inside one
blocks every other request until it returns. Either:

- use the SDK's async client (`client.aio.models.generate_content` for
  google-genai) — preferred, or
- declare the endpoint `def` instead of `async def` and let FastAPI run it in a
  threadpool.

Never mix: `async def` + blocking call is the worst of both.

## CORS

Not needed when FastAPI serves the page itself — same origin, no preflight.
Only add it when the frontend runs on a different port (a Vite dev server on
`:5173`):

```python
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["POST"],
    allow_headers=["Content-Type"],
)
```

`allow_origins=["*"]` is fine for a classroom, but write the real origin so
learners see what the setting is for.

## Config and startup

```python
from dotenv import load_dotenv
load_dotenv()                    # top of main.py, before anything reads os.environ
```

Create the model client once at module level, not inside the endpoint. If it
needs teardown, use `lifespan`; for a single HTTP client it does not.

## Errors learners will hit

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
- One file is correct at this size. Split into `retrieval.py` / `llm.py` only
  when `main.py` passes ~150 lines.
