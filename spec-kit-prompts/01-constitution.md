# Step 1 — Constitution

Sets the rules every later stage must obey. Keep it short: a smaller model
follows six one-line principles far better than twenty paragraphs.

## Paste this

```text
/speckit-constitution Create the constitution for Caramel AI, a small IT-support chatbot built live in a two-hour training class. Read #file:prd.md first. Use exactly these six principles, one short paragraph each, no others:

1. Simplicity first. Prefer the version a learner can read top to bottom on one screen. No abstraction with a single caller. No class unless it holds state.
2. Stateless backend. The browser sends the full message history on every request. No sessions, no session IDs, no database, no vector store.
3. Secrets stay server-side. The Google API key is read from .env by the backend only. It never appears in HTML, JavaScript, logs, or commits.
4. Every task ships with a test. Each implementation task in tasks.md has a pytest test that proves it. Tests run after every task; a red test blocks the next task.
5. Fixed stack, no additions. Python 3.11+, FastAPI, google-genai, python-dotenv, pytest, one static HTML page. Models: gemma-4-26b-a4b-it primary, gemma-4-31b-it fallback. Adding any other dependency or model requires changing prd.md first.
6. Scope is prd.md. Anything not listed there is out of scope, including everything under its "Cut list." Do not add features to be helpful.

Set the version to 1.0.0 and today's date. Governance section: two sentences — the PRD wins over the constitution when they conflict, and either changes only by editing the file, not in chat.
```

## What you'll see

`.specify/memory/constitution.md` written with six principles. The chat may
report a "Sync Impact Report" — read it, then ignore it; there's nothing to
sync yet.

## Check before moving on

- Open the file. Six principles, each a short paragraph. If it wrote more,
  reply: `Remove every principle except the six I listed.`
- Version reads `1.0.0`.

## If it goes wrong

If the command isn't recognised, Spec Kit isn't initialised — see `README.md`.
If it asks you questions instead of writing, reply: `Use the six principles
exactly as given. No questions. Write the file.`
