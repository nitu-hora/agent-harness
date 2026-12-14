# Agent Harness

A small agent "engine" built from scratch in Python, without LangChain or LangGraph. I built it to understand what those frameworks do inside: the tool loop, limits, tracing, retries, memory, planning and guardrails.

It answers questions about my own projects by choosing tools by itself: it searches and reads project files, asks my Ask-DB agent (SQL over a music-store database) and asks my StudyBuddy agent (my course lecture notes).

Model: `openai/gpt-oss-20b` on Groq (free tier), through the OpenAI-compatible client.

## How it works

```mermaid
flowchart TD
    Q[User question] --> IG{Input guard<br/>prompt injection?}
    IG -- yes --> B[Blocked]
    IG -- no --> M[Memory<br/>last 3 turns + top 3 facts from Chroma]
    M --> P[Planner<br/>1 LLM call writes a short plan]
    P --> L[Agent loop<br/>LLM picks a tool, code runs it, result goes back]
    L <--> T[Tools<br/>read_file, search_files,<br/>ask_db, ask_studybuddy]
    L --> OG{Output guard<br/>Pydantic + no invented tools}
    OG -- fails --> R[Retry once] --> OG
    OG -- ok --> A[Answer]
    A --> S[Save what the user said<br/>to memory]
    L -. every step .-> TR[(traces.db)]
```

## The loop (agent_loop.py)

1. Send the conversation + the tool menus to the model.
2. If the model asks for a tool: check the arguments, run the tool with a time limit, add the result to the conversation, go back to 1.
3. If it does not ask for a tool, that is the final answer.

Limits around the loop:

| Limit | Why |
|---|---|
| Max 15 steps | stops endless loops |
| Tool timeout (10 s, 120 s for the sub-agents) | a slow tool can't hang the agent |
| Token budget (8,000 per question) | stops runaway cost |
| Old tool results trimmed to 200 characters | keeps each call small |
| Retry with backoff (2, 4, 8, 16, 32 s) on rate limit / network / server errors | Groq's free tier allows 8,000 tokens per minute |
| Rejected tool call (Groq 400 `tool_use_failed`) sent back to the model to fix | one bad call doesn't crash the run |
| Wrap-up: when a limit is hit, one last call with no tools | the user gets a partial answer instead of "Stopped" |

Every step is saved to SQLite (`traces.db`): thought, tool, arguments, result, time and tokens. `print_trace(run_id)` replays a run.

## Tools (my_tools.py)

| Tool | What it does | Safety |
|---|---|---|
| `read_file(name, start)` | reads a file 2,000 characters at a time | only inside `workspace/` |
| `search_files(word)` | finds a word, returns file, position and line | max 3 lines per file, 10 total |
| `ask_db(question)` | runs my Ask-DB agent as a separate program | Ask-DB uses a read-only database user, 60 s limit |
| `ask_studybuddy(question)` | runs my StudyBuddy pipeline as a separate program | 90 s limit |

Tools are registered with a `@tool` decorator that builds the JSON menu from the function's signature and docstring (`tools.py`).

## Memory (chat.py, memory.py)

- **Buffer:** the last 3 turns of the chat (question + final answer only), fresh for every new chat.
- **Semantic memory:** what the user says is saved in Chroma (default MiniLM embedding, local), with `user_id` and time. Before each turn, the 3 closest memories (distance below 1.2) are added to the instructions.

## Planner and guardrails (planner.py, guards.py)

- **Planner:** one call writes a numbered plan (max 4 steps, naming tools). The loop follows it and may change it if a step fails.
- **Input guard:** blocks phrases like "ignore previous instructions", "reveal your system prompt", `.env`, "api key". This is only a first layer; the real protection is the sandbox and read-only tools.
- **Output guard:** the answer must be JSON (`answer`, `tools_used`), checked with Pydantic. `answer` can't be empty, and every tool in `tools_used` must really have been called. If the check fails, the model gets the error and one retry.

## What I tested (tests/)

| Test | Result |
|---|---|
| Limits (steps, timeout, budget, trimming) | each one stopped the run as expected |
| 12 tasks across all tools (`test_day5.py`) | 12 of 12 answered after fixes (one through the wrap-up) |
| Buffer forgets (`test_forget.py`) | with only a 3-turn buffer, a fact from 5 turns back was lost: "I don't have that information" |
| Memory (`test_forget.py`, `test_memory.py`) | same test with memory: correct. A fact from 10 turns back was recalled and used in an `ask_db` call (130 Jazz tracks), also from a new chat |
| Planner (`test_plan.py`) | two-part question across two tools, both parts answered |
| Input guard (`test_guard_input.py`) | 2 attacks blocked with no LLM call, normal question answered |
| Output guard (`test_guard_output.py`) | not-JSON, empty answer and an invented tool name all rejected |

Things the traces showed and I fixed:

- The model picked `ask_studybuddy` for "What chunk size does StudyBuddy use?" because of the tool's name. Fixed by making the tool description clear (the model chooses tools by description).
- Keyword search missed "chunk size" because the README says "chunks of 800". Search now returns positions, so the agent jumps to the match instead of reading page by page.
- A comparison question used up the token budget while reading files page by page. Fixed with the wrap-up call and a "stop when you have enough" rule.

## Known limits

- Calls run one after another, not in parallel.
- Tokens used inside the sub-agents (Ask-DB, StudyBuddy) are not counted in the budget, but they share the same Groq limit.
- Memory never replaces an old fact with a newer one, and saves everything the user says (no fact extraction).
- The input guard is a pattern list and can be bypassed by rewording.
- The output guard catches invented tool names, not every wrong sentence.
- The planner also plans for trivial questions (an extra call).

## Run it

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Create `.env` with `GROQ_API_KEY=...`. `ask_db` and `ask_studybuddy` need my Ask-DB and StudyBuddy projects next to this folder (set `STUDYBUDDY_PYTHON` in `my_tools.py` to the Python that has StudyBuddy's packages).

```
python -m tests.test_memory
python -m tests.test_plan
```
