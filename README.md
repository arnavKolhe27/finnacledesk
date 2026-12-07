# FinnacleDesk

An AI-powered employee service desk. FinnacleDesk answers workplace questions from an internal handbook, reads and processes expense receipts, and routes claims through a rule-based approval flow, with a human in the loop wherever a decision carries real weight.

This repository contains **Module 1** of the project.

---

## Table of Contents

1. [Overview](#overview)
2. [Key Features](#key-features)
3. [How It Works](#how-it-works)
4. [Tech Stack](#tech-stack)
5. [Project Structure](#project-structure)
6. [Getting Started](#getting-started)
7. [Configuration](#configuration)
8. [Usage](#usage)
9. [Testing and Evaluation](#testing-and-evaluation)
10. [Author](#author)

---

## Overview

Most employee questions are repetitive. How many leave days do I have? Can I claim this cab fare? Who approves a purchase over a certain amount? The answers already exist in a handbook, but finding them takes time and getting them wrong is costly.

FinnacleDesk puts a conversational agent in front of that knowledge. It looks up the relevant policy, grounds its answer in the handbook, and takes action through a set of well-defined tools. Anything that needs a decision, such as approving a claim, goes through explicit rules and an approval step rather than being left to the model alone.

## Key Features

- **Handbook question answering.** Policies are indexed into a vector store and retrieved at query time, so answers come from the source document and not from guesswork.
- **Receipt reading.** Uploaded receipts are parsed into structured claim data.
- **Rule-based claim decisions.** Claims are evaluated against explicit policy rules, which keeps outcomes consistent and easy to audit.
- **Human approval flow.** Claims that need review are surfaced on approval pages for a person to accept or reject.
- **MCP tool server.** Business actions are exposed through a Model Context Protocol server, giving the agent a clean and controlled tool interface.
- **Guardrails.** A dedicated guard layer checks requests and responses before they reach the user.
- **Evaluation suite.** Prompts and behaviors are measured with evals, not just checked by eye.

## How It Works

1. A user sends a question or uploads a receipt through the UI or API.
2. The guard layer screens the input.
3. The agent decides whether it needs the handbook, the claims store, or a tool call.
4. For policy questions, relevant handbook sections are retrieved and used to compose the answer.
5. For claims, the receipt is read, the rules engine produces a decision, and anything uncertain is sent to a person for approval.
6. The response is checked again and returned, with every step traceable.

## Tech Stack

| Area | Technology |
| --- | --- |
| Language | Python 3.12 or newer |
| API | FastAPI, Uvicorn |
| LLM | Google Gemini via `google-genai` |
| Agent orchestration | LangGraph |
| Tool protocol | Model Context Protocol (`mcp`) |
| Retrieval | ChromaDB |
| Validation | Pydantic |
| Observability | LangSmith |
| Reliability | Tenacity for retries, HTTPX for HTTP |
| Testing | Pytest, Pytest-cov |
| Package management | uv |

## Project Structure

```
finnacledesk/
├── agent.py                 Core agent logic
├── main.py                  Application entry point
├── app_now.py               Application runner
├── handler.py               Request handling
├── guard.py                 Input and output guardrails
├── gemini_client.py         Gemini API client
├── model_mode.py            Model configuration and modes
├── model_tools.py           Tool definitions exposed to the model
├── mcp_runtime.py           MCP runtime integration
├── finnacle_mcp_server/     MCP server for business actions
│
├── build_index.py           Builds the handbook search index
├── handbook_search.py       Retrieval over the indexed handbook
├── handbook/                Source handbook content
│
├── receipt_reader.py        Extracts data from receipts
├── receipt_flow.py          End to end receipt processing
├── receipts/                Sample receipts
│
├── claim_rules.py           Policy rules for claims
├── claim_decision.py        Decision logic built on the rules
├── claims_store.py          Claim persistence
├── approvals.py             Approval workflow
├── approval_pages.py        Approval pages for reviewers
├── links.py                 Link handling
│
├── ui/                      Frontend
├── data/                    Application data
├── evals/                   Evaluation scripts
├── tests/                   Test suite
├── labs/                    Guided lab exercises
├── checklists/              Project checklists
├── guide-docs/              Guide documentation
├── guide-history/           Guide revision history
│
├── ask.py                   Quick command line question helper
├── check.py                 Environment and setup check
├── tools_check.py           Tool wiring check
│
├── SETUP.md                 Detailed setup notes
├── .env.example             Environment variable template
├── pyproject.toml           Project metadata and dependencies
└── uv.lock                  Locked dependency versions
```

## Getting Started

### Prerequisites

- Python 3.12 or newer
- [uv](https://docs.astral.sh/uv/) for dependency management
- A Google Gemini API key
- Optionally, a LangSmith API key for tracing

### Installation

```bash
# Clone the repository
git clone https://github.com/arnavKolhe27/finnacledesk.git
cd finnacledesk

# Install dependencies, including the dev group
uv sync

# Create your environment file
cp .env.example .env
```

Open `.env` and fill in your keys. On Windows PowerShell, use `Copy-Item .env.example .env` for the copy step.

### Build the handbook index

```bash
uv run python build_index.py
```

### Verify your setup

```bash
uv run python check.py
```

For a fuller walkthrough, see [SETUP.md](SETUP.md).

## Configuration

All configuration lives in the `.env` file. Use `.env.example` as the reference for the exact variable names. Typically you will set:

| Variable | Purpose |
| --- | --- |
| Gemini API key | Authenticates calls to the language model |
| LangSmith settings | Enables tracing and observability (optional) |

Never commit your real `.env` file. It is already listed in `.gitignore`.

## Usage

Start the application:

```bash
uv run python main.py
```

Or ask a question straight from the terminal:

```bash
uv run python ask.py "How many casual leaves do I get in a year?"
```

If you prefer to serve the API directly with Uvicorn, point it at the app defined in `main.py`.

## Testing and Evaluation

Run the test suite:

```bash
uv run pytest
```

Run it with coverage:

```bash
uv run pytest --cov
```

Test output is intentionally compact, with one short line per failure, so it is clear what is missing without scrolling through long tracebacks.

Behavioral evaluations live in the `evals/` folder. Run these whenever you change prompts, rules, or retrieval settings, since small edits can shift model behavior in ways unit tests will not catch.

## Author

**Arnav Kolhe**
GitHub: [@arnavKolhe27](https://github.com/arnavKolhe27)
