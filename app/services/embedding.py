from langchain_openai import AzureOpenAIEmbeddings
from app.core.config import settings

def get_embedding_model() -> AzureOpenAIEmbeddings:
    return AzureOpenAIEmbeddings(
        azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
        api_key=settings.AZURE_OPENAI_API_KEY_TEXT_EMBEDDING,
        azure_deployment=settings.AZURE_DEPLOYMENT_EMBEDDING,
        api_version=settings.AZURE_OPENAI_API_VERSION
    )

def generate_embedding(text: str) -> list[float]:
    model = get_embedding_model()
    return model.embed_query(text)
