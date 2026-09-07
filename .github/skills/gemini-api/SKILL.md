---
name: gemini-api
description: Call Gemma 4 and Gemini models through the Google Gemini API using the google-genai Python SDK. Use when writing code that sends a prompt to gemma-4-26b-a4b-it or gemma-4-31b-it, builds a system prompt, converts a chat history into API contents, handles 429 rate limits, or wires an LLM call into a FastAPI endpoint. Covers client setup, GOOGLE_API_KEY, GenerateContentConfig, multi-turn contents, async calls, and error handling.
---

# Gemini API (google-genai) — calling Gemma 4

## When to use

Any time code needs a reply from `gemma-4-26b-a4b-it` or `gemma-4-31b-it`.
Both are served on the Google AI Studio free tier through the same Gemini API.

## Install and setup

```bash
pip install google-genai pydantic-settings
```

```python
# backend/app/llm.py
from google import genai
from google.genai import types
from .config import settings            # google_api_key, model — from backend/.env

client = genai.Client(api_key=settings.google_api_key) if settings.google_api_key else None
```

Pass `api_key=` explicitly from `settings`. The SDK also auto-reads
`GEMINI_API_KEY` / `GOOGLE_API_KEY` from the environment, and the precedence
between them is a source of "works on my machine" bugs. One source of truth:
`config.py`.

When `client is None` (no key), `GeminiClient.generate` raises
`ApiError(503, "LLM_NOT_CONFIGURED", ...)`. The app still starts, health
reports `llm_configured: false`, and the UI shows a clear message.

## Single call with a system prompt

```python
response = client.models.generate_content(
    model=settings.model,                       # "gemma-4-26b-a4b-it"
    contents="My Wi-Fi is not working",
    config=types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT,
        temperature=0.3,
        max_output_tokens=800,
    ),
)
reply = response.text
```

Gemma 4 on the Gemini API honours `system_instruction`. Put the retrieved
knowledge-base text inside the system prompt, not in the user turn.

## Multi-turn from a `{role, content}` history

The browser sends `[{"role": "user"|"assistant", "content": "..."}]`. The API
wants `types.Content` objects, and **the assistant role is called `"model"`**.
Sending `"assistant"` is a 400, and the error message does not say why.

```python
ROLE = {"user": "user", "assistant": "model"}

def to_contents(history: list[dict]) -> list[types.Content]:
    return [
        types.Content(
            role=ROLE[m["role"]],
            parts=[types.Part.from_text(text=m["content"])],
        )
        for m in history
    ]

response = client.models.generate_content(
    model=settings.model,
    contents=to_contents(history),
    config=types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT),
)
```

`types.Part.from_text(text=...)` — the keyword is required; the positional form
is deprecated and warns on every call.

The last item in `contents` must be a `user` turn. If the history ends with an
assistant message the model has nothing to answer and returns junk.

## Async, for FastAPI endpoints

FastAPI endpoints are `async def`. A blocking `client.models.generate_content`
inside one stalls every other request for the duration of the model call. Use
the async client instead:

```python
response = await client.aio.models.generate_content(
    model=settings.model,
    contents=to_contents(history),
    config=types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT),
)
```

Same arguments, same response shape. `client.aio` is the only change.

## Error handling

```python
from google.genai import errors

try:
    response = await client.aio.models.generate_content(...)
    reply = response.text
except errors.APIError as e:
    if e.code == 429:
        raise ApiError(429, "RATE_LIMITED", "The assistant is busy. Please try again in a moment.")
    raise ApiError(502, "LLM_PROVIDER_ERROR", "The assistant could not respond.")
```

- **429** — free-tier quota is per API key, roughly 15 requests/minute. In a
  shared-key setup this fires within minutes. Each developer uses their own
  key. Switching models does *not* reset the quota.
- **400 with "role"** — you sent `"assistant"` instead of `"model"`.
- **404 model not found** — check the exact string. It is `gemma-4-26b-a4b-it`,
  lowercase, with hyphens.
- **`response.text` is `None`** — the reply was blocked by a safety filter or
  hit `max_output_tokens` mid-sentence. Check `response.candidates[0].finish_reason`.

## `client.chats` — know it exists, don't use it here

```python
chat = client.chats.create(model=settings.model, config=...)
chat.send_message("first")
chat.send_message("follow-up")        # SDK keeps the history for you
```

Convenient in a notebook, wrong for a stateless backend: the history lives in
the `chat` object on the server, which means session tracking. The PRD wants the
browser to own the history. Use `generate_content` with `to_contents()`.

## Gotchas

- `temperature=0.3` is a good default for support answers; `1.0` (the SDK
  default) makes the bot chatty and inconsistent between demos.
- Never `print(os.environ["GOOGLE_API_KEY"])` to "check it loaded." Print
  `bool(os.environ.get("GOOGLE_API_KEY"))` instead.
- If the key is missing, raise the 503 at call time, not at import — the
  service must start without a key. `pydantic-settings` reads `.env` from the
  current directory, so run from `backend/`.
