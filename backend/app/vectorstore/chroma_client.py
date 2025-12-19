import os
import chromadb
from chromadb.config import Settings

CHROMA_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "chroma_data")

client = chromadb.PersistentClient(
    path=CHROMA_DIR,
    settings=Settings(anonymized_telemetry=False),
)

def get_user_collection(user_id: str):
    return client.get_or_create_collection(name=f"user_{user_id}")
