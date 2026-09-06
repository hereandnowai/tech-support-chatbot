---
name: react-frontend
description: Build a small React chat UI with Vite — functional components, useState for the message array, controlled input, fetch to a FastAPI backend, loading indicator, suggested-prompt chips, copy button, and a mock ticket form. Use when the PRD calls for React instead of a static HTML page, when scaffolding with npm create vite, configuring the Vite dev proxy to avoid CORS, or building the production bundle for FastAPI to serve. Covers StrictMode double-fetch, VITE_ env exposure, and the two-server workflow.
---

# React frontend — Vite chat UI

## When to use

Only if the PRD is changed from `static/index.html` to React. The current PRD
is vanilla HTML because React adds ~40 minutes of setup to a two-hour class.
If React is required, this is how to keep that cost down.

## Scaffold

```bash
npm create vite@latest frontend -- --template react
cd frontend && npm install && npm run dev      # http://localhost:5173
```

Delete `App.css`, `index.css` contents, and the logo imports. Start `App.jsx`
empty. Learners lose time editing around the Vite boilerplate.

## Dev proxy — do this first, it removes CORS from the class

`frontend/vite.config.js`:

```js
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: { proxy: { "/api": "http://localhost:8000" } },
});
```

Now `fetch("/api/chat")` in React reaches FastAPI with no CORS middleware and
no hardcoded host. Same code works unchanged in the production build.

## One component is enough

```jsx
import { useState } from "react";

export default function App() {
  const [history, setHistory] = useState([]);       // [{role, content}]
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);

  async function send(text) {
    if (!text.trim() || busy) return;
    const next = [...history, { role: "user", content: text }];
    setHistory(next);
    setInput("");
    setBusy(true);
    try {
      const r = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ history: next }),
      });
      const { reply } = await r.json();
      setHistory([...next, { role: "assistant", content: reply }]);
    } finally {
      setBusy(false);
    }
  }

  return (
    <main>
      {history.map((m, i) => (
        <div key={i} className={m.role}>{m.content}</div>
      ))}
      {busy && <div className="assistant">…</div>}
      <form onSubmit={(e) => { e.preventDefault(); send(input); }}>
        <input value={input} onChange={(e) => setInput(e.target.value)} />
        <button disabled={busy}>Send</button>
      </form>
    </main>
  );
}
```

Send `next`, not `history` — `setHistory` is asynchronous and `history` still
holds the old array on the line after. This is the number-one bug in the room.

Split into `Message.jsx`, `Composer.jsx` only after it works. Not before.

## Hour-2 features, each a few lines

- **Suggested prompts** — an array of strings, `map` to buttons, `onClick={() => send(s)}`.
  Hide them once `history.length > 0`.
- **New Chat** — `setHistory([])`. That's the whole feature.
- **Copy** — `navigator.clipboard.writeText(m.content)` on a button per assistant message.
- **Typing indicator** — already there: the `busy && …` line.
- **Talk to a Human** — a `showTicket` boolean, a two-field form, and on
  submit `setTicketId("IT-2026-" + String(Math.floor(Math.random() * 1e6)).padStart(6, "0"))`.
  No backend call.

## Build for one-server deployment

```bash
npm run build          # writes frontend/dist/
```

Then in FastAPI, `app.mount("/", StaticFiles(directory="frontend/dist", html=True))`
**after** all API routes. One port, no proxy, no CORS — same as the vanilla
HTML version. Do this at the end of class, not the start.

## Gotchas

- **StrictMode double-invokes effects in dev.** If a `useEffect` fires a
  fetch, you'll see two requests. Don't fetch in effects for this app; fetch in
  the `send` handler only.
- **Never put the API key in `VITE_*` env vars.** Anything prefixed `VITE_` is
  inlined into the bundle and visible in DevTools. The key stays in the
  FastAPI `.env`.
- **Two terminals.** `uvicorn` in one, `npm run dev` in the other. Learners
  close one and wonder why the other broke. Say it out loud.
- **`key={i}`** on the message list is fine here — messages only append.
- **`e.preventDefault()`** in the form handler or the page reloads and the
  history is gone. Second most common bug in the room.
- `npm install` on corporate Wi-Fi with a proxy can take five minutes or fail
  outright. Have learners run it *before* class or ship `node_modules` on a
  USB stick.
