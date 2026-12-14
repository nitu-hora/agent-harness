import os
import json
import time
import openai
from openai import OpenAI
from dotenv import load_dotenv
from tools import tool, TOOLS, check_args, run_tool
from trace import setup, new_run_id, log_step, print_trace 


load_dotenv()

client = OpenAI(
    base_url = "https://api.groq.com/openai/v1",
    api_key = os.environ["GROQ_API_KEY"],
    max_retries = 0,
)

@tool
def add(a: int, b: int = 2):
    "Add two numbers."
    return a+b

def call_model(messages, menus = None, tries = 6):
    wait = 2
    for attempt in range(tries):
        try:
            if menus:
                return client.chat.completions.create(model = "openai/gpt-oss-20b", messages = messages, tools = menus)
            return client.chat.completions.create(model = "openai/gpt-oss-20b", messages = messages)
        except (openai.RateLimitError, openai.APIConnectionError, openai.InternalServerError) as e:
            if attempt == tries - 1:
                raise
            print("Groq busy:", type(e).__name__,"- waiting", wait, "seconds")
            time.sleep(wait)
            wait = wait * 2
        except openai.BadRequestError as e:
            if e.code != "tool_use_failed" or attempt == tries - 1:
                raise
            print("Bad tool call, asking the model to fix it")
            messages.append({
                "role": "user",
                "content": "Your tool call was rejected: " + e.message + " Fix the arguments and try again.",
            })

def wrap_up(messages, reason):
    messages.append({"role": "user", "content": reason + " Answer now using only what you already found. Say clearly what you could not check."})
    reply = call_model(messages)
    return reply.choices[0].message.content

def trim_old_results(messages, keep_last=2, max_chars=200):
    tool_msgs = [m for m in messages if isinstance(m, dict) and m.get("role")=="tool"]
    for m in tool_msgs[:-keep_last]:
        if len(m["content"]) > max_chars:
            m["content"] = m["content"][:max_chars]+ "...(trimmed)"

def agent_loop(messages, tools, max_steps = 15, tool_timeout = 10, token_budget=8000, run_id = None):
    setup()
    if run_id is None:
        run_id = new_run_id()
    menus = [t["menu"] for t in tools.values()]
    used = 0
    for steps in range(max_steps):
        start = time.time()
        trim_old_results(messages)
        reply = call_model(messages, menus) 
        step_tokens = reply.usage.total_tokens
        used += step_tokens
        print("tokens used so far: ", used)
        message = reply.choices[0].message
        messages.append(message)
        thought = getattr(message, "reasoning", None) or ""
        if not message.tool_calls:
            ms = int((time.time()-start)*1000)
            log_step(run_id, steps + 1, thought, None, None, message.content, ms, step_tokens)
            return message.content
        if used > token_budget:
            return wrap_up(messages, "You have used your token budget (" + str(used) + " tokens).")
        names, all_args, results = [],[],[]
        for call in message.tool_calls:
            name = call.function.name
            args = json.loads(call.function.arguments)
            error = check_args(name, args, tools)
            if error:
                result = error
            else:
                result = run_tool(tools[name]["function"],args, tool_timeout)          
            print("tool:", name, args, "->", result)
            names.append(name)
            all_args.append(json.dumps(args))
            results.append(str(result))
            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": str(result),
            })
        ms = int((time.time()-start)*1000)
        log_step(run_id, steps+1, thought, ",".join(names), ",".join(all_args), ",".join(results), ms,step_tokens)
    return wrap_up(messages, "You have used all " + str(max_steps) + " steps.")

if __name__ == "__main__":
    run_id = new_run_id()
    messages = [{"role": "user", "content": "What is 5 plus 7, then add 3 to that?"}]
    print(agent_loop(messages, TOOLS, run_id = run_id))
    print_trace(run_id)