from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

def chunk_documents (documents: list[Document], chunk_size: int = 800, chunk_overlap: int = 150 ) -> list[Document]:
    """
        Split loaded LangChain Document objects into smaller overlapping chunks and enrich each chunk with clear tracking metadata.
        Args:
            documents: List of loaded Document objects from ingestion/loader.py.
            chunk_size: Maximum character length per chunk.
            chunk_overlap: Overlapping character preserved between consecutive chunks.

        Returns:
            List of chunked LangChain Document objects.
    """
    if not documents:
        return []

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than 0.")


    if chunk_overlap <= 0 or chunk_overlap >= chunk_size:
        raise ValueError("Chunk Overlap must be >= 0 and smaller than Chunk Size")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size = chunk_size,
        chunk_overlap = chunk_overlap,
        separators = ["\n\n", "\n", ".", ". ", " ", ""]
    )

    chunks = splitter.split_documents(documents)

    enriched_chunks: list[Document] = []
    for index, chunk in enumerate(chunks):
        metadata = dict(chunk.metadata)
        source_name = metadata.get("source", "unknown")
        page_num = metadata.get("page")

        metadata["chunk_index"] = index

        if page_num is not None:
            metadata["chunk_id"] = f"{source_name}:p{page_num}:c{index}"
        else:
            metadata["chunk_id"] = f"{source_name}:c{index}"

        enriched_chunks.append(
            Document(
                page_content = chunk.page_content,
                metadata = metadata
            )
        )

    return enriched_chunks









