import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import Any, Dict

from app.domain.models import QueryRequest, QueryResponse
from app.infrastructure.database import get_db
from app.infrastructure.template_repo import template_repo
from app.services.retrieval import retrieve_top_templates
from app.services.llm import select_best_template, extract_entities
from app.services.sql_builder import build_sql

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/query", response_model=QueryResponse)
def query_analytics(request: QueryRequest, db: Session = Depends(get_db)):
    """
    Main endpoint for the Semantic Analytics Engine.
    Processes a natural language question and returns data.
    """
    question = request.question
    logger.info(f"Processing query: {question}")
    
    try:
        # 1. Retrieve top matching templates
        top_templates = retrieve_top_templates(question, top_k=3)
        if not top_templates:
            raise HTTPException(status_code=404, detail="No suitable analytics templates found.")
            
        # 2. Select the best template using LLM
        selection = select_best_template(question, top_templates)
        if selection.confidence < 0.5:
            logger.warning(f"Low confidence template selection: {selection.confidence}")
            # Could return a friendly message here, but we proceed for demonstration
            
        selected_template = template_repo.get_template(selection.template_id)
        if not selected_template:
             raise HTTPException(status_code=500, detail="Selected template not found in registry.")
             
        logger.info(f"Selected Template: {selected_template.template_name} with confidence {selection.confidence}")
             
        # 3. Extract entities (filters & metrics)
        extraction = extract_entities(question, selected_template)
        logger.info(f"Extracted Entities: {extraction}")
        
        # 4. Build SQL
        sql_query, params = build_sql(selected_template, extraction.filters, extraction.metrics)
        
        # 5. Execute Query
        logger.info(f"Executing query with params: {params}")
        result = db.execute(text(sql_query), params)
        
        # Fetch results and map to dict
        columns = result.keys()
        rows = result.fetchall()
        
        # Handle cases where sqlalchemy returns Row objects that need explicit conversion to dict
        data = []
        for row in rows:
            # Check if row is a tuple-like object (SQLAlchemy 2.x Row) and convert
            # A safe way in SQLAlchemy 2.0 is to use `row._mapping` or dict(zip)
            if hasattr(row, '_mapping'):
                data.append(dict(row._mapping))
            else:
                data.append(dict(zip(columns, row)))
            
        return QueryResponse(
            question=question,
            selected_template=selected_template.template_id,
            confidence=selection.confidence,
            entities=extraction.filters,
            generated_sql=sql_query,
            results=data
        )
        
    except Exception as e:
        logger.error(f"Error processing query: {str(e)}", exc_info=True)
        return QueryResponse(
            question=question,
            selected_template="error",
            confidence=0.0,
            entities={},
            generated_sql="",
            results=[],
            error=str(e)
        )
