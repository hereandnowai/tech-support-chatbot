# Step 3 — Plan

The technical plan. Everything here is already decided in the PRD, so the
prompt hands the model the answers and tells it to skip research.

## Paste this

```text
/speckit-plan Read #file:prd.md and the spec in specs/. The tech stack is fixed; do not research alternatives. Write research.md as a single line: "No open questions — all decisions are in prd.md."

Stack:
- Python 3.11+, FastAPI, uvicorn, google-genai, python-dotenv, pytest. Nothing else.
- One static HTML page with vanilla JavaScript, served by FastAPI. No React, no build step, no npm.
- Model gemma-4-26b-a4b-it through the Google AI Studio API. Fallback gemma-4-31b-it. API key from GOOGLE_API_KEY in .env.

Files — exactly these, no others:
main.py                 FastAPI app, /api/chat endpoint, retrieval, prompt building, model call
static/index.html       chat UI: message list, input, send, chips, typing indicator, New Chat, Copy, Talk to a Human
kb/wifi.md kb/password.md kb/vpn.md kb/printer.md    5–8 numbered troubleshooting steps each
tests/test_retrieval.py tests/test_chat.py            pytest
.env.example  .gitignore  requirements.txt

API — one endpoint:
POST /api/chat   request {"history":[{"role":"user"|"assistant","content":"..."}]}   response {"reply":"..."}
GET  /           returns static/index.html

Retrieval: lowercase the last user message, split into words, count how many appear in each kb/*.md, return the text of the highest-scoring file (empty string if all score zero). No libraries.

Prompt: a module-level SYSTEM_PROMPT constant with a {context} placeholder, filled with the retrieved text. The persona and rules are in prd.md section 9 — copy them exactly.

Model call: google-genai async client (client.aio.models.generate_content) with system_instruction. Map role "assistant" to "model" when converting history. On a 429 return a friendly "try again in a moment" reply instead of raising. If GOOGLE_API_KEY is missing, return a canned reply so the UI still works.

Testing: tests/test_retrieval.py tests the scoring function with real kb files. tests/test_chat.py uses FastAPI's TestClient with the model call monkeypatched to return a fixed string, and checks the request/response shape, the role validation, and the 422 on bad input.

Follow the skills in .github/skills/ — gemini-api, fastapi, python-backend — for code conventions. Keep main.py under 150 lines.
```

## What you'll see

`plan.md`, `research.md`, and usually `data-model.md`, `contracts/`, and
`quickstart.md` inside the spec folder. The model may run a
"constitution check" — it should pass.

## Check before moving on

- Open `plan.md`. The file list matches the prompt. If it added
  `services/`, `models/`, or a `routers/` folder, reply: `Collapse to the
  exact file list in the plan prompt. One main.py.`
- `research.md` is one line.
- No mention of LangChain, React, or a database.

## If it goes wrong

If it tries to "research" the model or the stack, reply: `Stop researching.
The stack is fixed. Write the plan from the prompt as given.`
