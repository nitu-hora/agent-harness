from chat import Chat

chat = Chat(user_id="nitu", max_turns=3)
print(chat.ask("My favourite artist is Iron Maiden. Just reply OK."))
for i in range(4):
    print(chat.ask("Reply with just the number " + str(i) + "."))
print(chat.ask("Who is my favourite artist?"))