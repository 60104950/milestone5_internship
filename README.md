# Milestone 5 - RAG Chat System with Database & Session Management

## Overview

A full-stack RAG (Retrieval-Augmented Generation) chat application with persistent session management, conversation history tracking, and database storage using SQLite and SQLAlchemy. Built with FastAPI backend and follows MVC architecture pattern.

## Architecture

```
milestone5/
├── config/           # Configuration constants
├── controller/       # Business logic layer
│   ├── document_service.py    # Document reading/chunking
│   ├── llm_service.py         # LLM interactions
│   ├── process.py             # Main orchestration
│   └── rag_service.py         # Vector store operations
├── model/           # Database layer
│   ├── crud_operations.py     # CRUD operations
│   └── db_connection.py       # SQLAlchemy models
├── view/            # API endpoints
│   └── app.py                 # FastAPI application
├── resources/       # Documents & vector store
└── frontend.html    # Web interface
```

## Prerequisites

- Python 3.8+
- Ollama with models:
  - `llama2` (LLM)
  - `nomic-embed-text` (embeddings)
- Required packages:
  ```bash
  pip install fastapi uvicorn pydantic sqlalchemy langchain-community chromadb ollama
  ```

## Running the Application

```bash
uvicorn view.app:app --reload
```

Access at: `http://localhost:8000`  
API docs: `http://localhost:8000/docs`

## Database Schema

### ChatSession Table
- `session_id` (Primary Key)
- `create_at` (timestamp)
- `last_active` (timestamp)
- `summary` (text)

### ChatMessages Table
- `id` (Primary Key)
- `session_id` (Foreign Key)
- `role` (user/assistant/system)
- `content` (message text)
- `timestamp`
- `context_metadata` (JSON)
- `document_references` (JSON)

## API Endpoints

### 1. Root Endpoint
**GET** `/`

Basic health check.

**Response:**
```json
{
  "message": "Hello, World!"
}
```

---

### 2. Index Documents
**POST** `/index`

Indexes documents into the vector store for RAG retrieval.

**Request Body:**
```json
{
  "document_name": "sample_document.txt"
}
```

**Response:**
```json
{
  "message": "Documents indexed successfully."
}
```

**Process:**
1. Reads document from `resources/` folder
2. Chunks by headers (uppercase lines)
3. Creates embeddings using `nomic-embed-text`
4. Stores in ChromaDB at `resources/chroma_db_storage`

---

### 3. Search Documents
**POST** `/search`

Searches for relevant documents using semantic similarity.

**Request Body:**
```json
{
  "query": "What are gaming platforms?"
}
```

**Response:**
```json
{
  "response": {
    "Document 1": "content...",
    "Document 2": "content...",
    "Document 3": "content...",
    "Document 4": "content...",
    "Document 5": "content..."
  }
}
```

---

### 4. Ask Question (Stateless RAG)
**POST** `/ask`

Simple RAG query without session management.

**Request Body:**
```json
{
  "query": "What is mentioned about gaming?"
}
```

**Response:**
```json
{
  "response": {
    "Document 1": "retrieved content...",
    "Document 2": "retrieved content...",
    "LLM Response": "Generated answer based on context..."
  }
}
```

---

### 5. Chat (With Session Management) ⭐
**POST** `/chat`

Main chat endpoint with conversation history and RAG context.

**Request Body:**
```json
{
  "session_id": "abc123-def456-ghi789",
  "query": "Tell me about gaming platforms"
}
```

**Response:**
```json
{
  "session_id": "abc123-def456-ghi789",
  "response": {
    "answer": "Based on the context and our conversation...",
    "retrieved_documents": {
      "Document 1": "content...",
      "Document 2": "content..."
    },
    "document_references": ["Document 1", "Document 2"],
    "chat_history_length": 5
  }
}
```

**Features:**
- Auto-generates `session_id` if not provided (first-time users)
- Stores user message in database
- Retrieves last 5 messages from conversation history
- Gets relevant documents from vector store
- Generates context-aware response using LLM
- Stores assistant response with metadata

---

### 6. Get Chat History
**GET** `/history/{session_id}`

Retrieves all messages from a chat session.

**Request:**
```bash
curl http://localhost:8000/history/abc123-def456-ghi789
```

**Response:**
```json
{
  "session_id": "abc123-def456-ghi789",
  "history": [
    {
      "role": "user",
      "content": "What is gaming?",
      "timestamp": "2026-01-21T10:30:00"
    },
    {
      "role": "assistant",
      "content": "Gaming refers to...",
      "timestamp": "2026-01-21T10:30:05"
    }
  ]
}
```

