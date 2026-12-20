# Project 02: CLI RAG Pipeline (Document Q&A Engine)

A modular, CLI-based **Retrieval-Augmented Generation (RAG)** system built in Python using LangChain, ChromaDB, and OpenAI. The goal of this project is to master the end-to-end RAG workflow—document ingestion, recursive chunking with traceable metadata, persistent vector embeddings, similarity retrieval, strict context grounding, and structured citations—without adding a web/API layer yet.

---

## 1. What Was Built & Prepared

1. **Centralized Configuration (`core/config.py`)**: Loaded API keys, chat/embedding models, folder paths, chunk settings (`CHUNK_SIZE`, `CHUNK_OVERLAP`), and `TOP_K` from `.env`.
2. **Structured Output Schema (`schemas/rag_response.py`)**: Defined a Pydantic contract (`RAGResponse`) enforcing `answer`, `sources` (unique citations), and `is_grounded` (`True`/`False`).
3. **Strict Grounding Prompt (`prompts/rag_prompt.py`)**: Separated `RAG_SYSTEM_PROMPT` (no outside knowledge, refuse when missing info, cite exact `chunk_id`) and `RAG_USER_PROMPT_TEMPLATE`.
4. **Document Loader (`ingestion/loader.py`)**: Recursively scanned `data/sample_docs/` for `.pdf`, `.txt`, and `.md` files, skipped empty pages, normalized metadata (`source`, `file_path`, `file_type`), and isolated single-file read errors.
5. **Recursive Chunker (`ingestion/chunker.py`)**: Split documents into overlapping chunks using `RecursiveCharacterTextSplitter` and enriched each chunk with `chunk_index` and a readable `chunk_id` (e.g., `policy.md:c0` or `report.pdf:p2:c4`).
6. **Persistent Vector Store (`vectorstore/chroma_store.py`)**: Initialized `OpenAIEmbeddings` + persistent ChromaDB (`storage/chroma_db/`), implemented batched ingestion (`batch_size=100`) using deterministic `chunk_id` values to prevent duplicates, and added similarity search with relevance scores and optional `source_filter`.
7. **RAG Q&A Engine (`rag/qa_engine.py`)**: Retrieved top-k chunks, formatted numbered context blocks with `chunk_id` and distance scores, added an early guard for empty retrieval, invoked the LLM with `with_structured_output(RAGResponse)`, and deduplicated sources.
8. **CLI Interface (`main.py`)**: Built with `Typer` and `Rich`, exposing three commands: `ingest`, `ask`, and `chat`.

---

## 2. Folder & File Structure

```text
project_02_rag_pipeline/
├── .env                    # Local environment variables (ignored in git/zip)
├── .env.example            # Template for required environment variables
├── pyproject.toml          # Poetry project configuration
├── poetry.lock             # Locked dependency versions
├── requirements.txt        # Clean pip-compatible dependency list
├── README.md               # Project documentation & workflow guide
├── main.py                 # CLI entry point (ingest, ask, chat commands)
├── data/
│   └── sample_docs/        # Input documents (.pdf, .txt, .md)
├── storage/
│   └── chroma_db/          # Persisted ChromaDB vector store (add to .gitignore)
├── core/
│   ├── __init__.py
│   └── config.py           # Centralized config & .env loader
├── schemas/
│   ├── __init__.py
│   └── rag_response.py     # Pydantic RAGResponse schema
├── prompts/
│   ├── __init__.py
│   └── rag_prompt.py       # Strict grounding system & user prompt templates
├── ingestion/
│   ├── __init__.py
│   ├── loader.py           # Multi-format document loader (.pdf, .txt, .md)
│   └── chunker.py          # Recursive text splitter + chunk_id metadata enrichment
├── vectorstore/
│   ├── __init__.py
│   └── chroma_store.py     # Embeddings, batched Chroma ingestion, retrieval
└── rag/
    ├── __init__.py
    └── qa_engine.py        # Context formatting + grounded LLM answer generation
```

---

## 3. Environment & Setup Guide

### Prerequisites
- Python 3.12+
- Poetry (or `pip` with a virtual environment)
- Valid OpenAI API key

