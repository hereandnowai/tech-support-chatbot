# Step 2 — Specify

Turns the PRD into `spec.md`. This prompt answers the questions the model
would otherwise ask, so it writes the file without stopping.

The same text, minus the leading `/speckit-specify`, is in `spec-input.txt`
for the workflow command (see `README.md`).

## Paste this

```text
/speckit-specify Caramel AI: an IT-support assistant for the general public, with a React + TypeScript frontend and a FastAPI backend. Read prd.md — it is the complete and final description of what to build. Turn it into the spec. Do not add features that are not in prd.md.

Users: members of the public with a common IT problem (Wi-Fi, password, VPN, printer). No accounts, no login.

User stories, in priority order:
US1 — Ask for help and get grounded steps. A user types a problem, the assistant asks at most one clarifying question, then gives short numbered steps taken from the best-matching knowledge-base document, and the UI shows which document was used ("From: wifi.md"). The assistant retains earlier messages in the conversation, and the conversation survives a page refresh.
US2 — Talk to a human. When the assistant cannot solve it, the user opens Talk to a Human; a dialog is pre-filled with a summary from their last message; they add name and email; submitting creates a ticket through the API and shows the ticket ID.
US3 — Clear failure handling. If the backend is down, the model provider rate-limits, or the LLM is not configured, the user sees a specific inline message with Retry where retry makes sense, and never loses the text they typed.
US4 — Everyday usability. Suggested prompts on an empty conversation, typing indicator, New Chat, Copy on each reply, a health indicator in the header, and accessibility to WCAG 2.1 AA (live region, labelled controls, native dialog).
US5 — Operability. Health endpoint suitable for a load-balancer check, structured request logs with request IDs, an error envelope with stable codes, CI that runs every quality gate, and a container image that runs the application.

Functional requirements are FR-1 to FR-16 in prd.md section 6. Use them verbatim. S-1 (streaming) is a stretch goal, marked optional.

Decisions already made — do not mark these as needing clarification:
- Architecture and repository layout are in prd.md section 5, including the Retriever, LLMClient, and TicketRepository protocols.
- API, validation rules, error envelope, and request IDs are in prd.md section 7.
- Data and personal-data handling are in prd.md section 8.
- Model gemma-4-26b-a4b-it selected by the MODEL setting; key from backend/.env via pydantic-settings.
- Quality gates and dependencies are in prd.md section 10: pytest, ruff, vitest, eslint, tsc, vite build, all in CI.
- Run modes and container are in prd.md section 11.
- Knowledge-base documents already exist in backend/kb/ (wifi.md, password.md, vpn.md, printer.md). Reuse them.

Testing requirement: every functional requirement maps to at least one automated test — pytest with the LLM mocked on the backend, Vitest + Testing Library on the frontend. Write acceptance criteria so each maps to a test. State in the spec that tests are required for every implementation task.

Out of scope, copy from prd.md section 4: user accounts and authentication; persistent ticket storage; external ticketing integration; semantic or vector retrieval; image or voice input; internationalisation; analytics; administrative interface; per-client rate limiting; cloud deployment specifics.

Success criterion: the acceptance walkthrough in prd.md section 12 passes in development mode, production mode, and the container, with CI green.

Use zero [NEEDS CLARIFICATION] markers. If something is genuinely undecided, choose the option consistent with prd.md and note it in an Assumptions section.
```

## Check before moving on

- Open `spec.md`. Five user stories, sixteen FRs, an Out of Scope list, a
  line saying tests are required.
- No `NEEDS CLARIFICATION`. If any: `Resolve every NEEDS CLARIFICATION using
  the simplest option and record it under Assumptions.`
- Model named as `gemma-4-26b-a4b-it`. If it wrote Gemini or GPT:
  `Replace every model reference with gemma-4-26b-a4b-it.`
- No database, no auth, no UI framework. If any:
  `Remove everything not in prd.md. Re-read prd.md section 4.`
