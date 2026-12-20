import os
from dotenv import load_dotenv

load_dotenv (override = True)

DEFAULT_LLM_PROVIDER = os.getenv("DEFAULT_LLM_PROVIDER")
DEFAULT_LLM_TEMPERATURE = int(os.getenv("DEFAULT_LLM_TEMPERATURE"))

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL")

# GROQ_API_KEY = os.getenv("GROQ_API_KEY")
# GROQ_MODEL = os.getenv("GROQ_MODEL")

# GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
# GEMINI_MODEL = os.getenv("GEMINI_MODEL")

OPENAI_EMBEDDING_MODEL = os.getenv("OPENAI_EMBEDDING_MODEL")
DOCS_DIR = os.getenv("DOCS_DIR")

CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR")
CHROMA_COLLECTION_NAME = os.getenv("CHROMA_COLLECTION_NAME")

CHUNK_SIZE = int(os.getenv("CHUNK_SIZE"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP"))

TOP_K = int(os.getenv("TOP_K"))