from model.crud_operations import CRUD
from controller import document_service, rag_service, llm_service

# Expose functions from services for backward compatibility
index_documents = rag_service.index_documents
retrieve_relevant_documents = rag_service.retrieve_relevant_documents
query = llm_service.query
readdocument = document_service.readdocument


def ask(user_query:str)-> dict:
    """
    Orchestrates RAG pipeline: retrieves documents and queries LLM.

    Args:
        user_query (str): The user's question.
    Returns:
        dict: Dictionary containing retrieved documents and LLM response.
    """
    retrieved_docs = rag_service.retrieve_relevant_documents(user_query)
    query_output = llm_service.query(user_query, retrieved_docs)

    print("=" * 50)
    print("RETRIEVED DOCUMENTS:")
    print("=" * 50)
    response = {}
    for i, doc in enumerate(retrieved_docs.values(), 1):
        print(f"Document {i}: {doc}")
        response[f"Document {i}"] = doc

    print("\n" + "=" * 50)
    print("LLM RESPONSE:")
    print("=" * 50)
    print(query_output["response"])
    print(query_output["response"]["message"]["content"])
    response["LLM Response"] = query_output["response"]["message"]["content"]
    return response


def chat_with_history(session_id: str, user_query: str):
    """
    Manages full chat session with history, RAG context, and LLM interaction.

    Args:
        session_id (str): Unique identifier for the chat session.
        user_query (str): The user's message/question.
    Returns:
        dict: Dictionary containing answer, retrieved documents, and metadata.
    """
    crud = CRUD()
    # Step 1: Check if session exists, create if not
    session = crud.get_session_by_id(session_id)
    if not session:
        session = crud.create_session(session_id, summary="New chat session")
        print(f"Created new session: {session_id}")
    else:
        # Update last_active timestamp
        crud.update_session(session_id)
        print(f"Using existing session: {session_id}")
    
    # Step 2: Store user message
    user_message = crud.create_message(
        session_id=session_id,
        role="user",
        content=user_query
    )
    print(f"Stored user message: {user_message.id}")
    
    # Step 3: Retrieve chat history (last 5 messages for context)
    chat_history = crud.get_messages_by_session(session_id)
    
    # Step 4: Get relevant documents from RAG
    retrieved_docs = rag_service.retrieve_relevant_documents(user_query)
    doc_references = list(retrieved_docs.keys())  # Store which documents were used
    
    llm_response = llm_service.chat_with_context(user_query, retrieved_docs, chat_history)
    
    # Step 6: Store assistant response in JSON format as requested
    response = llm_response
    
    assistant_message = crud.update_message(
        message_id=user_message.id, # type: ignore
        content=response,
        context_metadata={"model": "llm_model","user_query": user_query, "history_length": len(chat_history)},
    )
    print(f"Stored assistant message: {assistant_message.id}") # type: ignore
    
    # Return structured response
    return {
        "answer": llm_response,
        "retrieved_documents": retrieved_docs,
        "document_references": doc_references,
        "chat_history_length": len(chat_history)
    }

def summarize_session(session_id: str) -> str:
    """
    Generates and stores a summary of a chat session.

    Args:
        session_id (str): The session to summarize.
    Returns:
        str: The generated summary text.
    """
    crud = CRUD()
    chat_history = crud.get_messages_by_session(session_id)
    summary = llm_service.summarize_conversation(chat_history)
    # Update session summary
    crud.update_session(session_id, summary)
    return summary

def get_history(session_id: str) -> list[dict]:
    """
    Retrieves all messages from a chat session.

    Args:
        session_id (str): The session ID to retrieve messages from.
    Returns:
        list[dict]: List of message dictionaries with role, content, and timestamp.
    """
    crud = CRUD()
    chat_history = crud.get_messages_by_session(session_id)
    history_list = []
    for msg in chat_history:
        history_list.append({
            "role": msg.role,
            "content": msg.content,
            "timestamp": msg.timestamp.isoformat()
        })
    return history_list