# Hobbyst Decals RAG Service

A production-ready RAG (Retrieval-Augmented Generation) service for customer support using LangGraph and Groq.

## Project Structure

```
src/
├── config/          # Configuration management
├── database/        # Database operations and connection pooling
├── embeddings/      # Embedding models and LLM services
├── rag/            # RAG workflow, retrieval, and prompts
├── memory/         # Chat history and conversation memory
└── api/            # FastAPI routes and models

scripts/            # Utility scripts for data ingestion
tests/             # Unit and integration tests
data/              # Source documents
```

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure environment variables in `.env`:
```
DATABASE_URL=your_postgres_url
GROQ_API_KEY=your_groq_api_key
EMBEDDING_MODEL=tazarov/all-minilm-l6-v2-f32
LLM_MODEL=llama-3.1-8b-instant
TOP_K=4
```

3. Run data ingestion:
```bash
python scripts/data_ingestion.py
```

4. Start the service:
```bash
python main.py
```

5. Start Streamlit frontend:
```bash
streamlit run streamlit_app.py
```

## API Endpoints

- `POST /ask` - Ask questions to the RAG system
- `GET /history/{user_id}/{session_id}` - Get conversation history

## Features

- Modular architecture with clear separation of concerns
- Connection pooling for database operations
- Conversation memory with chat history
- LangGraph workflow for complex RAG operations
- Simple query bypass for greetings
- Error handling and graceful degradation