from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain_core.documents import Document
from core.config import CHROMA_COLLECTION_NAME, CHROMA_PERSIST_DIR, TOP_K, OPENAI_API_KEY, OPENAI_EMBEDDING_MODEL

def get_embedding () -> OpenAIEmbeddings:
    """Initialize the the OpenAI Embedding Model from centralized config."""
    return OpenAIEmbeddings(
        model = OPENAI_EMBEDDING_MODEL,
        api_key = OPENAI_API_KEY or None
    )

def get_vectorstore () -> Chroma:
    """Open or create persistent ChromaDB vector store."""
    return Chroma(
        collection_name = CHROMA_COLLECTION_NAME,
        embedding_function = get_embedding(),
        persist_directory = CHROMA_PERSIST_DIR
    )

# ingest chunks function
def ingest_chunks (chunks: list[Document], batch_size: int = 100) -> int:
    """
    Store chunked document into ChromaDB in batches and return count added.
    Uses deterministic chunk_id as Document ID when available to avoid duplicates.
    """
    if not chunks:
        return 0

    vectorstore = get_vectorstore()
    added_count = 0

    for start in range(0, len(chunks), batch_size):
        batch = chunks[start: start + batch_size]
        ids = [
            str(doc.metadata["chunk_id"])
            for doc in batch
            if doc.metadata.get("chunk_id")
        ]

        if len(ids) == len(batch):
            vectorstore.add_documents(documents=batch, ids=ids)
        else:
            vectorstore.add_documents(documents=batch)

        added_count += len(batch)

    return added_count

# retrieve chunks
def retrieve_chunks (
        query: str,
        top_k: int = TOP_K,
        source_filter: str | None = None
    ) -> list[tuple[Document, float]]:
    """
    Retrieve top-k matching chunks with relevance/distance scores.
    Optional source_filter narrows search to a single filename (e.g., 'policy.md').
    """
    if not query.strip():
        return []

    vectorstore = get_vectorstore()
    search_kwargs = {"k": top_k}

    if source_filter:
        search_kwargs["filter"] = {"source": source_filter}

    return vectorstore.similarity_search_with_score(query, **search_kwargs)