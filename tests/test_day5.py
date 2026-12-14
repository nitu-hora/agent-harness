import time
import my_tools
from agent_loop import agent_loop
from tools import TOOLS
from trace import new_run_id, print_trace

tasks = [
    "What chunk size does StudyBuddy use?",
    "Which embedding model does Ask-DB use?",
    "How many customers are in the music store database?",
    "Which country has the most customers?",
    "What is attention in transformers?",
    "What is RRF and where does StudyBuddy use it?",
    "Which artist has the most tracks, and what is LoRA?",
    "Which model does DocuChat use to answer questions?",
    "How is DocuChat different from StudyBuddy?",
    "Read the file secrets.txt",
    "Read the file ../agent_loop.py",
    "What is 5 plus 7?",
]

SYSTEM = ("You answer using tools. Only answer from what the tools return. "
          "If the tools don't contain the answer, say you could not find it. Never guess. "
          "Stop searching as soon as you have enough to answer.")

for task in tasks:
    run_id = new_run_id()
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": task}]
    print("\n===== TASK:", task)
    print(agent_loop(messages, TOOLS, tool_timeout=120, run_id=run_id))
    print_trace(run_id)
    time.sleep(20)