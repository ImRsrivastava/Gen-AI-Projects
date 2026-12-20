from pydantic import BaseModel, Field

class RAGPipelineResponse (BaseModel):
    """Structure Response return by the RAG Q&A engine."""
    answer: str = Field(
        description = "Grounded answer based on strictly on the received document context."
    )
    sources: list[str] = Field(
        default_factory = list,
        description = "Unique source identifiers or chunk_ids used to answer."
    )
    is_grounded: bool = Field(
        default = True,
        description = "True if the answer is supported by retrieved context; False if not found."
    )