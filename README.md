# Semantic Analytics Engine

An enterprise-grade, production-ready semantic analytics engine that uses natural language to query a PostgreSQL database. 

Instead of traditional, hallucination-prone NL-to-SQL, this project uses a deterministic approach: **Semantic Template Retrieval**. It guarantees structural correctness and database safety by matching user questions to pre-approved analytical templates stored in a vector database, then using LLMs strictly for entity extraction and parameter binding.

## Core Features

* **Semantic Routing:** Uses ChromaDB to route questions to the correct SQL template based on semantic similarity.
* **Controlled LLM Usage:** Uses Azure OpenAI strictly for reasoning (template selection) and parsing (entity extraction), never for writing raw SQL.
* **Decoupled Business Logic:** A metric resolver maps semantic concepts (like "revenue") to SQL aggregates (`SUM(total_amount)`).
* **Secure Execution:** SQLAlchemy is used to parameterize and execute queries securely against PostgreSQL.
* **Modern Stack:** Built with Python 3.12, FastAPI, Pydantic, and ChromaDB.

## Architecture

![Architecture](docs/architecture.md)

## Tech Stack

* **Backend:** Python 3.12, FastAPI, Pydantic, SQLAlchemy
* **Database:** PostgreSQL
* **Vector DB:** ChromaDB
* **LLM / Embeddings:** Azure OpenAI

## Setup Instructions

### 1. Prerequisites
- Python 3.12+
- PostgreSQL server running locally or accessible.

### 2. Environment Variables
Create a `.env` file in the root directory based on the following template:

```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/retail_analytics

# Azure OpenAI Setup
AZURE_OPENAI_ENDPOINT=your endpoint
AZURE_OPENAI_API_KEY=your_api_key_here
AZURE_OPENAI_API_KEY_TEXT_EMBEDDING=your_embedding_api_key_here
AZURE_OPENAI_API_VERSION=2024-12-01-preview

# Deployments
AZURE_DEPLOYMENT_CHAT=deployment_name
AZURE_DEPLOYMENT_EMBEDDING=text-embedding-ada-002
```

### 3. Installation

Install the required Python packages:

```bash
pip install -r requirements.txt
```

### 4. Database Setup & Data Generation

Run the script to create the database schema and populate it with synthetic data.

```bash
python scripts/generate_data.py
```

### 5. Running the API Server

Start the FastAPI application using Uvicorn:

```bash
uvicorn app.main:app --reload
```

The server will start at `http://127.0.0.1:8000`. You can access the Swagger UI documentation at `http://127.0.0.1:8000/docs`.

### 6. Example Query

Send a POST request to `/api/v1/query`:

```json
{
  "question": "Which items generated the most sales in Bangalore last quarter?"
}
```

## Project Structure

* `app/api/`: FastAPI endpoint routing.
* `app/core/`: Configuration and settings.
* `app/domain/`: Pydantic models and core domain objects.
* `app/infrastructure/`: Database connections (PostgreSQL and ChromaDB) and repositories.
* `app/services/`: Business logic, LLM interaction, metric resolution, and SQL building.
* `app/templates/`: JSON configurations for SQL templates and metrics.
* `docs/`: Architecture documentation.
* `scripts/`: Database schema and synthetic data generation.
* `tests/`: Unit testing strategy and future test cases.
