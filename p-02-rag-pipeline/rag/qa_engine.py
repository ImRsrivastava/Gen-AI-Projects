from langchain_core.documents import Document
from langchain_openai import ChatOpenAI

from core.config import OPENAI_API_KEY, OPENAI_MODEL, TOP_K, DEFAULT_LLM_TEMPERATURE
from prompts.rag_prompt import RAG_SYSTEM_PROMPT, RAG_USER_PROMPT
from schemas.rag_response import RAGPipelineResponse
from vectorstore.chroma_store import retrieve_chunks


def _format_context(retrieved_items: list[tuple[Document, float]]) -> str:
    """Turn retrieved (Document, score) pairs into a numbered context block."""
    blocks: list[str] = []

    for idx, (doc, score) in enumerate(retrieved_items, start=1):
        source = doc.metadata.get("source", "unknown")
        chunk_id = doc.metadata.get("chunk_id", f"{source}:c{idx}")
        page = doc.metadata.get("page")
        page_info = f", page={page}" if page is not None else ""

        blocks.append(
            f"[{idx}] chunk_id={chunk_id} (source={source}{page_info}, score={score:.4f})\n"
            f"{doc.page_content.strip()}"
        )

    return "\n\n---\n\n".join(blocks)


def answer_question (question: str, top_k: int = TOP_K, source_filter: str | None = None) -> RAGPipelineResponse:
    """
    Retrieve relevant chunks from ChromaDB and generate a grounded RAG-Responses
    """
    cleaned_question = question.strip()
    if not cleaned_question:
        return RAGPipelineResponse(
            answer = "Please ask a non-empty question.",
            sources = [],
            is_grounded = False
        )

    retrieved_items = retrieve_chunks(
        query = cleaned_question,
        top_k = top_k,
        source_filter = source_filter
    )

    if not retrieved_items:
        return RAGPipelineResponse(
            answer = "No relevant context was found in the vector store for this question.",
            source = [],
            is_grounded = False
        )

    context_text = _format_context(retrieved_items)
    user_prompt = RAG_USER_PROMPT.format(
        question = cleaned_question,
        context = context_text
    )

    llm = ChatOpenAI(
        model = OPENAI_MODEL,
        api_key = OPENAI_API_KEY or None,
        temperature = DEFAULT_LLM_TEMPERATURE
    )

    structured_llm = llm.with_structured_output(RAGPipelineResponse)

    response = structured_llm.invoke(
        [
            {"role": "system", "content": RAG_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt}
        ]
    )

    if isinstance(response, RAGPipelineResponse):
        # Deduplicate while preserving order
        unique_sources = list(dict.fromkeys(response.sources))
        response.sources = unique_sources
        return response

    return RAGPipelineResponse(
        answer = str(response),
        source = [],
        is_grounded = False
    )