from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

class QueryRequest(BaseModel):
    question: str = Field(..., description="The natural language question from the user.")

class QueryResponse(BaseModel):
    question: str
    selected_template: str
    confidence: float
    entities: Dict[str, Any]
    generated_sql: str
    results: List[Dict[str, Any]]
    error: Optional[str] = None

class TemplateSelection(BaseModel):
    template_id: str = Field(description="The ID of the selected template.")
    confidence: float = Field(description="Confidence score between 0.0 and 1.0.")
    reasoning: str = Field(description="Explanation for why this template was selected.")

class EntityExtraction(BaseModel):
    filters: Dict[str, Any] = Field(description="Extracted filter values. Keys match the dimension names.")
    metrics: List[str] = Field(description="Extracted metric names.")
