from tools import tool, TOOLS
from agent_loop import agent_loop


@tool
def read_page(page: int):
    """Read one page of a long report. Read pages one at a time, in order."""
    return ("Page " + str(page) + ": " + "lots of report text. " * 50)


messages = [{"role": "user", "content": "Read pages 1, 2, 3 and 4 of the report one at a time, then say done."}]
print(agent_loop(messages, TOOLS, max_steps=8, token_budget=20000))

for m in messages:
    if isinstance(m, dict) and m.get("role") == "tool":
        print(len(m["content"]), "chars:", m["content"][:40])