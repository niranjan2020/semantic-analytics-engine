# Architecture: Semantic Analytics Engine

This document outlines the architecture for the Semantic Analytics Engine, demonstrating a controlled, enterprise-grade approach to natural language analytics.

## Multi-Stage Processing Pipeline

Instead of relying on raw Natural Language-to-SQL (which is prone to hallucinations and syntax errors), this engine utilizes a structured pipeline:

```mermaid
flowchart TD
    User([User Question]) --> API[FastAPI Endpoint: POST /query]
    
    subgraph Semantic Retrieval
        API --> embed[Embedding Service<br>Azure OpenAI]
        embed --> Chroma[(ChromaDB)]
        Chroma -. Top 5 Templates .-> retrieve[Template Retrieval Service]
    end
    
    subgraph LLM Processing [LLM Agent via Azure OpenAI]
        retrieve --> Select[Template Selection]
        Select -->|Selected Template ID| Extract[Entity Extraction]
    end
    
    subgraph SQL Generation
        Extract -. Extracted Entities .-> Resolver[Metric Resolver]
        Resolver -. Resolved Metrics .-> Builder[Safe SQL Builder]
    end
    
    subgraph Database Execution
        Builder -. Parameterized Query .-> PG[(PostgreSQL)]
    end
    
    PG --> Format[Response Formatter]
    Format --> Output([JSON Response])
```

## Core Components

1. **Vector Database (ChromaDB)**
   * Stores embeddings of our approved SQL templates.
   * Embeddings are generated from a rich text representation of the template (Name, Description, Business Purpose, Sample Queries, Dimensions, and Metrics).

2. **Template Selection**
   * Takes the Top-K templates retrieved from ChromaDB.
   * Prompts the LLM to pick the *single best* template that answers the user's question, returning structured JSON with a reasoning and confidence score.

3. **Entity Extraction**
   * Uses the expected dimensions/filters of the selected template to prompt the LLM to extract specific values from the user's question (e.g., `city: "Bangalore"`).

4. **Metric Resolver**
   * Maps abstract metric names (e.g., `revenue`) to their concrete SQL definitions (e.g., `SUM(total_amount)`). This isolates business logic from the routing logic.

5. **Safe SQL Builder**
   * Combines the base template, resolved metrics, and extracted entity filters.
   * Leverages parameterized queries to guarantee immunity to SQL injection. No string concatenation of user-provided values.
