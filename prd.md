# PRD — Caramel AI IT Support Assistant

**Classroom build target: 2 hours.** A 60-minute cut is marked below.
The full-detail original is kept at `prd-original.md`.

---

## 1. What we are building

A chatbot that helps someone with a common IT problem — Wi-Fi, password,
VPN, printer — by answering from a small local knowledge base, and hands
them a mock ticket number when it can't help.

**Stack:** FastAPI (Python) serving one HTML page. No React. No build step.
No database. One terminal, one port.

**Why no React:** the demo looks identical, and it removes `npm install`,
`node_modules`, a second dev server, and every CORS error. That single
decision is what makes this a two-hour build instead of a four-hour one.

---

## 2. The whole app is six files

```text
tech-support-chatbot/
├── main.py             # FastAPI: one endpoint + serves the page   (~80 lines)
├── static/index.html   # chat UI, vanilla JS + fetch              (~120 lines)
├── kb/
│   ├── wifi.md
│   ├── password.md
│   ├── vpn.md
│   └── printer.md
├── .env                # GOOGLE_API_KEY=...
└── requirements.txt    # fastapi, uvicorn, google-genai, python-dotenv
```

If a learner has more than these files, they have gone off-script.

---

## 3. Scope

### Hour 1 — core (this alone is a working demo)

| # | Requirement |
|---|---|
| R1 | Chat page: message list, text input, send button |
| R2 | `POST /api/chat` takes the full message history, returns the AI reply |
| R3 | Backend calls the Google AI model with a system prompt + history |
| R4 | Keyword retrieval: score each `kb/*.md` file against the user's message, paste the best one into the prompt |
| R5 | Memory: the browser keeps the history array and sends it every turn — the backend stores nothing |

### Hour 2 — polish (each item is independent; drop any of them freely)

| # | Requirement |
|---|---|
| R6 | Suggested prompt chips ("My Wi-Fi isn't working", "I forgot my password") |
| R7 | Typing indicator while waiting |
| R8 | New Chat button — clears the JS array, nothing else |
| R9 | Copy button on each AI reply |
| R10 | "Talk to a Human" button — shows a mock ticket ID and confirmation card |

**Cut list — deliberately not in this build:** vector DB, embeddings, semantic
search, any database, login, real ticketing, image/voice input, deployment,
responsive/mobile layout, `/api/new-chat`, `/api/ticket`, server-side sessions.

---

## 4. Retrieval (R4) — this is the teaching moment

Keep it dumb on purpose:

```text
user message → lowercase, split into words
             → for each kb/*.md, count how many of those words appear
             → take the highest-scoring file (skip if score is 0)
             → paste its full text into the prompt as CONTEXT
```

Twelve lines of Python, no libraries. Say out loud in class: *this is RAG.*
Everything else — embeddings, Pinecone, cosine similarity — is a faster way to
do these same twelve lines over a million documents.

Each `kb/*.md` file: a title, then 5–8 numbered troubleshooting steps. Keep each
under 40 lines so the whole file fits the prompt without chunking.

---

## 5. Memory (R5) — the simplification that removes two endpoints

The frontend owns the conversation:

```js
let history = [];                                  // {role, content}
history.push({role: "user", content: text});
const r = await fetch("/api/chat", {
  method: "POST",
  headers: {"Content-Type": "application/json"},
  body: JSON.stringify({history})
});
history.push({role: "assistant", content: (await r.json()).reply});
```

The backend is stateless. No session IDs, no session dictionary, no cleanup.
**New Chat becomes `history = []`** — which is why R8 costs one line instead of
an endpoint.

---

## 6. The one endpoint

```text
POST /api/chat
  in : { "history": [ {"role":"user","content":"my wifi is down"} ] }
  out: { "reply": "Let's fix that. Are you on Windows or macOS?" }
GET  /            → static/index.html
```

That is the entire API surface.

---

## 7. Escalation (R10) — frontend only

No conversational form-filling. The LLM collecting a name and email over
several turns is the least reliable thing in the original PRD and the first
thing to break in front of a client.

