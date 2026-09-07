---
name: react-frontend
description: Build the Caramel AI chat UI in React + TypeScript with Vite — typed API client with the error envelope, useChat hook with sessionStorage, components with CSS modules and Vitest tests, native dialog, accessibility, error-and-retry, Vite dev proxy to FastAPI, and npm run build served by the backend. Use for anything under frontend/. Covers the stale-state bug, StrictMode double effects, VITE_ exposure, and the two-process dev workflow.
---

# React + TypeScript frontend (Vite)

## When to use

Any file under `frontend/`. The layout is fixed in `prd.md` section 2.

## Scaffold

```bash
npm create vite@latest frontend -- --template react-ts
cd frontend && npm install
```

Delete the boilerplate: `App.css` contents, `index.css` contents, the logo
imports and the counter in `App.tsx`. Keep `main.tsx` and `StrictMode`.

## Dev proxy — first thing, removes CORS from the class

`frontend/vite.config.ts`:

```ts
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: { proxy: { "/api": "http://localhost:8000" } },
});
```

Every call in `api/client.ts` uses a relative `/api/...` URL. In dev the
proxy forwards it; in production FastAPI serves both, same origin. Never
hardcode `http://localhost:8000` in client code.

## Types mirror the API — `src/types.ts`

```ts
export type Role = "user" | "assistant";
export interface Message { role: Role; content: string }
export interface ChatRequest { history: Message[] }
export interface ChatResponse { reply: string; source: string | null }
export interface TicketRequest { name: string; email: string; summary: string }
export interface TicketResponse { ticket_id: string; status: "submitted" }
export interface Health { status: "ok"; model: string; llm_configured: boolean }
export interface ApiErrorBody { error: { code: string; message: string; request_id?: string } }
```

Field names match `backend/app/schemas.py` exactly, including `snake_case`
where the API uses it. When `tsc` fails after a backend change, fix
`types.ts` first.

## The only `fetch` — `src/api/client.ts`

```ts
export class ApiError extends Error {
  constructor(public status: number, public code: string, message: string,
              public requestId?: string) { super(message); }
}

async function parseError(r: Response): Promise<ApiError> {
  try {
    const { error } = (await r.json()) as ApiErrorBody;          // envelope from prd.md §7
    return new ApiError(r.status, error.code, error.message, error.request_id);
  } catch {
    return new ApiError(r.status, "HTTP_ERROR", r.statusText);
  }
}

async function post<TReq, TRes>(path: string, body: TReq): Promise<TRes> {
  const r = await fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!r.ok) throw await parseError(r);
  return r.json() as Promise<TRes>;
}

export const postChat   = (b: ChatRequest)   => post<ChatRequest, ChatResponse>("/api/chat", b);
export const postTicket = (b: TicketRequest) => post<TicketRequest, TicketResponse>("/api/tickets", b);
export const getHealth  = async (): Promise<Health> => {
  const r = await fetch("/api/health");
  if (!r.ok) throw new ApiError(r.status, "health check failed");
  return r.json();
};
```

## State — `src/hooks/useChat.ts`

```ts
type Status = "idle" | "sending" | "error";

const STORAGE_KEY = "caramel.conversation.v1";

function load(): Message[] {
  try { return JSON.parse(sessionStorage.getItem(STORAGE_KEY) ?? "[]"); } catch { return []; }
}

export function useChat() {
  const [messages, setMessages] = useState<Message[]>(load);
  useEffect(() => { sessionStorage.setItem(STORAGE_KEY, JSON.stringify(messages)); }, [messages]);
  const [status, setStatus] = useState<Status>("idle");
  const [pending, setPending] = useState<string | null>(null);   // text that failed to send

  async function send(text: string) {
    const next: Message[] = [...messages, { role: "user", content: text }];
    setMessages(next);                       // optimistic
    setStatus("sending");
    try {
      const { reply, source } = await postChat({ history: next });
      setMessages([...next, { role: "assistant", content: reply, source }]);
      setStatus("idle");
      setPending(null);
    } catch {
      setMessages(messages);                 // roll back the optimistic add
      setPending(text);                      // so Retry can resend it
      setStatus("error");
    }
  }

  const retry = () => pending && send(pending);
  const reset = () => { setMessages([]); setStatus("idle"); setPending(null); };
  return { messages, status, send, retry, reset };
}
```

Send `next`, never `messages`, in the request — `setMessages` is async and
`messages` is stale on the following line. This is the number-one bug.

If `source` lives on the message for display, extend `Message` locally with
`source?: string | null` in the hook's return type rather than in the API type.

## Components — one folder each: `.tsx`, `.module.css`, `.test.tsx`

- **MessageList** — `<div role="log" aria-live="polite">`, scrolls to bottom
  in a `useEffect` on `messages.length`; renders **Message** (bubble,
  `From: {source}`, Copy via `navigator.clipboard.writeText`).
- **Composer** — `<textarea>` with a visible `<label>`; Enter sends,
  Shift+Enter inserts a newline; `disabled={status === "sending"}`;
  `onSubmit` calls `e.preventDefault()` or the page reloads.
- **SuggestedPrompts** — a string array mapped to `<button>`s; render only
  when `messages.length === 0`.
- **TicketDialog** — native `<dialog>` opened with `ref.current?.showModal()`.
  Native dialog gives focus trapping and Escape-to-close for free — do not
  build a custom modal. Pre-fill `summary` from the last user message.
- **Header** — title, a health dot from `getHealth()` fetched once on mount
  (`llm_configured` drives the colour), New Chat button calling `reset()`.
- **ErrorBanner** — message chosen by `error.code` (`RATE_LIMITED`,
  `LLM_NOT_CONFIGURED`, network), Retry only when retrying can help.

## Tests — Vitest + Testing Library

```bash
npm i -D vitest jsdom @testing-library/react @testing-library/user-event @testing-library/jest-dom
```

`vite.config.ts` gets `test: { environment: "jsdom", setupFiles: ["./src/test/setup.ts"] }`.
Test the hook with `renderHook` and a mocked `api/client`; test components
with `render` + `userEvent`. Wrap `sessionStorage` reads in try/catch — jsdom
has it, but a real browser in private mode may throw.

## Styling — CSS modules + tokens

`styles/tokens.css` defines `--color-*`, `--space-*`, `--radius-*`,
`--font-*`; each component imports its own `X.module.css`. Check contrast at
AA. No UI framework in this release — recorded in `prd.md` §10.

## Production build

```bash
npm run build          # → frontend/dist/
```

FastAPI mounts `dist/` at `/` with `html=True`, declared **after** the API
routers. One process serves everything. Do this in the last phase, not the
first.

## Gotchas

- **StrictMode double-runs effects in dev.** A `useEffect` that fetches
  will fire twice. Fetch health once in an effect (harmless); never fetch
  chat in an effect — only in the `send` handler.
- **`VITE_*` env vars are public.** They are inlined into the bundle. The
  API key never goes near the frontend.
- **Two processes in development.** `uvicorn` in `backend/`, `npm run dev`
  in `frontend/`; the proxy only works while both run.
- **`key={i}` on messages is fine** — the list only appends.
- **`tsc` errors after a backend change** almost always mean `types.ts`
  drifted from `schemas.py`. Fix the type, not the call site.
