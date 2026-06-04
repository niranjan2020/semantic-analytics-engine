# Unit Test Strategy: Semantic Analytics Engine

Testing an AI-powered pipeline requires a mix of deterministic unit tests, integration tests with mocks, and evaluation sets for the LLM behavior.

## 1. Deterministic Unit Tests

These tests do not involve an LLM or Vector DB. They are fast and run on every commit.

### Metric Resolver (`test_metric_resolver.py`)
*   **Goal:** Ensure semantic metrics map to correct SQL fragments.
*   **Cases:**
    *   Valid metric (e.g., "revenue" maps to "SUM(...)").
    *   Fallback logic (e.g., unknown metric defaults to "COUNT(*)").
    *   Invalid metrics configuration handling.

### SQL Builder (`test_sql_builder.py`)
*   **Goal:** Ensure parameter injection is safe and the generated SQL matches the template logic.
*   **Cases:**
    *   Generate SQL with one filter (e.g., `city="Bangalore"`).
    *   Generate SQL with multiple filters.
    *   Ensure parameters are dicts meant for SQLAlchemy binding, not string interpolations.
    *   Handle `{dimension_clause}` replacement correctly.

### Template Repository (`test_template_repo.py`)
*   **Goal:** Ensure registry loads and parses templates correctly.
*   **Cases:**
    *   Valid JSON loads correctly.
    *   Pydantic validation fails on missing fields.
    *   `get_template()` returns the correct instance or None.

## 2. Integration Tests (with Mocks)

### API Endpoints (`test_api.py`)
*   **Goal:** Test the `POST /query` endpoint flow.
*   **Setup:** 
    *   Use FastAPI's `TestClient`.
    *   Mock `retrieve_top_templates` to return a fixed template.
    *   Mock `select_best_template` to return a fixed selection.
    *   Mock `extract_entities` to return predefined entities.
    *   Mock the database `Session` to return dummy row data.
*   **Cases:**
    *   200 OK with expected JSON structure.
    *   404 when no templates match.
    *   500 when database fails.

## 3. Component Tests (External Dependencies)

These tests require an active connection to external services (or local emulators).

### ChromaDB Retrieval (`test_retrieval.py`)
*   **Goal:** Ensure vector search returns relevant templates.
*   **Setup:** Use an ephemeral in-memory ChromaDB instance for testing.
*   **Cases:**
    *   Index 3 distinct templates.
    *   Query with a question strongly related to Template A. Ensure Template A is the top result.

### LLM Services (`test_llm.py`) - Optional/Manual Evaluation
*   **Goal:** Evaluate prompt effectiveness. Since LLMs are non-deterministic, we use assertions on the structure and logical correctness rather than exact string matching.
*   **Setup:** Requires active OpenAI/Azure connection.
*   **Cases:**
    *   *Template Selection:* Pass a known question and ensure the returned JSON has `template_id` and a float `confidence`.
    *   *Entity Extraction:* Pass "Sales in Bangalore in 2025" and ensure the returned JSON contains `{"city": "Bangalore"}` in filters.

## Testing Tools
*   `pytest` as the test runner.
*   `pytest-asyncio` for async endpoints (if any).
*   `pytest-mock` or `unittest.mock` for mocking LLMs and Database connections.
*   `TestClient` from FastAPI for endpoint testing.
