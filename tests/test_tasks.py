from agent_loop import agent_loop
from tools import TOOLS
from trace import new_run_id, print_trace

tasks = [
    "What is 5 plus 7, then add 3 to that?",
    "Use the add tool to add 10 and 20.",
    "Add 2.5 and 3.",
    "Add 4 using the default second number.",
    "What is the capital of France?",
]

for task in tasks:
    run_id = new_run_id()
    messages = [{"role": "user", "content": task}]
    print("\n===== TASK:", task)
    print(agent_loop(messages, TOOLS, run_id=run_id))
    print_trace(run_id)