# RAG Backend

FastAPI backend with document ingestion and conversational RAG.

**Stack:** FastAPI, Qdrant, Redis, SQLite, fastembed (`bge-small-en-v1.5`, runs on CPU), Groq LLM.

## Setup

```bash
docker run -d -p 6333:6333 qdrant/qdrant
docker run -d -p 6379:6379 redis

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # add your LLM_API_KEY
uvicorn app.main:app --reload
```

API docs: http://localhost:8000/docs

## API

### 1. Document ingestion: `POST /documents`

`chunking_strategy` is `fixed` (500 characters, 50 overlap) or `sentence` (whole sentences, up to 500 characters).

```bash
curl -X POST http://localhost:8000/documents \
  -F "file=@sample.pdf" -F "chunking_strategy=sentence"
```

### 2. Conversational RAG: `POST /chat`

Use the same `session_id` to continue a conversation.

```bash
curl -X POST http://localhost:8000/chat -H "Content-Type: application/json" \
  -d '{"session_id": "u1", "message": "What is this document about?"}'

curl -X POST http://localhost:8000/chat -H "Content-Type: application/json" \
  -d '{"session_id": "u1", "message": "Book an interview. I am Amisha, amisha@example.com, 2027-01-15 at 14:00"}'
```

## How it works

- **Ingestion:** extract text, chunk, embed, store vectors in Qdrant and metadata in SQLite.
- **Chat:** load history from Redis, rewrite follow-ups into standalone queries, retrieve chunks, call the LLM.
- **Booking:** the LLM collects name, email, date and time across turns, then calls a `book_interview` tool. Arguments are validated before saving to SQLite.
