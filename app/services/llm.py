import json
from langchain_openai import AzureChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from pydantic import ValidationError
from typing import List

from app.core.config import settings
from app.domain.templates import SQLTemplate
from app.domain.models import TemplateSelection, EntityExtraction

def get_chat_model() -> AzureChatOpenAI:
    return AzureChatOpenAI(
        azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
        api_key=settings.AZURE_OPENAI_API_KEY,
        azure_deployment=settings.AZURE_DEPLOYMENT_CHAT,
        api_version=settings.AZURE_OPENAI_API_VERSION,
        model_kwargs={"response_format": {"type": "json_object"}}
    )

TEMPLATE_SELECTION_PROMPT = """
You are an expert AI data architect. Your task is to select the BEST matching SQL template for a user's question.
You MUST output a valid JSON object matching this schema:
{{
    "template_id": "string",
    "confidence": "float between 0.0 and 1.0",
    "reasoning": "string"
}}

User Question: {question}

Available Templates:
{templates_context}

Analyze the user's question, check the available templates, their description and sample queries.
Select the one that can best answer the question.
If none apply, pick the closest one with a low confidence score (< 0.5).
"""

ENTITY_EXTRACTION_PROMPT = """
You are an expert AI data analyst. Your task is to extract relevant filters (dimensions) and metrics from the user's question, based on the selected template's capabilities.
You MUST output a valid JSON object matching this schema:
{{
    "filters": {{
        "dimension_name": "extracted_value", ...
    }},
    "metrics": ["metric_name1", ...]
}}

User Question: {question}

Selected Template ID: {template_id}
Supported Dimensions: {supported_dimensions}
Supported Metrics: {supported_metrics}

Rules:
1. Only extract filters for dimensions listed in 'Supported Dimensions'. 
2. Only extract metrics listed in 'Supported Metrics'. If none explicitly stated, infer the default/best metric (e.g., 'revenue', 'order_count').
3. For periods (e.g., Q1, last month, 2025), normalize them or extract as strings to be handled by the SQL builder.
4. Output valid JSON.

JSON Output:
"""

def select_best_template(question: str, candidate_templates: List[SQLTemplate]) -> TemplateSelection:
    llm = get_chat_model()
    
    templates_context = ""
    for t in candidate_templates:
        templates_context += f"- ID: {t.template_id} | Name: {t.template_name} | Description: {t.description} | Sample Queries: {', '.join(t.sample_queries)}\n"
        
    prompt = ChatPromptTemplate.from_template(TEMPLATE_SELECTION_PROMPT)
    messages = prompt.format_messages(question=question, templates_context=templates_context)
    
    response = llm.invoke(messages)
    
    try:
        data = json.loads(response.content)
        return TemplateSelection(**data)
    except (json.JSONDecodeError, ValidationError) as e:
        # Fallback in case of parsing error
        return TemplateSelection(
            template_id=candidate_templates[0].template_id if candidate_templates else "",
            confidence=0.0,
            reasoning=f"Error parsing LLM response: {str(e)}"
        )

def extract_entities(question: str, template: SQLTemplate) -> EntityExtraction:
    llm = get_chat_model()
    
    prompt = ChatPromptTemplate.from_template(ENTITY_EXTRACTION_PROMPT)
    messages = prompt.format_messages(
        question=question,
        template_id=template.template_id,
        supported_dimensions=", ".join(template.supported_dimensions),
        supported_metrics=", ".join(template.supported_metrics)
    )
    
    response = llm.invoke(messages)
    
    try:
        data = json.loads(response.content)
        return EntityExtraction(**data)
    except (json.JSONDecodeError, ValidationError):
        return EntityExtraction(filters={}, metrics=[])
