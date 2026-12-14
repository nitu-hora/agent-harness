import time
import uuid
import chromadb

db = chromadb.PersistentClient(path="memory_db")
facts = db.get_or_create_collection("memory")

def remember(user_id, text):
    facts.add(
        ids=[uuid.uuid4().hex],
        documents=[text],
        metadatas=[{"user_id": user_id, "time": time.time()}],
    )

def recall(user_id, question, k=3, max_distance=1.2):
    if facts.count() == 0:
        return []
    found = facts.query(query_texts=[question], n_results=k, where={"user_id": user_id})
    pairs = zip(found["documents"][0], found["distances"][0])
    return [doc for doc, dist in pairs if dist <= max_distance]