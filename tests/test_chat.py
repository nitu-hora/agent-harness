from chat import Chat

chat = Chat(user_id="nitu", max_turns=3)
print(chat.ask("My favourite artist is Iron Maiden. Just reply OK."))
print(chat.ask("Who is my favourite artist?"))