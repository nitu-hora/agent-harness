import time
from tools import tool, TOOLS
from agent_loop import agent_loop


@tool
def slow_tool(x: int):
    """Return the number x. Use this when asked for slow_tool."""
    time.sleep(5)
    return x


messages = [{"role": "user", "content": "Call slow_tool with x=3 once and tell me what it returned."}]
print(agent_loop(messages, TOOLS, max_steps=3, tool_timeout=2))