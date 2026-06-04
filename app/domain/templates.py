from typing import List
from pydantic import BaseModel

class SQLTemplate(BaseModel):
    template_id: str
    template_name: str
    description: str
    business_purpose: str
    sample_queries: List[str]
    supported_metrics: List[str]
    supported_dimensions: List[str]
    sql_template: str

    def get_searchable_text(self) -> str:
        """Combines fields for semantic embedding generation."""
        return (
            f"Template Name: {self.template_name}\n"
            f"Description: {self.description}\n"
            f"Business Purpose: {self.business_purpose}\n"
            f"Sample Queries: {', '.join(self.sample_queries)}\n"
            f"Supported Metrics: {', '.join(self.supported_metrics)}\n"
            f"Supported Dimensions: {', '.join(self.supported_dimensions)}"
        )
