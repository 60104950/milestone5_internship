from typing import Optional

def readdocument(file_path:Optional[str]) -> list[str] | None:
    """
    Reads and chunks a document from the specified file path.

    Args:
        file_path (str): The path to the document file.
    Returns:
        list[str] | None: A list of document chunks, or None if file not found.
    """
    try:
        print(f"Reading document from: {file_path}")
        with open(file_path, 'r', encoding='utf-8') as file: # type: ignore
            content = file.read() # Splitting content into separate documents based on double newlines
        chunks = chunk_by_headers(content)
        return chunks
    except FileNotFoundError:
        return None
    
def chunk_by_headers(content: str) -> list[str]:
    """
    Splits document content into chunks based on header lines (all caps).

    Args:
        content (str): The full document text content.
    Returns:
        list[str]: List of chunked sections.
    """
    chunks = []
    current_chunk = []
    
    for line in content.split('\n'):
        # Detect headers (all caps lines)
        if line.strip() and line.strip().isupper():
            if current_chunk:
                chunks.append('\n'.join(current_chunk))
            current_chunk = [line]
        else:
            current_chunk.append(line)
    
    if current_chunk:
        chunks.append('\n'.join(current_chunk))
    
    return chunks
