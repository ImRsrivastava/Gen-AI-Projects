## GenAI Engineering Roadmap (CLI-First Production Track)
A structured, progressive roadmap of production-grade Generative AI projects built **CLI-first** (no FastAPI or web server overhead) to master architecture, clean separation of concerns, RAG pipelines, agentic workflows, evaluation, and observability.

---

## Global Architecture & Engineering Standards
Every project follows a consistent, modular Python architecture managed with **Poetry** and **Python 3.12+**:
- **Separation of Concerns:** `core/` (config), `schemas/` (Pydantic models), `prompts/` (system/task prompts), `ingestion/` (loaders & chunkers), `vectorstore/` (ChromaDB persistence & filtering), `rag/` or `agents/` (orchestration logic), and `main.py` (Typer + Rich CLI).
- **Primary Tech Stack:** LangChain ecosystem, OpenAI (`gpt-4o-mini`, `text-embedding-3-small`), ChromaDB (local persistence), Pydantic, Typer, and Rich.
- **Repository Hygiene:** `.env` and local vector database artifacts (`storage/chroma_db/`) are strictly excluded via `.gitignore`; `.env.example` is committed for reproducible setup.
- **Learning Methodology:** Guided template → Independent implementation (B-series) → Feature extension (C-series) → Next architectural tier.
---

## Project-by-Project Breakdown

### 1. Project 1: Single-Agent CLI Assistant (`p-01-single-agent`)
- **Status:** Completed
- **What Is Included:** A modular CLI assistant powered by LangChain, OpenAI (`gpt-4o-mini`), and Pydantic structured outputs (`AgentFinalResponse`) with Typer and Rich rendering.
- **What We Build:** An interactive single-agent loop that interprets user intent, executes reasoning/tools, and returns strictly typed, predictable responses in the terminal.
- **Purpose:** Establish clean project scaffolding, environment management, prompt separation, and schema-enforced LLM responses without web framework distractions.
- **Outcome:** A working, documented (`README.md`) CLI agent capable of returning reliable structured outputs ready for programmatic consumption.
- **Key Learnings:**
  - Designing modular Python repositories for GenAI apps.
  - Enforcing deterministic JSON/Pydantic outputs via `with_structured_output`.
  - Managing dependencies with Poetry and secrets safely via `.env`.
  - Building clean CLI UX with Typer and Rich.
---

### 2. Project 2: Core RAG Pipeline Template (`p-02`)
- **Status:** Completed (Reference Blueprint)
- **What Is Included:** The canonical 8-step RAG pipeline blueprint: `Config → Schemas → Prompts → Loader → Chunker → ChromaStore → QA Engine → CLI Main`.
- **What We Build:** An end-to-end local document ingestion and question-answering pipeline using LangChain document loaders, recursive chunking, OpenAI embeddings, and persisted ChromaDB storage.
- **Purpose:** Learn the foundational mechanics of Retrieval-Augmented Generation—from raw markdown/text files to vector similarity search and grounded answer synthesis.
- **Outcome:** A reusable architectural blueprint demonstrating clear boundaries between offline ingestion (`ingest`) and online querying (`ask` / `chat`).
- **Key Learnings:**
  - Document loading, chunk size vs. overlap trade-offs, and deterministic `chunk_id` generation.
  - Batched embedding ingestion into local ChromaDB.
  - Connecting retrieved context chunks to prompt templates for grounded answers.
---

### 3. Project 2B: API Runbook RAG CLI (`p-02b-api-runbook-rag`)
- **Status:** Completed
- **What Is Included:** Domain-specific markdown runbooks (`auth_runbook.md`, `database_runbook.md`, `deployment_runbook.md`), filename-based category inference, local ChromaDB persistence, `ApiRunBookResponse` schema, and Typer CLI (`ingest`, `ask`, `chat`).
- **What We Build:** An independent implementation of the Project 2 architecture tailored for backend operational troubleshooting with optional `--category` metadata filtering (`auth`, `database`, `deployment`).
- **Purpose:** Reinforce RAG fundamentals through hands-on independent coding while introducing metadata filtering to prevent cross-domain retrieval noise.
- **Outcome:** A tested, production-style CLI runbook assistant that returns grounded answers, deduplicated source citations, and `is_grounded=False` when no relevant context exists.
- **Key Learnings:**
  - Safe path/filename parsing with `pathlib.Path.stem` instead of string `.strip()`.
  - Proper Python list slicing for batched vector DB ingestion.
  - Applying ChromaDB metadata filters via `filter={"category": ...}` in `similarity_search_with_score`.
  - Multi-command Typer CLI routing (`ingest`, `ask`, `chat`).
  - Writing clean, reproducible `README.md` documentation.
---

### 4. Project 2C: Incident Postmortem RAG CLI (`p-02c-incident-postmortem-rag`)
- **Status:** Next / Planned (Consolidation Project)
- **What Is Included:** Real-world-style incident postmortem reports (`data/incidents/`), multi-field metadata (`service` and `severity`), relevance distance thresholding (`MAX_DISTANCE`), and a richer `IncidentResponse` schema (`root_cause`, `immediate_fix`, `prevention_steps`, `is_grounded`, `sources`).
- **What We Build:** An upgraded RAG CLI supporting compound metadata filtering (`--service` and `--severity`) and automatic hallucination rejection when retrieved vectors are not sufficiently relevant.
- **Purpose:** Solidify advanced retrieval control and defensive guardrails before moving into hybrid search, reranking, and multi-step agentic workflows.
- **Outcome:** A stricter, higher-precision troubleshooting assistant that refuses weak matches before calling the LLM and extracts structured postmortem insights.
- **Key Learnings:**
  - Compound ChromaDB filters using `$and` (`{"$and": [{"service": ...}, {"severity": ...}]}`).
  - Tuning embedding distance/similarity thresholds to save tokens and curb hallucinations.
  - Designing multi-field Pydantic schemas for actionable engineering outputs.
