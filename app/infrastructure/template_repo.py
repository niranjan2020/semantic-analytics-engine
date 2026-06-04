import json
import logging
from typing import List, Optional
from app.domain.templates import SQLTemplate
from app.infrastructure.chroma import get_chroma_collection
from app.services.embedding import generate_embedding

logger = logging.getLogger(__name__)

class TemplateRepository:
    def __init__(self, registry_path: str = "app/templates/registry.json"):
        self.registry_path = registry_path
        self.templates: dict[str, SQLTemplate] = {}
        self.collection = get_chroma_collection()
        self._load_registry()

    def _load_registry(self):
        try:
            with open(self.registry_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                for item in data:
                    template = SQLTemplate(**item)
                    self.templates[template.template_id] = template
            logger.info(f"Loaded {len(self.templates)} templates from registry.")
        except Exception as e:
            logger.error(f"Failed to load template registry: {e}")

    def get_template(self, template_id: str) -> Optional[SQLTemplate]:
        return self.templates.get(template_id)

    def initialize_chroma(self):
        """Generates embeddings for all templates and stores them in ChromaDB."""
        logger.info("Initializing ChromaDB with template embeddings...")
        
        # Check if templates already exist in Chroma
        existing = self.collection.get()
        existing_ids = existing.get("ids", [])
        
        ids_to_add = []
        documents = []
        embeddings = []
        metadatas = []

        for template_id, template in self.templates.items():
            if template_id in existing_ids:
                continue

            text_to_embed = template.get_searchable_text()
            embedding = generate_embedding(text_to_embed)
            
            ids_to_add.append(template_id)
            documents.append(text_to_embed)
            embeddings.append(embedding)
            metadatas.append({
                "template_id": template_id,
                "template_name": template.template_name,
                "domain": "Retail Analytics"
            })

        if ids_to_add:
            self.collection.add(
                ids=ids_to_add,
                embeddings=embeddings,
                documents=documents,
                metadatas=metadatas
            )
            logger.info(f"Added {len(ids_to_add)} templates to ChromaDB.")
        else:
            logger.info("ChromaDB is already up-to-date with current templates.")

template_repo = TemplateRepository()
