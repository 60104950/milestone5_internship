import uuid
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from controller import process
from model.crud_operations import CRUD

# Create FastAPI app instance
app = FastAPI()

# Add CORS middleware to allow frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class User(BaseModel):
    name: str
    age: int

class QueryRequest(BaseModel):
    query: str

class chatRequest(BaseModel):
    session_id: Optional[str] = None
    query: str

class indexRequest(BaseModel):
    document_name: Optional[str] = "sample_document.txt"

# Root endpoint
@app.get("/")
def read_root():
    return {"message": "Hello, World!"}

# Simple GET endpoint with path parameter
@app.get("/greet/{name}")
def greet_user(name: str):
    return {"greeting": f"Hello, {name}!"}

# GET endpoint with query parameter
@app.get("/items")
def get_items(skip: int = 0, limit: int = 10):
    return {"skip": skip, "limit": limit}

# POST endpoint with request body
@app.post("/users")
def create_user(user: User):
    return {"user": user}

# POST endpoint to process user query
@app.post("/ask")
def ask_question(request: QueryRequest):
    response = process.ask(request.query)
    return {"response": response}

# preprocess and index documents.
@app.post("/index")
def index_documents(request: indexRequest):
    documents_text = process.readdocument(f"./resources/{request.document_name}")
    if documents_text is None:
        return {"error": "The specified file was not found."}
    process.index_documents(documents_text, request.document_name)# type: ignore
    return {"message": "Documents indexed successfully."}


# accept a query, return relevant documents.
@app.post("/search")
def search_documents(request: QueryRequest):
    response = process.retrieve_relevant_documents(request.query)
    return {"response": response}

# accepts a new user message, stores it, retrieves context from history + RAG, then calls the LLM.
@app.post("/chat")
def chat(request: chatRequest):
    # Generate session_id if not provided (first time user)
    session_id = request.session_id if request.session_id else generate_session_id()
    print(f"Session ID: {session_id}")
    
    # Call chat_with_history with CRUD instance
    response = process.chat_with_history(session_id, request.query)
    
    return {
        "session_id": session_id,
        "response": response
    }

@app.get("/history/{session_id}")
def get_history(session_id: str):
    history = process.get_history(session_id)
    return {"session_id": session_id, "history": history}

@app.post("/summarize/{session_id}")
def summarize_session(session_id: str):
    summary = process.summarize_session(session_id)
    return {"session_id": session_id, "summary": summary}

@app.get("/sessions")
def get_message_sessions():
    crud = CRUD()
    sessions = crud.get_all_sessions()
    return {"sessions": sessions}

@app.get("/messages")
def get_all_messages():
    crud = CRUD()
    messages = crud.get_all_messages()
    return {"messages": messages}

def generate_session_id():
    """Generate a unique session ID"""
    return str(uuid.uuid4())[:25]

# Run with: uvicorn view.app:app --reload