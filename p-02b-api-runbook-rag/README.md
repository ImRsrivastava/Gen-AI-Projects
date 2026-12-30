# Project 02B: API Runbook RAG CLI
A modular, CLI-based Retrieval-Augmented Generation (RAG) assistant for querying backend API, database, and deployment runbooks with metadata category filtering and grounded structured responses.

## Features
- **Document Ingestion:** Loads markdown runbooks from `data/runbooks/` and infers domain category metadata (`auth`, `database`, `deployment`, `others`) from filenames.
- **Chunking Pipeline:** Splits runbooks into overlapping chunks while preserving source and category metadata.
- **Local Vector Store:** Persists embeddings locally using ChromaDB (`storage/chroma_db/`) with batched ingestion.
- **Category Filtering:** Supports optional `--category` filtering during retrieval (`auth`, `database`, `deployment`) to reduce cross-domain noise.
- **Structured Grounded Output:** Uses Pydantic (`ApiRunBookResponse`) with OpenAI (`gpt-4o-mini`) to return grounded answers, sources, and grounding status.
- **Rich CLI:** Built with Typer and Rich offering `ingest`, `ask`, and interactive `chat` commands.

## Tech Stack
- **Language:** Python 3.12+
- **Dependency Management:** Poetry
- **LLM & Embeddings:** OpenAI (`gpt-4o-mini`, `text-embedding-3-small`)
- **RAG Framework:** LangChain
- **Vector Database:** ChromaDB (local persistence)
- **CLI & UI:** Typer, Rich, Pydantic

## Project Structure
```text
p-02b-api-runbook-rag/
├── core/
│   └── config.py                # Paths, chunking config, TOP_K, and model settings
├── data/
│   └── runbooks/
│       ├── auth_runbook.md
│       ├── database_runbook.md
│       └── deployment_runbook.md
├── ingestion/
│   ├── loader.py                # Loads docs and assigns category metadata
│   └── chunker.py               # Splits documents into overlapping chunks
├── prompts/
│   └── runbook_prompt.py        # System prompt for grounded runbook QA
├── rag/
│   └── qa_engine.py             # Retrieval + prompt + structured LLM orchestration
├── schemas/
│   └── runbook_response.py      # Pydantic schema for CLI responses
├── storage/
│   └── chroma_db/               # Local ChromaDB persistence (gitignored)
├── vectorstore/
│   └── chroma_store.py          # Batched ingestion and filtered similarity search
├── .env.example
├── .gitignore
├── main.py                      # Typer CLI entry point (ingest, ask, chat)
├── pyproject.toml
├── poetry.lock
└── README.md
```