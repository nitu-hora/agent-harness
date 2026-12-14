import my_tools
from agent_loop import agent_loop, call_model
from tools import TOOLS
from memory import remember, recall
from planner import make_plan
from guards import check_input, check_output

SYSTEM = ("You answer using tools. Only answer from what the tools return or what the user told you. "
          "If you can't find the answer, say so. Never guess. "
          "Stop searching as soon as you have enough to answer. "
          'Reply only with JSON like {"answer": "...", "tools_used": ["names of tools you used"]}.')

class Chat:
    def __init__(self, user_id, max_turns=3):
        self.user_id = user_id
        self.max_turns = max_turns
        self.buffer = []

    def ask(self, question):
        blocked = check_input(question)
        if blocked:
            return blocked
        memories = recall(self.user_id, question)
        system = SYSTEM
        if memories:
            system += "\n\nThings the user told you before:\n- " + "\n- ".join(memories)
        plan = make_plan(question, TOOLS)
        print("Plan:\n" + plan)
        system += "\n\nYour plan (follow it, change it only if a step fails):\n" + plan
        messages = [{"role": "system", "content": system}]
        for q, a in self.buffer[-self.max_turns:]:
            messages.append({"role": "user", "content": q})
            messages.append({"role": "assistant", "content": a})
        messages.append({"role": "user", "content": question})
        raw = agent_loop(messages, TOOLS, tool_timeout=120)
        called = []
        for m in messages:
            if not isinstance(m, dict) and m.tool_calls:
                for c in m.tool_calls:
                    called.append(c.function.name)
        result, error = check_output(raw, called)
        if error:
            print("Output check failed:", error)
            messages.append({"role": "user", "content": "Your reply was rejected: " + error + " Reply again with only valid JSON."})
            raw = call_model(messages).choices[0].message.content
            result, error = check_output(raw, called)
        answer = result.answer if result else "Sorry, I could not produce a checked answer."
        self.buffer.append((question, answer))
        remember(self.user_id, "User said: " + question)
        return answer