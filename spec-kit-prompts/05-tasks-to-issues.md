# Step 5 — Tasks to GitHub issues (optional)

Creates one GitHub issue per task, titled `T001: <description>`. Nice for
showing learners a real backlog; not needed for the build. Skip it if the
repo has no GitHub remote or if the room is short on time.

## Prerequisites — check these first

1. The repo has a GitHub remote: `git remote get-url origin` prints a
   `github.com` URL. The command refuses to run otherwise.
2. The **GitHub MCP server** is enabled in VS Code (Copilot Chat → tools
   icon → GitHub). The command uses it to list and create issues. Without it
   the model will say it can't create issues, or worse, pretend it did.
3. You have push access to that repo.

## Paste this

```text
/speckit-taskstoissues
```

No argument needed. If you want a label on every issue, use:

```text
/speckit-taskstoissues Label every issue "caramel-ai" and add the phase name as a second label.
```

## What you'll see

The model lists existing issues (to avoid duplicates), then creates one per
unchecked task. Sixteen tasks → sixteen issues. Re-running is safe: it skips
tasks that already have an issue.

## Check

Open the repo's Issues tab. Titles start `T001:`, `T002:` … in order.

## If it goes wrong

- "Remote is not a GitHub URL" — add one or skip this step.
- Issues created in the wrong repo — impossible by design; the command
  refuses any repo that doesn't match `origin`. If you see this, the remote
  is pointing somewhere unexpected.
- Model says it created issues but the tab is empty — the GitHub MCP server
  isn't connected. Enable it and re-run; deduplication means nothing doubles.