---

### 7. Summarize Session
**POST** `/summarize/{session_id}`

Generates an AI summary of the entire conversation.

**Request:**
```bash
curl -X POST http://localhost:8000/summarize/abc123-def456-ghi789
```

**Response:**
```json
{
  "session_id": "abc123-def456-ghi789",
  "summary": "The conversation covered topics including gaming platforms, technology evolution, and user preferences for console gaming."
}
```

---

### 8. Get All Sessions
**GET** `/sessions`

Lists all chat sessions in the database.

**Response:**
```json
{
  "sessions": [
    {
      "session_id": "abc123-def456-ghi789",
      "create_at": "2026-01-21T10:00:00",
      "last_active": "2026-01-21T11:30:00",
      "summary": "Discussion about gaming"
    }
  ]
}
```

---

### 9. Get All Messages
**GET** `/messages`

Retrieves all messages from all sessions (for admin/debugging).

**Response:**
```json
{
  "messages": [
    {
      "id": 1,
      "session_id": "abc123",
      "role": "user",
      "content": "Hello",
      "timestamp": "2026-01-21T10:00:00"
    }
  ]
}
```

---

## Key Features

### 1. **Session Management**
- Unique session IDs for each conversation
- Persistent storage in SQLite database
- Automatic session creation
- Last active timestamp tracking

### 2. **Conversation History**
- Stores all user and assistant messages
- Retrieves last 5 messages for context
- Timestamp tracking for all messages

### 3. **RAG Integration**
- Semantic search using ChromaDB
- Document embeddings with `nomic-embed-text`
- Top-5 relevant document retrieval
- Context-aware responses

### 4. **LLM Features**
- Context-aware conversations with history
- Professional prompt engineering
- Conversation summarization
- Multiple response modes (simple query vs. chat)

### 5. **CORS Support**
- Configured for frontend access
- Allows all origins (can be restricted in production)

## Configuration

**File:** `config/constants.py`

```python
MODEL_NAME_Indexing = "nomic-embed-text"
MODEL_NAME = "llama2"
COLLECTION_NAME = "rag_docs"
SEARCH_K = 5
```

## Usage Flow

### First-Time User (New Session)

1. **Index documents** (one-time setup):
```bash
curl -X POST http://localhost:8000/index \
  -H "Content-Type: application/json" \
  -d '{"document_name": "sample_document.txt"}'
```

2. **Start chatting** (no session_id needed):
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "What is gaming?"}'
```

Response will include a new `session_id`.

3. **Continue conversation** (use returned session_id):
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "abc123-def456-ghi789",
    "query": "Tell me more about consoles"
  }'
```

### Returning User

Use your existing `session_id` to continue previous conversations.

## Frontend

A simple HTML interface is provided in `frontend.html` for testing the chat functionality.

## Database

- **Type:** SQLite
- **Location:** `chat_database.db` (root of milestone5)
- **ORM:** SQLAlchemy
- **Relationships:** One-to-many (Session → Messages)
- **Cascade Delete:** Deleting a session removes all its messages

## Error Handling

- File not found during indexing returns error message
- Invalid session IDs create new sessions
- Database errors are handled by SQLAlchemy transactions

## Development Notes

### MVC Architecture
- **Model:** Database operations (CRUD, connection)
- **View:** API endpoints (FastAPI routes)
- **Controller:** Business logic (RAG, LLM, documents)

### Service Layer
- `document_service.py`: File I/O and chunking
- `rag_service.py`: Vector store operations
- `llm_service.py`: LLM interactions and prompts
- `process.py`: Orchestrates all services

## Testing Examples

### Python Requests
```python
import requests

# Start a new chat
response = requests.post(
    "http://localhost:8000/chat",
    json={"query": "What is gaming?"}
)
session_id = response.json()["session_id"]

# Continue conversation
response = requests.post(
    "http://localhost:8000/chat",
    json={
        "session_id": session_id,
        "query": "What about PC gaming?"
    }
)

# Get history
response = requests.get(f"http://localhost:8000/history/{session_id}")
print(response.json())
```

## Troubleshooting

1. **Ollama not running:**
   ```bash
   ollama serve
   ollama pull llama2
   ollama pull nomic-embed-text
   ```

2. **Database locked:** Close other connections or delete `chat_database.db` to reset

3. **Vector store not found:** Run `/index` endpoint first

4. **CORS errors:** Check middleware configuration in `app.py`