---

### 5. Project 3: Advanced RAG (Hybrid Search, Reranking & Query Transformation)
- **Status:** Future
- **What Is Included:** Sparse keyword search (BM25) combined with dense vector search (ChromaDB), a reranking stage (e.g., cross-encoder / Cohere / LLM reranker), query rewriting/expansion, and optional contextual compression.
- **What We Build:** A high-recall, high-precision retrieval pipeline that fuses lexical and semantic matching, then reranks top candidates before synthesis.
- **Purpose:** Solve the limitations of naive vector similarity search—especially exact error codes, function names, IDs, and ambiguous user queries.
- **Outcome:** Noticeably better retrieval accuracy on technical queries that mix natural language with exact identifiers.
- **Key Learnings:**
  - Ensemble retrieval (BM25 + dense vectors) and Reciprocal Rank Fusion (RRF).
  - Query rewriting and multi-query expansion.
  - Precision gains and latency/cost trade-offs of reranking.
---

### 6. Project 4: Tool-Using & Agentic RAG (ReAct / LangGraph Workflows)
- **Status:** Future
- **What Is Included:** Stateful graph-based orchestration (LangGraph), conditional routing, multiple tools (RAG retriever tool, local log/file reader, calculator/diagnostic tool), and self-correction loops (grading retrieved docs and rewriting queries when needed).
- **What We Build:** An autonomous CLI engineering agent that decides *whether* to retrieve, *which* tool or category to query, evaluates context quality, and retries before answering.
- **Purpose:** Transition from linear RAG chains (`Retrieve → Generate`) to dynamic, stateful, decision-making AI workflows.
- **Outcome:** A resilient agent capable of handling multi-step questions, combining multiple runbooks/tools, and gracefully escalating or retrying when initial retrieval falls short.
- **Key Learnings:**
  - State machines, nodes, edges, and conditional routing in LangGraph.
  - Corrective RAG (CRAG) / self-grading retrieval loops.
  - Tool-calling contracts, retry budgets, and preventing infinite agent loops.
---

### 7. Project 5: Evaluation, Guardrails & Observability Suite
- **Status:** Future
- **What Is Included:** Golden Q&A evaluation datasets, automated RAG metrics (context precision, recall, faithfulness/groundedness, answer relevance), structured tracing/logging (e.g., LangSmith or local JSONL traces), and input/output guardrails.
- **What We Build:** A repeatable CLI evaluation harness (`eval` command) that benchmarks changes to prompts, chunking strategies, embeddings, and retrieval settings against a fixed test suite.
- **Purpose:** Move from "vibes-based testing" to measurable, data-driven GenAI engineering.
- **Outcome:** A regression-tested GenAI pipeline where every change is scored on accuracy, faithfulness, latency, and token cost.
- **Key Learnings:**
  - Building golden datasets and LLM-as-a-judge evaluation pipelines.
  - Tracking token usage, cost per query, and retrieval hit rates.
  - Implementing safety, prompt-injection awareness, and grounding checks.
---

### 8. Future Extensions ("Others")
Once Projects 1–5 are complete, the following optional modules can be layered on top of the exact same CLI-first foundation:

- **Memory & Conversation Management:** Sliding window memory, rolling summaries, and persistent CLI chat sessions stored in SQLite.
- **Multi-Agent Collaboration:** Specialized sub-agents (e.g., *Triage Agent*, *Database Specialist*, *Deployment Specialist*) coordinated by a supervisor graph.
- **Model Routing & Cost Optimization:** Routing simple queries to smaller/faster models and reserving larger reasoning models for complex synthesis.
- **Structured Document Ingestion:** Table-aware PDF parsing, Markdown header-based chunking, and incremental/hash-based re-ingestion (skip unchanged files).
- **MCP (Model Context Protocol) Integration:** Connecting local CLI agents to standardized external tool servers.
---

## Progression Summary
| Project    | Focus Area              | Status    | Core Milestone                                              |
| :--------- | :---------------------- | :-------- | :---------------------------------------------------------- |
| **P-01**   | Single-Agent CLI        | Completed | Structured outputs & modular CLI architecture               |
| **P-02**   | Core RAG Blueprint      | Completed | 8-step local RAG architecture with ChromaDB                 |
| **P-02B**  | API Runbook RAG         | Completed | Independent build, category metadata filtering, Rich CLI    |
| **P-02C**  | Incident Postmortem RAG | Next      | Compound `$and` filters & distance threshold guardrails     |
| **P-03**   | Advanced RAG            | Future    | Hybrid search (BM25 + Dense), reranking, query rewriting    |
| **P-04**   | Agentic RAG (LangGraph) | Future    | Stateful tool use, self-grading & corrective loops          |
| **P-05**   | Eval & Observability    | Future    | Golden datasets, faithfulness metrics, cost/latency tracing |
| **Others** | Production Add-ons      | Future    | Memory, multi-agent routing, incremental ingestion, MCP     |
---

