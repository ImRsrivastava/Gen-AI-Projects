### Project 01 
# Project 01: CLI Single-Agent Assistant

A modular, CLI-based **Single-Agent GenAI Assistant** built in Python using LangChain and OpenAI. The goal of this project is to understand core single-agent fundamentals—system prompting, deterministic tool calling, structured output validation with Pydantic, and clean separation of concerns—without adding a web/API framework layer yet.

---

## 1. What Was Built & Prepared

1. **Modular Project Architecture**: Separated configuration, prompts, schemas, tools, agent orchestration, and CLI I/O into dedicated modules.
2. **System Prompting (`prompts/agent_prompt.py`)**: Defined clear instructions guiding the LLM on when to invoke tools (calculations, date/time, policy lookup), when to answer directly, and how to avoid hallucinating missing facts.
3. **Deterministic Tools (`tools/helper_tools.py`)**:
   - `calculate_expression`: Safely evaluates arithmetic and percentage expressions instead of relying on LLM mental math.
   - `get_current_datetime`: Returns the current date, day, and time for a specified IANA timezone (default: `Asia/Kolkata`).
   - `lookup_mock_expense_policy`: Retrieves reimbursement rules for supported expense categories (`travel`, `meals`, `internet`, `books`).
4. **Structured Output Schema (`schemas/responses.py`)**: Enforced a typed response contract (`AgentFinalResponse`) containing `answer`, `tools_used`, and `needs_clarification`.
5. **Single-Agent Runner (`agent/single_agent.py`)**: Configured the LLM (`ChatOpenAI`), bound the tools and `SYSTEM_PROMPT`, and attached `response_format=AgentFinalResponse` with a safe fallback handler.
6. **Interactive CLI Loop (`main.py`)**: Built a terminal chat loop with input sanitization, exit commands (`exit`, `quit`, `bye`), graceful interrupt handling, and formatted output display.

---

## 2. Folder & File Structure

```text
p-01-single-agent/
├── .env                    # Local environment variables (ignored in git/zip)
├── .env.example            # Template for required environment variables
├── pyproject.toml          # Poetry project & dependency configuration
├── poetry.lock             # Locked dependency versions
├── requirements.txt        # Clean pip-compatible dependency list
├── README.md               # Project documentation & workflow guide
├── main.py                 # CLI entry point (user input loop & output formatting)
├── core/
│   ├── __init__.py
│   └── config.py           # Loads API keys and model configuration from .env
├── prompts/
│   ├── __init__.py
│   └── agent_prompt.py     # System prompt defining agent role & tool-use rules
├── schemas/
│   ├── __init__.py
│   └── responses.py        # Pydantic model (AgentFinalResponse) for structured output
├── tools/
│   ├── __init__.py
│   └── helper_tools.py     # @tool functions for math, datetime, and policy lookup
└── agent/
    ├── __init__.py
    └── single_agent.py     # Agent initialization, tool binding, and ask_agent() runner
```

---

## 3. Environment & Setup Guide

### Prerequisites
- Python 3.12+
- Poetry (or `pip` with a virtual environment)
- Valid LLM API key (configured for OpenAI)

### Step 1: Install Dependencies
Using Poetry:
```bash
poetry install
```
Or using `pip`:
```bash
pip install -r requirements.txt
```

### Step 2: Configure Environment Variables
Copy `.env.example` to `.env` and add your credentials:
```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o-mini
```

### Step 3: Run the CLI Assistant
Using Poetry:
```bash
poetry run python main.py
```
Or inside an activated virtual environment:
```bash
python main.py
```

---

## 4. End-to-End Step-by-Step Workflow

```text
User Query (CLI)
      │
      ▼
[ main.py ] ──► Validates input & calls ask_agent(question)
      │
      ▼
[ agent/single_agent.py ] ──► Sends User Query + SYSTEM_PROMPT + Tool Schemas to LLM
      │
      ▼
[ LLM Decision ]
      ├──► Tool Needed? ──► Calls @tool in [ tools/helper_tools.py ]
      │                            │
      │                            ▼
      │                     Returns Tool Output to LLM
      │                            │
      └──► No Tool Needed ─────────┴──► Synthesizes Final Answer
                                              │
                                              ▼
                              Validates via [ schemas/responses.py ]
                                    (AgentFinalResponse)
                                              │
                                              ▼
[ main.py ] ◄── Prints answer, tools_used, and clarification flag
```

### Detailed Execution Flow
1. **Startup (`main.py` -> `core/config.py`)**:
   - `main.py` starts the CLI session and imports `ask_agent` from `agent/single_agent.py`.
   - `core/config.py` loads environment variables (`OPENAI_API_KEY`, `OPENAI_MODEL`) via `python-dotenv`.
   - `single_agent.py` initializes the chat model, attaches the `@tool` functions, `SYSTEM_PROMPT`, and `response_format=AgentFinalResponse`.
2. **User Input Capture (`main.py`)**:
   - Prompts the user (`User: `), strips extra whitespace, ignores blank inputs, and exits cleanly on `exit`, `quit`, `bye`, or `Ctrl+C`.
3. **Intent & Tool Selection (`agent/single_agent.py`)**:
   - `ask_agent(question)` invokes the agent with the user message.
   - The LLM inspects the query against `SYSTEM_PROMPT` and the docstrings/type hints of all bound tools.
4. **Tool Execution vs. Direct Response**:
   - **If a tool matches** (e.g., `"1250 ka 18% GST kitna hoga?"`, `"Aaj ki date kya hai?"`, `"internet expense ki limit kya hai?"`), the agent executes the corresponding Python function in `tools/helper_tools.py` and feeds the deterministic result back to the LLM.
   - **If no tool applies** (e.g., general greetings or out-of-scope knowledge questions), the LLM skips tool calls and generates a direct response from its pre-trained knowledge.
5. **Structured Output Extraction (`schemas/responses.py`)**:
   - The final output is parsed into `AgentFinalResponse` (`answer`, `tools_used`, `needs_clarification`).
   - If `structured_response` is unavailable in any edge case, a fallback wraps the final message text into `AgentFinalResponse`.
6. **CLI Display (`main.py`)**:
   - Prints `AI: <answer>`, displays `[Tools Used: ...]` whenever tools were invoked, and flags `[Note: Clarification needed]` if `needs_clarification` is `True`.

---

## 5. Sample Test Prompts

| Test Scenario               | Sample Prompt                        | Expected Behavior                                              |
| :-------------------------- | :----------------------------------- | :------------------------------------------------------------- |
| **Math Calculation**        | `1250 ka 18% GST kitna hoga?`        | Calls `calculate_expression` and returns exact GST & total     |
| **Date / Time Lookup**      | `Aaj ki date kya hai?`               | Calls `get_current_datetime` and returns current IST date/day  |
| **Policy Lookup**           | `internet expense ki limit kya hai?` | Calls `lookup_mock_expense_policy` and returns broadband limit |
| **General Query (No Tool)** | `Hello, tum kya kar sakte ho?`       | Answers directly without invoking any tool (`tools_used=[]`)   |

---

## 6. Key Takeaways

- **Learned in Project 01**: Prompt boundaries, `@tool` docstring design, deterministic execution vs. LLM reasoning, and Pydantic structured responses.