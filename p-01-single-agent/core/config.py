import os
from dotenv import load_dotenv

load_dotenv (override = True)

DEFAULT_LLM_PROVIDER = os.getenv("DEFAULT_LLM_PROVIDER")
DEFAULT_LLM_TEMPERATURE = os.getenv("DEFAULT_LLM_TEMPERATURE")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL")

SERPER_API_KEY = os.getenv("SERPER_API_KEY")