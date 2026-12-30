from langchain_openai import ChatOpenAI
from langchain_core.documents import Document

from schemas.runbook_response import ApiRunBookResponse
from prompts.runbook_prompt import SYSTEM_PROMPT, USER_PROMPT
from vectorstore.chroma_store import get_vectorstore, retrieve_chunks
from core.config import OPENAI_API_KEY, OPENAI_MODEL, TOP_K, DEFAULT_LLM_TEMPERATURE



def ask_runbook (question: str, top_k: int = TOP_K, category: str | None = None ) -> ApiRunBookResponse:
    """
    Retrieve relevant chunks from the ChromaDB and generated the proper format response
    """
    retrieve_chunk = retrieve_chunks(query=question.strip(), top_k=top_k, category=category)
    if not retrieve_chunk:
        return ApiRunBookResponse(answer = "No Runbook context found!", category = category, source = [], is_grounded = False)

    context = "\n\n".join(doc.page_content for doc, _ in retrieve_chunk)
    sources = list({doc.metadata.get("source", "unknown") for doc, _ in retrieve_chunk })

    llm = ChatOpenAI(model=OPENAI_MODEL, temperature=DEFAULT_LLM_TEMPERATURE).with_structured_output(ApiRunBookResponse)

    response = llm.invoke(
        [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Question: {question}\n\nContext:\n{context}"}
        ]
    )
    if not response.sources:
        response.sources = sources

    return response
