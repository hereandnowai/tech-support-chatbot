---
name: langchain-langgraph
description: Use LangChain 1.x and LangGraph with Gemma 4 via langchain-google-genai — ChatGoogleGenerativeAI setup, message types, create_agent with @tool functions, StateGraph with MessagesState, nodes, edges, conditional routing, InMemorySaver checkpointer and thread_id. Use when the PRD is changed to use LangChain or LangGraph, when building a retrieve→respond→escalate graph, or when someone asks for an agent loop with tools. Also says when plain google-genai is the better choice.
---

# LangChain + LangGraph with Gemma 4

## When to use

Only if the PRD is changed to require it. The current PRD calls `google-genai`
directly because for one model call with one retrieved document, LangChain
adds four packages and an abstraction layer without removing any code.

LangChain earns its place when you need **tools the model can call**,
**multi-step flows with branching**, or **swappable model providers**. Below is
the minimum for each, verified against LangChain 1.x.

## Install

```bash
pip install -U langchain langchain-google-genai langgraph python-dotenv
```

If `from langchain.agents import create_agent` fails with `ImportError` on a
machine that "had LangChain already," the venv has stale 0.x packages. Delete
`.venv` and reinstall — do not debug it.

## Model

```python
from langchain_google_genai import ChatGoogleGenerativeAI

llm = ChatGoogleGenerativeAI(model="gemma-4-26b-a4b-it", temperature=0.3)
```

Reads `GOOGLE_API_KEY` from the environment (falls back to `GEMINI_API_KEY`).
Call `load_dotenv()` first. No `api_key=` needed, but passing it explicitly is
harmless and clearer.

## Plain chat — same shape as google-genai, different message classes

```python
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

MSG = {"user": HumanMessage, "assistant": AIMessage}

def ask(history: list[dict], context: str) -> str:
    msgs = [SystemMessage(SYSTEM_PROMPT.format(context=context))]
    msgs += [MSG[m["role"]](m["content"]) for m in history]
    return llm.invoke(msgs).content
```

Async: `await llm.ainvoke(msgs)`. LangChain maps `AIMessage` to the API's
`"model"` role for you — one gotcha fewer than raw google-genai.

## Agent with tools — `create_agent`, not `create_react_agent`

```python
from langchain.agents import create_agent
from langchain_core.tools import tool

@tool
def search_kb(query: str) -> str:
    """Search the IT knowledge base for troubleshooting steps matching the query."""
    return retrieve(query)          # the 12-line keyword function

agent = create_agent(llm, tools=[search_kb], system_prompt=SYSTEM_PROMPT)

result = agent.invoke({"messages": [{"role": "user", "content": "my wifi is down"}]})
reply = result["messages"][-1].content
```

The docstring **is** the tool description the model reads. Write it as an
instruction to the model, not a comment for humans.

`langgraph.prebuilt.create_react_agent` still imports but is deprecated since
1.0 — Copilot's training data is full of it. Use `create_agent`.

Gemma 4 supports function calling on the Gemini API, so the agent loop works.
Expect it to call the tool once per turn; it will not chain three tool calls
the way a frontier model does.

## LangGraph — explicit steps with branching

For "retrieve, then answer, then decide whether to escalate":

```python
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.checkpoint.memory import InMemorySaver

class State(MessagesState):
    context: str

def retrieve_node(state: State):
    return {"context": retrieve(state["messages"][-1].content)}

def respond_node(state: State):
    msgs = [SystemMessage(SYSTEM_PROMPT.format(context=state["context"]))]
    msgs += state["messages"]
    return {"messages": [llm.invoke(msgs)]}

def route(state: State) -> str:
    last = state["messages"][-1].content.lower()
    return "escalate" if "talk to a human" in last else "done"

def escalate_node(state: State):
    return {"messages": [AIMessage("Ticket IT-2026-004182 created. A human will contact you within 24 hours.")]}

g = StateGraph(State)
g.add_node("retrieve", retrieve_node)
g.add_node("respond", respond_node)
g.add_node("escalate", escalate_node)
g.add_edge(START, "retrieve")
g.add_edge("retrieve", "respond")
g.add_conditional_edges("respond", route, {"escalate": "escalate", "done": END})
g.add_edge("escalate", END)
graph = g.compile()

out = graph.invoke({"messages": [("user", "my wifi is down")]})
reply = out["messages"][-1].content
```

`MessagesState` gives you a `messages` list with append-on-return semantics.
Subclass it to add fields; don't rebuild it from `TypedDict` + `add_messages`
unless you need to show how it works.

Nodes return **only the keys they changed**. Returning the whole state is a
common bug that silently duplicates messages.

## Memory: two choices, pick one

**Stateless (matches the PRD):** browser sends full history each turn; you
convert it to messages and call `graph.invoke(...)` with no checkpointer. No
`thread_id`, no server state.

**Checkpointer (LangGraph-native):**

```python
graph = g.compile(checkpointer=InMemorySaver())
config = {"configurable": {"thread_id": session_id}}
out = graph.invoke({"messages": [("user", text)]}, config=config)
```

Now the server remembers, and you have reintroduced session IDs and an
in-memory dict that grows forever. Fine for a demo; know that you chose it.

## Gotchas

- `graph.invoke` returns the **full state** including all messages, not just
  the new reply. Take `["messages"][-1]`.
- Tuple shorthand `("user", "text")` works in `invoke` inputs; use real
  `HumanMessage` objects when building lists by hand — mixing them confuses
  type checkers and learners equally.
- `create_agent` and `StateGraph` both use LangGraph underneath. Do not wrap an
  agent inside a graph inside an agent in a two-hour class.
- Draw the graph before writing it: `print(graph.get_graph().draw_ascii())`
  needs `pip install grandalf`; the Mermaid version
  `graph.get_graph().draw_mermaid()` needs nothing and pastes into a Markdown
  cell.
- Every extra package is install time on a corporate laptop. `langchain` pulls
  in a lot. Install before class.
