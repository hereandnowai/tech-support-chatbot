# Step 2 — Specify

Turns the PRD into a Spec Kit `spec.md` with user stories and acceptance
criteria. This prompt answers the questions the model would otherwise ask,
so it should write the file without stopping.

## Paste this

```text
/speckit-specify Caramel AI: an IT-support chatbot for the general public. Read #file:prd.md — it is the complete and final description of what to build. Turn it into the spec. Do not add features that are not in prd.md.

Users: members of the public with a common IT problem (Wi-Fi, password, VPN, printer). No accounts, no login.

User stories, in priority order:
US1 — Ask for help and get steps. A user types a problem, the assistant asks at most one clarifying question, then gives short numbered steps taken from the matching knowledge-base file. The assistant remembers earlier messages in the same conversation.
US2 — Talk to a human. When the assistant cannot solve it, the user clicks "Talk to a Human", enters name and email, and sees a mock ticket ID in the form IT-2026-NNNNNN with a confirmation message. No backend call.
US3 — Polish. Suggested-prompt chips shown on an empty chat, a typing indicator while waiting, a New Chat button that clears the conversation, and a Copy button on each assistant reply.

Functional requirements are R1–R10 in prd.md section 3. Use them verbatim as FR-001 to FR-010.

Decisions already made — do not mark these as needing clarification:
- Retrieval is keyword scoring over kb/*.md files; the best-matching file's full text goes into the system prompt.
- The model is gemma-4-26b-a4b-it via the Google AI Studio API, key from .env.
- The backend is stateless; the browser holds the message history.
- Ticket IDs are generated in the browser with random digits.
- Knowledge base is four files: wifi.md, password.md, vpn.md, printer.md.

Testing requirement: every functional requirement must be verifiable by an automated pytest test. Write the acceptance criteria so each one maps to a test. State in the spec that tests are required for every implementation task.

Out of scope, copy this list into the spec: React, any database, vector store, embeddings, authentication, real ticketing, image or voice input, deployment, mobile layout, more than one API endpoint.

Success criterion: the seven-step demo in prd.md section 10 runs end to end in under ninety seconds.

Use zero [NEEDS CLARIFICATION] markers. If something is genuinely undecided, choose the simplest option and note the choice in an Assumptions section.
```

## What you'll see

A new folder `specs/001-caramel-ai/` (the number and slug may differ) with
`spec.md`. If your Spec Kit is configured to create branches, it may also
create and switch to a git branch — that's fine.

## Check before moving on

- Open `spec.md`. Three user stories, ten FRs, an Out of Scope list, and a
  line saying tests are required.
- Search the file for `NEEDS CLARIFICATION`. There should be none. If there
  are, reply: `Resolve every NEEDS CLARIFICATION using the simplest option and
  record it under Assumptions.`
- The model is named as `gemma-4-26b-a4b-it`. If it wrote Gemini or GPT
  anywhere, reply: `Replace every model reference with gemma-4-26b-a4b-it.`

## If it goes wrong

If it added features (login, database, React), reply: `Remove everything not
in prd.md. Re-read prd.md section 3 "Cut list".`
