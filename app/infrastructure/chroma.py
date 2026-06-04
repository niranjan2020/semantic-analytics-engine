import chromadb
from chromadb.config import Settings as ChromaSettings
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

class ChromaManager:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIRECTORY)
        self.collection_name = "sql_templates"
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"}
        )
        logger.info(f"Initialized ChromaDB at {settings.CHROMA_PERSIST_DIRECTORY}")

    def get_collection(self):
        return self.collection

chroma_manager = ChromaManager()

def get_chroma_collection():
    return chroma_manager.get_collection()
