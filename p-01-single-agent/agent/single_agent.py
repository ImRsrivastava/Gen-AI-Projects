from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from prompts.agent_prompt import SYSTEM_PROMPT
from schemas.responses import AgentFinalResponse
from langchain_google_genai import ChatGoogleGenerativeAI
from core.config import OPENAI_MODEL, GROQ_MODEL, GEMINI_MODEL, DEFAULT_LLM_TEMPERATURE
from tools.helper_tools import calculate_expression, get_current_datetime, lookup_mock_expense_policy


load_dotenv(override = True)
openai_llm = ChatOpenAI (
                model = OPENAI_MODEL,
                streaming = True,
                temperature = DEFAULT_LLM_TEMPERATURE,
                reasoning_effort = "none",  # ya model_kwargs={"reasoning_effort": "none"} if needed
            )
# groq_llm = ChatGroq (
#                 model = GROQ_MODEL,
#                 temperature = DEFAULT_LLM_TEMPERATURE
#             )
# google_llm = ChatGoogleGenerativeAI (model = GEMINI_MODEL)

ai_agent = create_agent(
    model = openai_llm,
    tools = [calculate_expression, get_current_datetime, lookup_mock_expense_policy],
    system_prompt = SYSTEM_PROMPT,
    response_format = AgentFinalResponse
)

def ask_agent (question: str) -> AgentFinalResponse:
    """Invoke the single agent for a single user query and return structured output"""
    result = ai_agent.invoke(
        { "messages": [{ "role": "user", "content": question }] }
    )

    structured = result.get("structured_response")
    if isinstance(structured, AgentFinalResponse):
        return structured

    # Fallback agar structured_response kisi case mein directly na aaye
    last_message = result["messages"][-1]
    content = getattr(last_message, "content", str(last_message))
    return AgentFinalResponse(answer=str(content), tools_used=[], needs_clarification=False)



