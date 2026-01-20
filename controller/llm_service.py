import ollama
from config import constants
from model.crud_operations import CRUD

MODEL_NAME = constants.MODEL_NAME

def query(user_query:str, retrieved_docs:dict):
    """
    Queries the LLM with retrieved documents as context.

    Args:
        user_query (str): The user's question.
        retrieved_docs (dict): Retrieved documents to use as context.
    Returns:
        dict: Dictionary containing the LLM response and retrieved documents.
    """
    # 7. Prepare context from retrieved documents
    context = "\n".join([doc for doc in retrieved_docs.values()])

    response = ollama.chat(
    model=MODEL_NAME,
    messages=[
        {
            'role': 'user', 
            'content': f'Answer the following question based on the context provided.\n\nContext:\n{context}\n\nQuestion: {user_query}'
            }
        ]
    )
    return {"response":response, 
            "retrieved_docs":retrieved_docs}

def chat_with_context(user_query: str, retrieved_docs: dict, chat_history: list) -> str:
    """
    Queries LLM with improved prompt engineering using context and chat history.

    Args:
        user_query (str): The user's question.
        retrieved_docs (dict): Retrieved documents for context.
        chat_history (list): Previous messages in the conversation.
    Returns:
        str: The LLM's response text.
    """
    # Step 5: Prepare context and query LLM with improved prompt engineering
    # Build the context from retrieved documents
    context_documents = "\n\n".join([f"[Document {i+1}]\n{doc}" 
                                      for i, doc in enumerate(retrieved_docs.values())])
    
    # Build conversation messages with proper structure
    messages = [
        {
            'role': 'assistant',
            'content': (
                "You are a helpful and knowledgeable AI assistant. Your primary task is to answer questions "
                "based on the provided context documents and conversation history.\n\n"
                "Guidelines:\n"
                "1. Always base your answers on the provided context documents.\n"
                "2. If the context doesn't contain enough information to answer fully, acknowledge this clearly.\n"
                "3. Be concise but comprehensive in your responses.\n"
                "4. Maintain consistency with previous conversation turns.\n"
                "5. If asked about something not in the context, politely state that the information is not available in the provided documents.\n"
                "6. Use a professional and friendly tone.\n"
                "7. When referencing information, you may mention it comes from the provided documents."
            )
        }
    ]
    
    # Add conversation history (excluding the current user message which is last)
    if len(chat_history) > 1:
        for msg in chat_history[-6:-1]:  # Last 5 messages before current
            messages.append({
                'role': 'assistant' if msg.role == 'assistant' else 'user', # type: ignore
                'content': msg.content # type: ignore
            })
    
    # Add context and current query as the final user message
    messages.append({
        'role': 'user',
        'content': (
            f"Context Documents:\n"
            f"{context_documents}\n\n"
            f"---\n\n"
            f"Question: {user_query}\n\n"
            f"Please provide a clear and accurate answer based on the context documents above."
        )
    })
    
    response = ollama.chat(
        model=MODEL_NAME,
        messages=messages
    )
    
    return response["message"]["content"]

def summarize_conversation(chat_history: list) -> str:
    """
    Generates a summary of a conversation using the LLM.

    Args:
        chat_history (list): List of message objects from the conversation.
    Returns:
        str: The generated summary text.
    """
    if not chat_history:
        return "No messages found for this session."
    # Prepare the full conversation text
    conversation_text = ""
    for msg in chat_history:
        conversation_text += f"{msg.content}\n"
    # Call LLM to summarize
    response = ollama.chat(
        model=MODEL_NAME,
        messages=[
            {
                'role': 'user', 
                'content': f'Summarize the following conversation:\n\n{conversation_text}'
            }
        ]
    )
    return response["message"]["content"]
