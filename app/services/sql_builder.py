import logging
from typing import Dict, Any, Tuple
from app.domain.templates import SQLTemplate
from app.services.metric_resolver import metric_resolver

logger = logging.getLogger(__name__)

def build_sql(template: SQLTemplate, entities: Dict[str, Any], metrics: list[str]) -> Tuple[str, Dict[str, Any]]:
    """
    Safely builds the SQL query and parameters for SQLAlchemy.
    """
    logger.info(f"Building SQL for template {template.template_id} with metrics {metrics} and filters {entities}")
    
    # 1. Resolve Metrics (Take the first one for simplicity, or default to revenue if none)
    target_metric = metrics[0] if metrics else "revenue"
    if target_metric not in template.supported_metrics:
        logger.warning(f"Metric {target_metric} not supported by template {template.template_id}. Using first supported.")
        target_metric = template.supported_metrics[0] if template.supported_metrics else "revenue"
        
    metric_sql = metric_resolver.resolve(target_metric)
    
    # 2. Build Where Clause and Parameters
    where_clauses = []
    params = {}
    
    dimension_clause = ""
    
    for key, value in entities.items():
        if key in template.supported_dimensions:
            # Special handling for dimension parameter if this is a 'revenue_by_dimension' template
            if template.template_id == "revenue_by_dimension" and not dimension_clause:
                # We need to map the semantic dimension to an actual column
                # This is simplified. In a real scenario, we might need a DimensionResolver
                if key == "city": dimension_clause = "c.city"
                elif key == "category": dimension_clause = "p.category"
                elif key == "brand": dimension_clause = "p.brand"
                elif key == "state": dimension_clause = "c.state"
            else:
                # Add to where clause
                param_name = f"param_{key}"
                # Mapping logical names to table aliases
                if key in ["city", "state"]:
                    where_clauses.append(f"c.{key} = :{param_name}")
                elif key in ["category", "brand"]:
                    where_clauses.append(f"p.{key} = :{param_name}")
                elif key == "period":
                    # Very simplified period handling. Ideally an NLP library parses dates.
                    if str(value).upper() == "Q1":
                        where_clauses.append(f"EXTRACT(QUARTER FROM o.order_date) = 1")
                    elif "last quarter" in str(value).lower():
                        where_clauses.append(f"o.order_date >= date_trunc('quarter', current_date - interval '3 months') AND o.order_date < date_trunc('quarter', current_date)")
                    # if period is not handled nicely, just ignore to prevent SQL errors
                    continue
                    
                params[param_name] = value

    where_sql = " AND ".join(where_clauses)
    if where_sql:
        where_sql = f"WHERE {where_sql}"
        
    # If the template requires {dimension_clause} but none was found in entities, default to something
    if template.template_id == "revenue_by_dimension" and not dimension_clause:
        dimension_clause = "p.category" # fallback

    # 3. Format the SQL Template
    final_sql = template.sql_template.format(
        metric_clause=metric_sql,
        where_clause=where_sql,
        dimension_clause=dimension_clause if "{dimension_clause}" in template.sql_template else ""
    )
    
    logger.info(f"Generated SQL: {final_sql}")
    return final_sql, params
