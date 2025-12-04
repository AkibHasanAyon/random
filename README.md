# Antigravity RAG CRM Chatbot

A production-grade CRM chatbot RAG pipeline in Python that integrates with your existing Django backend.

## Features

- **RAG Pipeline**: Fast, accurate retrieval using OpenAI Embeddings and Qdrant.
- **Multi-format Ingestion**: Supports PDF, DOCX, CSV, TXT.
- **Conversational Agent**: Human-like CRM assistant that handles bookings and payments.
- **Backend Integration**: Connects to your existing Django API for slots, bookings, and payments.
- **Secure**: Uses environment variables for all credentials.

## Setup

1.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Environment Variables**:
    Copy `.env.example` to `.env` and fill in your credentials.
    ```bash
    cp .env.example .env
    ```

3.  **Run the API Server** (Optional standalone mode):
    ```bash
    uvicorn antigravity_rag.api:app --reload --port 8000
    ```

4.  **Integration**:
    Import the package in your backend:
    ```python
    from antigravity_rag import get_response, ingest_and_index

    # In your view:
    response = get_response(session_id="user123", message="I want to book an appointment")
    print(response['reply_text'])
    ```

## Configuration

- **QDRANT_URL**: Set in `.env`.
- **OPENAI_API_KEY**: Set in `.env`.
- **BACKEND_BASE_URL**: URL of your running Django backend (e.g., `http://localhost:8000`).

## Testing

Run unit tests:
```bash
pytest tests/
```