Instead: **"Talk to a Human"** button → small form (name, email) → on submit,
JavaScript generates `IT-2026-` + six random digits and renders:

> **Support request submitted — Ticket IT-2026-004182**
> A human agent will contact you within 24 hours.

Zero backend work. Never fails live. The PRD already called the ticket mock.

---

## 8. AI model

**`gemma-4-26b-a4b-it`** — Gemma 4 26B A4B IT, Google DeepMind's open-weight
Mixture-of-Experts model (released 2 April 2026, Apache 2.0). 25.2B total
parameters but only ~3.8B active per token, so it replies at roughly the speed
of a 4B dense model. Available on the Google AI Studio free tier.

```python
MODEL = "gemma-4-26b-a4b-it"
```

**Why the MoE model leads:** in a live class, response latency is the thing the
room actually feels. A reply that lands in two seconds keeps twenty people
engaged; one that takes six loses them. On "my Wi-Fi is down" the quality gap
against the larger dense model will not be visible.

| | String | Why |
|---|---|---|
| Primary | `gemma-4-26b-a4b-it` | MoE, ~3.8B active per token — fastest replies |
| Fallback | `gemma-4-31b-it` | 30.7B dense — slower, marginally stronger answers |

Both are in the Google AI Studio model picker, so the swap is a one-word edit.
Put the fallback string on a slide rather than making learners hunt for it.

**On rate limits:** the free-tier quota is per API key, not per model — swapping
models will *not* clear a 429. If twenty learners share one key you will hit the
limit within minutes. Have each learner generate their own key during the
0:00–0:10 setup block.

Rules that stay: key lives in `.env`, `.env` is gitignored, the key never
reaches the browser, all model calls happen in `main.py`.

**Recovery path if the API is down or keys aren't ready:** have `main.py` return
a canned reply when `GOOGLE_API_KEY` is missing. The UI, retrieval and ticket
flow all still demo.

---

## 9. System prompt

```text
You are Caramel AI, a friendly first-level IT support assistant.
Use the CONTEXT below as your source of truth for troubleshooting steps.
Ask at most one clarifying question before giving steps.
Give short, numbered, non-technical instructions.
If the CONTEXT does not cover the problem, say so plainly and suggest
the user click "Talk to a Human".

CONTEXT:
{retrieved_document}
```

Six lines. Tune in class — that is a good live exercise once the app runs.

---

## 10. Demo script

1. "My laptop can't connect to Wi-Fi."
2. Caramel asks: Windows or macOS?
3. "Windows 11."
4. Caramel returns the numbered steps from `kb/wifi.md`.
5. "None of that worked."
6. Caramel says it can't resolve it, points at the button.
7. Click **Talk to a Human** → name + email → **Ticket IT-2026-004182**.

One scenario, ninety seconds, shows chat, memory, retrieval, and escalation.

---

## 11. Suggested class timing (2 hours)

| Time | Segment |
|---|---|
| 0:00–0:10 | venv, `pip install`, API key in `.env`, first call to `gemma-4-26b-a4b-it` returns |
| 0:10–0:30 | `main.py` — FastAPI app, `/api/chat`, model call (R2, R3) |
| 0:30–0:45 | `kb/*.md` + keyword retrieval (R4) |
| 0:45–1:10 | `static/index.html` — chat UI and fetch loop (R1, R5) |
| 1:10–1:25 | Run it end to end. Debug. Everyone gets a reply on screen. |
| 1:25–1:50 | Hour-2 polish: chips, typing indicator, New Chat, Copy, ticket |
| 1:50–2:00 | Full demo run |

**For a 60-minute class:** do 0:00–1:10 only, with two KB files instead of four.
That is R1–R5, and it is still a complete, demonstrable chatbot.

---

## 12. Definition of done

- [ ] `uvicorn main:app --reload` starts, `http://localhost:8000` shows the chat page
- [ ] Sending a message returns an AI reply
- [ ] Follow-up messages show the AI remembered the earlier turns
- [ ] A Wi-Fi question visibly produces steps from `kb/wifi.md`
- [ ] Talk to a Human produces a ticket ID and confirmation
- [ ] `.env` is gitignored and no key appears in the page source
