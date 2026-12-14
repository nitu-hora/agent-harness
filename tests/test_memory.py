import uuid
from chat import Chat
from memory import recall

user = "proof_" + uuid.uuid4().hex[:4]
chat = Chat(user_id=user, max_turns=3)
print(chat.ask("My favourite music genre is Jazz. Just reply OK."))
for i in range(9):
    print(chat.ask("Reply with just the number " + str(i) + "."))

question = "How many tracks are in my favourite genre?"
print("Recalled:", recall(user, question))
print(chat.ask(question))

new_chat = Chat(user_id=user, max_turns=3)
print("New chat:", new_chat.ask("What is my favourite genre?"))