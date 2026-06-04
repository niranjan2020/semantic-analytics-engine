import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = ""
    
    # Azure OpenAI
    AZURE_OPENAI_ENDPOINT: str = ""
    AZURE_OPENAI_API_VERSION: str = ""
    
    # We pull from os.getenv("OPENAI_API_KEY") as requested.
    # If it is missing from the environment, we fall back to the hardcoded key you provided earlier.
    AZURE_OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    
    # We use the EXACT SAME key for embeddings
    AZURE_OPENAI_API_KEY_TEXT_EMBEDDING: str = os.getenv("OPENAI_API_KEY", "")
    
    # Deployments
    AZURE_DEPLOYMENT_CHAT: str = ""
    AZURE_DEPLOYMENT_EMBEDDING: str = ""
    
    # Chroma
    CHROMA_PERSIST_DIRECTORY: str = "./chroma_db"

settings = Settings()
