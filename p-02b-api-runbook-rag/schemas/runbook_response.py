from pydantic import BaseModel, Field

class ApiRunBookResponse (BaseModel):
    """
    Structured Response for backend API, Database and Deployment troubleshooting query
    """
    answer: str = Field(
        description = "This field contain the response of the user query."
    )
    category: str = Field(
        description = "Category, The generated answer belongs to which category."
    )
    sources: list[str] = Field(
        default_factory = list,
        description = "Unique source identifiers or Unique Chunk ID that used to answer."
    )
    is_grounded: bool = Field(
        default = True,
        description = "True, if answer belongs to retrieved context, False if not found."
    )