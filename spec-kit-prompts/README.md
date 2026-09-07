# Spec Kit prompts — Caramel AI

One file per stage. Open the file, copy the fenced block, paste it into
Copilot Chat (agent mode), press Enter. Do them in order.

| Step | File | Slash command | Creates |
|---|---|---|---|
| 1 | `01-constitution.md` | `/speckit-constitution` | `.specify/memory/constitution.md` |
| 2 | `02-specify.md` | `/speckit-specify` | `specs/001-caramel-ai/spec.md` |
| 3 | `03-plan.md` | `/speckit-plan` | `specs/001-caramel-ai/plan.md` (+ research, data-model, contracts) |
| 4 | `04-tasks.md` | `/speckit-tasks` | `specs/001-caramel-ai/tasks.md` |
| 5 | `05-tasks-to-issues.md` | `/speckit-taskstoissues` | one GitHub issue per task *(optional)* |
| 6 | `06-implement.md` | `/speckit-implement` | the whole app |

## Fastest route — one command for steps 2–6

After step 1 (constitution, still manual), run from the repo root:

```bash
specify workflow run speckit \
  -i integration=copilot \
  -i spec="$(cat spec-kit-prompts/spec-input.txt)"
```

It chains specify → plan → tasks → implement, pausing twice for you to
**approve** — after the spec (check it against `02-specify.md`) and after the
plan (against `03-plan.md`). `spec-input.txt` is the body of `02-specify.md`
without the slash command. Steps 4 and 6 run inside the workflow; you don't
paste them. Step 5 (issues) is separate and optional.

## Before step 1 — install Spec Kit into this folder (once)

```bash
uv tool install specify-cli --from git+https://github.com/github/spec-kit.git
specify init . --integration copilot --script sh --force
```

Verified on 7 September 2026: this **merges** into the existing `.github/`
folder. `copilot-instructions.md`, `skills/`, and `hooks/` are untouched. It
adds `.github/skills/speckit-*/` (the commands) and `.specify/` (templates and
scripts). Reload the VS Code window afterwards so Copilot picks up the new
skills.

## Command names

This Spec Kit version uses **hyphens**: `/speckit-constitution`. Older
versions and the GitHub README use dots: `/speckit.constitution`. If the
hyphen form doesn't autocomplete in Copilot Chat, use the dot form — the
prompt text is identical.

## Rules that keep a smaller model on track

- **`prd.md` is the source of truth.** Every prompt points at it. If the
  model invents something not in the PRD, say "that is not in prd.md, remove it."
- **One stage per chat message.** Don't chain "now do plan and tasks." Paste
  one block, wait, check the output file, paste the next.
- **Tests are opt-in in Spec Kit.** Step 2 and step 4 ask for them explicitly.
  Without that, `tasks.md` has no test tasks and the hooks in `.github/hooks/`
  have nothing to run.
- **`npm install` before class.** The frontend scaffold task runs
  `npm create vite`, which needs the network. On corporate Wi-Fi this can
  take minutes or fail; have learners pre-install Node 20+ and warm the npm
  cache with any `npm create vite@latest` run the day before.
- **Check the file, not the chat.** After each step open the file it created.
  The chat summary is often rosier than the file.
