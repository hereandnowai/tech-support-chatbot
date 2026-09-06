---
name: python-backend
description: Python project conventions for a small backend built live in class — virtual environment, requirements.txt, .env and .gitignore, single-file layout that stays readable, the keyword-retrieval function over kb/*.md, type hints, pathlib, logging, and when (not) to split into modules. Use when setting up the project, writing helper functions like retrieval or prompt building, choosing dependencies, or deciding project structure.
---

# Python backend — classroom conventions

## When to use

Project setup, helper functions, dependency choices, "where does this go"
questions. For the HTTP layer load `fastapi`; for the model call load
`gemini-api`.

## Setup (first ten minutes of class)

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # then paste the key in
```

`requirements.txt` — names only, no pins, four lines:

```text
fastapi
uvicorn[standard]
google-genai
python-dotenv
```

Pinning versions is right for production and wrong for a class: a pin that
was correct last month fails `pip install` today on someone's machine, and
that is fifteen minutes gone. Unpinned installs the current release, which is
what the docs describe.

`.gitignore` — must exist before the first commit:

```text
.venv/
.env
__pycache__/
```

`.env.example` is committed with a placeholder so learners know the variable
name. `.env` never is.

## Layout

```text
main.py            everything, until it passes ~150 lines
static/index.html
kb/*.md
```

Single file is the correct choice here. Split only when the file stops fitting
on one screen with reasonable scrolling — and when you split, split by
*concern* (`retrieval.py`, `llm.py`), never by *layer* (`models/`, `services/`,
`utils/`). Three files a learner can name are better than a package tree.

## The retrieval function

This is the teaching moment. Keep it dumb enough to explain in one breath.

```python
from pathlib import Path

KB = Path(__file__).parent / "kb"

def retrieve(query: str) -> str:
    """Return the text of the kb/*.md file with the most words in common with the query."""
    words = set(query.lower().split())
    best_text, best_score = "", 0
    for path in KB.glob("*.md"):
        text = path.read_text()
        score = sum(1 for w in words if w in text.lower())
        if score > best_score:
            best_text, best_score = text, score
    return best_text
```

Twelve lines, no imports beyond `pathlib`. Do not:

- add stemming, stop-word lists, or TF-IDF — each one is a five-minute
  explanation the class doesn't need yet;
- read the files at request time in production — but *do* read them here,
  because it means editing `kb/wifi.md` shows up on the next message without a
  restart, which is exactly what you want mid-demo;
- reach for `langchain.document_loaders` to read a text file.

Say out loud: "this is RAG." Embeddings and vector stores are the same idea
scaled to a million documents.

## Prompt building

```python
SYSTEM_PROMPT = """You are Caramel AI, a friendly first-level IT support assistant.
Use the CONTEXT below as your source of truth for troubleshooting steps.
Ask at most one clarifying question before giving steps.
Give short, numbered, non-technical instructions.
If the CONTEXT does not cover the problem, say so plainly and suggest
the user click "Talk to a Human".

CONTEXT:
{context}"""

def build_system_prompt(history: list[dict]) -> str:
    return SYSTEM_PROMPT.format(context=retrieve(history[-1]["content"]))
```

Module-level constant, triple-quoted, `.format()` at call time. Not an f-string
at module level (the context doesn't exist yet), not a Jinja template.

## Style

- Type hints on function signatures. Not on locals.
- `pathlib.Path`, never string concatenation for paths.
- `logging.getLogger(__name__)` over `print` — but a `print` in a 20-line
  classroom script is fine; do not lecture about it.
- Constants in `UPPER_CASE` at the top of the file, after imports.
- No classes unless there is state to hold. A chatbot backend has none.
- No `try/except Exception: pass`. Catch the specific error or let it raise so
  the terminal shows the traceback.

## Gotchas

- `load_dotenv()` before any `os.environ[...]` read. In a single file this
  means it goes right under the imports.
- `os.environ["KEY"]` raises `KeyError` if missing — good, fails loud at
  startup. `os.environ.get("KEY")` returns `None` and fails later with a
  confusing auth error. Use `[...]` for required config.
- `Path.read_text()` uses the platform default encoding. Add
  `encoding="utf-8"` if a KB file has curly quotes and someone is on Windows.
- Running `python main.py` does nothing for a FastAPI app. It's
  `uvicorn main:app --reload`. Learners try the former every single time.
