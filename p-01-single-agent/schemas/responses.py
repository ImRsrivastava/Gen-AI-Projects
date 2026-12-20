from pydantic import BaseModel, Field
from typing import Optional

class AgentFinalResponse (BaseModel):
    """Structured final response returned by the CLI-Single-Agent Assistant."""

    answer: str = Field (
        description = "Direct, clear and helpful final response to the user's request."
    )
    tools_used: list[str] = Field (
        default_factory = list,
        description = "Lists of tool names actually called during this turn. Empty if none were used."
    )
    needs_clarification: bool = Field (
        default = False,
        description = "True if the user's request was missing required details and needs follow-up."
    )