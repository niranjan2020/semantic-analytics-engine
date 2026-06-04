import logging
from typing import List
from app.infrastructure.template_repo import template_repo
from app.domain.templates import SQLTemplate
from app.services.embedding import generate_embedding

logger = logging.getLogger(__name__)

def retrieve_top_templates(query: str, top_k: int = 5) -> List[SQLTemplate]:
    """Retrieves the top-k most relevant SQL templates for a given query."""
    logger.info(f"Retrieving top {top_k} templates for query: '{query}'")
    
    query_embedding = generate_embedding(query)
    
    results = template_repo.collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, len(template_repo.templates))
    )
    
    top_templates = []
    if results and "ids" in results and results["ids"]:
        # results["ids"] is a list of lists, e.g., [['top_products', 'revenue_by_dimension']]
        for template_id in results["ids"][0]:
            template = template_repo.get_template(template_id)
            if template:
                top_templates.append(template)
                
    logger.info(f"Retrieved {len(top_templates)} templates.")
    return top_templates