### Step 1: Install Dependencies
```bash
poetry install
```
*(Or using `pip`: `pip install -r requirements.txt`)*

### Step 2: Configure Environment Variables
Copy `.env.example` to `.env` and fill in your values:
```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_CHAT_MODEL=gpt-4o-mini
OPENAI_EMBEDDING_MODEL=text-embedding-3-small

DOCS_DIR=data/sample_docs
CHROMA_PERSIST_DIR=storage/chroma_db
CHROMA_COLLECTION_NAME=project_02_docs

CHUNK_SIZE=800
CHUNK_OVERLAP=150
TOP_K=4
```

### Step 3: Add Sample Documents
Place one or more `.pdf`, `.txt`, or `.md` files inside `data/sample_docs/`.

---

## 4. End-to-End Workflow

### Phase A: Ingestion Pipeline (`main.py ingest`)
```text
data/sample_docs/ (.pdf, .txt, .md)
        │
        ▼
[ ingestion/loader.py ] ──► Loads files & normalizes metadata (source, file_type)
        │
        ▼
[ ingestion/chunker.py ] ──► Splits text (chunk_size / overlap) + adds chunk_index & chunk_id
        │
        ▼
[ vectorstore/chroma_store.py ] ──► Embeds in batches (batch_size=100) using OpenAIEmbeddings
        │
        ▼
storage/chroma_db/ ──► Persists vectors & metadata locally
```

### Phase B: Query / Q&A Pipeline (`main.py ask` / `main.py chat`)
```text
User Question (CLI)
        │
        ▼
[ rag/qa_engine.py ] ──► Validates non-empty query
        │
        ▼
[ vectorstore/chroma_store.py ] ──► Similarity search with score (top_k, optional source_filter)
        │
        ├──► No Chunks Found ──► Returns RAGResponse(is_grounded=False) without calling LLM
        │
        └──► Chunks Found ──► _format_context() builds numbered blocks with chunk_id & score
                                    │
                                    ▼
                        Injects RAG_SYSTEM_PROMPT + RAG_USER_PROMPT_TEMPLATE
                                    │
                                    ▼
                        ChatOpenAI.with_structured_output(RAGResponse)
                                    │
                                    ▼
                        Deduplicates sources & returns RAGResponse
                                    │
                                    ▼
[ main.py ] ──► Prints formatted Answer, Grounded status, and Sources
```

---

## 5. Module Execution Sequence (Quick Mental Map)

1. **`core/config.py`** — Load `.env` settings, paths, and model names.
2. **`schemas/rag_response.py`** — Define strict output contract (`answer`, `sources`, `is_grounded`).
3. **`prompts/rag_prompt.py`** — Define grounding rules and user prompt template.
4. **`ingestion/loader.py`** — Read `.pdf`/`.txt`/`.md` files into `Document` objects.
5. **`ingestion/chunker.py`** — Split documents into overlapping chunks with `chunk_id`.
6. **`vectorstore/chroma_store.py`** — Embed, batch-insert, persist, and retrieve `(Document, score)`.
7. **`rag/qa_engine.py`** — Format retrieved chunks, call LLM, return structured `RAGResponse`.
8. **`main.py`** — CLI wrapper exposing `ingest`, `ask`, and `chat`.

---

## 6. CLI Usage Commands

### 1. Ingest Documents
```bash
poetry run python main.py ingest
```
*(Optional overrides: `--docs-dir`, `--chunk-size`, `--chunk-overlap`, `--batch-size`)*

### 2. Ask a Single Question
```bash
poetry run python main.py ask "What is the leave policy?"
```
*(Optional filters: `--top-k 4`, `--source policy.md`)*

### 3. Interactive Q&A Chat Loop
```bash
poetry run python main.py chat
```
Type `exit`, `quit`, or `bye` to stop.

---

## 7. Key Takeaways
- **Learned in Project 02**: Recursive chunking with overlap, traceable metadata (`chunk_id`), persistent vector storage, batch ingestion, score-based retrieval, early grounding guards, and structured citations.
- **Next Practice (`Project 02B`)**: Rebuild the same RAG pattern independently on a new domain (e.g., HR policy, API runbook, or invoice search) with an extra metadata filter.

