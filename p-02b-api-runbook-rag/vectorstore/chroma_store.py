from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from core.config import CHROMA_COLLECTION_NAME, CHROMA_PERSIST_DIR, OPENAI_EMBEDDING_MODEL, OPENAI_API_KEY, TOP_K


def get_embeddings () -> OpenAIEmbeddings:
    """Initilaze the OpenAI Embedding Model from centralized config"""
    return OpenAIEmbeddings(
        model = OPENAI_EMBEDDING_MODEL,
        api_key = OPENAI_API_KEY or None
    )


def get_vectorstore() -> Chroma:
    """Open or Create Persistent ChromaDB vector store"""
    return Chroma(
        collection_name = CHROMA_COLLECTION_NAME,
        embedding_function = get_embeddings(),
        persist_directory = CHROMA_PERSIST_DIR
    )

# Ingest Chunks into ChromaDB
def ingest_chunks (chunks: list[Document], batch_size: int = 100) -> int:
    """
    Store Chunked in ChromaDB in batches and return count added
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


# Retrieve Relevant Chunks from ChromaDB
def retrieve_chunks (query: str, top_k: int = TOP_K, category: str = None) -> list[tuple[Document, float]]:
    """
    Retrieve top_k matching chunks from the ChromaDB based on the query and based on the category
    """
    if not query.strip():
        return []

    vectorstore = get_vectorstore()
    search_kwargs = {"k": top_k}

    if category:
        search_kwargs["filter"] = {"category": category}

    return vectorstore.similarity_search_with_score(query, **search_kwargs)






















































