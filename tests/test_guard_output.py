from guards import check_output
from chat import Chat

print(check_output('{"answer": "59", "tools_used": ["ask_db"]}', ["ask_db"]))
print(check_output("There are 59 customers.", ["ask_db"]))
print(check_output('{"answer": "59", "tools_used": ["ask_db"]}', []))
print(check_output('{"answer": "", "tools_used": []}', []))

chat = Chat(user_id="nitu", max_turns=3)
print(chat.ask("How many customers are in the music store database?"))
