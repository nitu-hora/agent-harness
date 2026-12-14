from agent_loop import call_model

def make_plan(question, tools):
    menu = "\n".join("- " + name + ": " + t["menu"]["function"]["description"]
                     for name, t in tools.items())
    prompt = ("Tools you can use:\n" + menu + "\n\nQuestion: " + question +
              "\n\nWrite a short numbered plan (at most 4 steps). Name the tool for each step. "
              "Do not answer the question.")
    reply = call_model([{"role": "user", "content": prompt}])
    return reply.choices[0].message.content