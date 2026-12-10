from tools import tool, TOOLS
from agent_loop import agent_loop


@tool
def next_clue(n: int):
    """Get the next clue. You must call next_clue again with the number it gives, until it says DONE."""
    return "Not done yet. Call next_clue with n=" + str(n + 1)


messages = [{"role": "user", "content": "Call next_clue with n=1 and keep following the clues until it says DONE."}]
print(agent_loop(messages, TOOLS, max_steps=15, token_budget=1500))