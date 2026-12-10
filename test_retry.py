import agent_loop
from openai import OpenAI

agent_loop.client = OpenAI(base_url="https://wrong.invalid/v1", api_key="fake", max_retries=0)

messages = [{"role": "user", "content": "hi"}]
agent_loop.call_model(messages, [])