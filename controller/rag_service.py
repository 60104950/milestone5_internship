from langchain_community.embeddings import OllamaEmbeddings
from langchain_core.documents import Document
from langchain_community.vectorstores import Chroma 
from config import constants

COLLECTION_NAME = constants.COLLECTION_NAME
SEARCH_K = constants.SEARCH_K
MODEL_NAME_Indexing = constants.MODEL_NAME_Indexing

def index_documents(documents_text:list[str], document_name:str) -> Chroma:
    """
    Indexes document chunks into a vector store using embeddings.

    Args:
        documents_text (list[str]): List of document text chunks to index.
        document_name (str): Name of the document being indexed.
    Returns:
        Chroma: The vector store with indexed documents.
    """
    # turn documents into langchain Document objects
    documents = [Document(page_content=text) for text in documents_text]
    # EMBEDDING MODEL (Text → Vectors)
    embedding_model = OllamaEmbeddings(model=MODEL_NAME_Indexing)
    
    persist_directory = "./resources/chroma_db_storage"
    vector_store = Chroma.from_documents(
        documents, 
        embedding_model, 
        collection_name=COLLECTION_NAME, 
        persist_directory=persist_directory,
        collection_metadata={"hnsw:space": "cosine"}
    )
    # store document embeddings (default was Euclidean for Chroma changed to cosine for better similarity search)
    return vector_store

def retrieve_relevant_documents(user_query:str) -> dict:
    """
    Retrieves relevant document chunks based on semantic similarity to query.

    Args:
        user_query (str): The user's search query.
    Returns:
        dict: Dictionary of retrieved documents with keys as "Document 1", "Document 2", etc.
    """
    persist_directory = "./resources/chroma_db_storage"
    embedding_model = OllamaEmbeddings(model=MODEL_NAME_Indexing) # Must match the original model
    collection_name = COLLECTION_NAME 

    # Load the persistent vector store from disk
    vector_store = Chroma(
        persist_directory=persist_directory,
        embedding_function=embedding_model,
        collection_name=collection_name
    )

    #6. retrieve relevant documents
    retrieved_docs = vector_store.similarity_search(user_query, k=SEARCH_K)
    retrieved_docs_text = {}
    for i, doc in enumerate(retrieved_docs, 1):
        #print(doc)
        print(f"Document {i}: {doc.page_content}")
        retrieved_docs_text[f"Document {i}"] = doc.page_content

    return retrieved_docs_text
