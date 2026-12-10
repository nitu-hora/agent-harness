import os
from dotenv import load_dotenv
from openai import OpenAI
from tools import tool, TOOLS

load_dotenv()

client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=os.environ["GROQ_API_KEY"],
)


@tool
def add(a: int, b: int = 2):
    """Add two numbers."""
    return a + b


menus = []
for t in TOOLS.values():
    menus.append(t["menu"])

reply = client.chat.completions.create(
    model="openai/gpt-oss-20b",
    messages=[{"role": "user", "content": "What is 5 plus 7?"}],
    tools=menus,
)

message = reply.choices[0].message
print("text:", message.content)

if message.tool_calls:
    call = message.tool_calls[0]
    print("name:", call.function.name)
    print("arguments:", call.function.arguments)