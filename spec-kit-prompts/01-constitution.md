# Step 1 — Constitution

Sets the rules every later stage must obey. Six one-line principles; a
smaller model follows these far better than twenty paragraphs.

## Paste this

```text
/speckit-constitution Create the constitution for Caramel AI, an IT-support assistant with a React + TypeScript frontend and a FastAPI backend. Read prd.md first. Use exactly these six principles, one short paragraph each, no others:

1. Cohesion and boundaries. Monorepo with frontend/ (React + TypeScript, Vite) and backend/ (FastAPI). Every module has a single responsibility and is split when it gains a second reason to change. Retrieval, LLM access, and ticket storage sit behind small protocols (Retriever, LLMClient, TicketRepository) with one implementation each in this release; code is written against the protocol.
2. Stateless API, client-owned conversation. The browser holds the conversation, persists it in sessionStorage, and sends the full history on every request. No server-side sessions. Tickets go through TicketRepository; release 1 ships the in-memory implementation.
3. Secrets and personal data. The Google API key is read from backend/.env by pydantic-settings and never reaches the client or the logs. Names and emails from tickets are never logged. Request logs carry method, path, status, duration, and request ID only.
4. Quality gates are the definition of done. Every task adds or updates tests: pytest with the LLM mocked on the backend, Vitest + Testing Library on the frontend. ruff, eslint, and tsc are clean. CI runs all of it and must be green. A failing gate blocks the next task.
5. Deliberate dependencies. The stack and dependencies are listed in prd.md section 10. Any addition is recorded with its reason in plan.md. Styling is CSS modules with design tokens; no additional UI framework in this release.
6. Scope is prd.md. FR-1 to FR-16 are the release; S-1 is stretch; section 4 lists what is out of scope and section 13 is the roadmap. Do not add features that are not in prd.md.

Set the version to 1.0.0 and today's date. Governance section: two sentences — the PRD wins over the constitution when they conflict, and either changes only by editing the file, not in chat.
```

## What you'll see

`.specify/memory/constitution.md` written with six principles.

## Check before moving on

- Six principles, each a short paragraph. If more, reply: `Remove every principle except the six I listed.`
- Version reads `1.0.0`.

## If it goes wrong

If it asks questions instead of writing, reply: `Use the six principles exactly as given. No questions. Write the file.`
