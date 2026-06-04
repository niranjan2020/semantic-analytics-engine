import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.api.endpoints import router as query_router
from app.infrastructure.template_repo import template_repo

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Startup and shutdown events.
    Initializes ChromaDB with template embeddings on startup.
    """
    logger.info("Starting up Semantic Analytics Engine...")
    
    # Initialize Vector DB with templates
    try:
        template_repo.initialize_chroma()
        logger.info("Successfully initialized ChromaDB templates.")
    except Exception as e:
        logger.error(f"Failed to initialize ChromaDB templates: {e}")
        # Not halting startup, as ChromaDB might already be populated
        
    yield
    logger.info("Shutting down Semantic Analytics Engine...")

app = FastAPI(
    title="Semantic Analytics Engine",
    description="A production-ready semantic analytics engine using template retrieval.",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(query_router, prefix="/api/v1")

@app.get("/health")
def health_check():
    return {"status": "ok"}
