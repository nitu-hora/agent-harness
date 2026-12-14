from chat import Chat

chat = Chat(user_id="nitu", max_turns=3)
print(chat.ask("Which artist has the most tracks, and what chunk size does StudyBuddy use?"))