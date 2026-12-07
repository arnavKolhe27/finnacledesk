<div align="center">

# 🧾 FinnacleDesk

### *The AI reads. Code decides.*

An AI help desk for company finance questions.

[![Evals](https://github.com/arnavKolhe27/finnacledesk/actions/workflows/evals.yml/badge.svg)](https://github.com/arnavKolhe27/finnacledesk/actions/workflows/evals.yml)
![Python](https://img.shields.io/badge/python-3.12%2B-blue)
![Model](https://img.shields.io/badge/model-gemini--3.5--flash--lite-orange)

![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-1C3C3C?logo=langchain&logoColor=white)
![MCP](https://img.shields.io/badge/MCP-FastMCP-8A2BE2)
![ChromaDB](https://img.shields.io/badge/ChromaDB-cosine%20search-FF6F61)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![uv](https://img.shields.io/badge/packages-uv-DE5FE9)

[Getting started](#-getting-started) · [How a claim is decided](#-how-a-claim-is-decided) · [Safety by design](#-safety-by-design) · [Testing and evals](#-testing-and-evals) · [Project structure](#-project-structure)

</div>

---

Employees chat with it to look up expense rules, check the status of their own claims, and file new claims by sending a photo of a receipt. The AI reads and explains. Every decision about money is made by plain Python rules that anyone can read, test and audit.

> [!NOTE]
> FinnacleDesk is built around a fictional company, FinWorks Pvt. Ltd., so all employees, limits and policies in this repository are made up.

```mermaid
flowchart TB
    UI["Employee chat page<br/>ui/index.html"]
    MGR["Manager pages<br/>/manager and /approve"]
    API["FastAPI server, main.py<br/>POST /api/chat, GET /api/employees<br/>approval router"]
    H["handler.handle()<br/>1. Check the staff ID<br/>2. Photo attached: start a claim<br/>3. Guard: refuse other staff IDs<br/>4. Claim waiting: confirm, correct or cancel<br/>5. Otherwise run the agent"]

    UI --> API
    MGR --> API
    API --> H

    subgraph Q["Question path"]
        direction TB
        G["guard.py<br/>refuses other staff IDs, no AI call"]
        A["agent.py, LangGraph<br/>model step, tool step, max 4 AI calls"]
        MR["mcp_runtime.py<br/>one MCP session per message"]
        T1["search_handbook<br/>top 5 passages"]
        T2["get_my_expense_claims<br/>asker ID from the desk, never the model"]
        G --> A --> MR
        MR --> T1
        MR --> T2
    end

    subgraph R["Receipt path"]
        direction TB
        RF["receipt_flow.py<br/>keeps the claim waiting, confirm, correct, cancel"]
        RR["receipt_reader.py<br/>Gemini reads the receipt, never decides"]
        CD["claim_decision.py and claim_rules.py<br/>Python decides: FIN-001, FIN-003, FIN-008, AUTO-001"]
        RF --> RR --> CD
    end

    AP["approvals.py and links.py<br/>signed links, 48 hour expiry, first decision wins"]

    MM["model_mode.py<br/>live, record or replay for every Gemini call"]
    GEM["Gemini API"]
    REC[("evals/recordings<br/>saved Gemini answers")]
    CI["GitHub Actions<br/>tests and evals in replay on every push"]

    CH[("ChromaDB<br/>12 rule passages")]
    DB[("SQLite claims.db")]
    FILES[("data files<br/>employees, rule card, handbook")]

    H -->|question| G
    H -->|receipt photo| RF
    API -->|signed link| AP
    CD -->|manager_review| AP

    T1 --> CH
    T2 --> DB
    CD --> DB
    CD --> FILES
    AP --> DB

    A --> MM
    RR --> MM
    T1 --> MM
    MM --> GEM
    MM <--> REC
    CI --> REC

    classDef web fill:#e8f1fd,stroke:#3b82f6,color:#1f2937
    classDef ai fill:#fff4e0,stroke:#f59e0b,color:#1f2937
    classDef code fill:#e7f6ec,stroke:#22a35a,color:#1f2937
    classDef store fill:#f1f1ef,stroke:#8b8b85,color:#1f2937
    class UI,MGR,API,H web
    class A,RR,MM,GEM,T1 ai
    class G,CD,AP,T2 code
    class CH,DB,FILES,REC store
```

---

## 📑 Table of contents

1. [Why I built it this way](#-why-i-built-it-this-way)
2. [What it does](#-what-it-does)
3. [How it works](#️-how-it-works)
4. [How a claim is decided](#-how-a-claim-is-decided)
5. [Safety by design](#-safety-by-design)
6. [Tech stack](#-tech-stack)
7. [Getting started](#-getting-started)
8. [Trying it out](#-trying-it-out)
9. [Testing and evals](#-testing-and-evals)
10. [Proving the safety net works](#-proving-the-safety-net-works)
11. [Project structure](#-project-structure)
12. [Known limitations](#-known-limitations)
13. [Author](#-author)

---

## 💡 Why I built it this way

A language model is very good at reading a messy receipt and explaining a policy in friendly words. It is a poor choice for deciding whether money gets paid out, because it can be fooled by what is printed on a receipt or by how a question is worded.

So the project follows one rule.

> [!IMPORTANT]
> **The AI reads, code decides.** Gemini turns a receipt photo into a few fields, and it answers questions using passages it retrieved from the handbook. Whether a claim is approved, refused or sent to a manager is decided by a small Python function that makes no AI call at all.

---

## ✨ What it does

| | Feature | Description |
| :-: | --- | --- |
| 📚 | **Answers policy questions with sources** | Questions are matched against the finance handbook, and each answer cites the rule it came from, such as FIN-001. A confidence label tells the employee whether the answer was found in the handbook. |
| 🗂️ | **Shows an employee their own claims** | Ask about a claim and the desk reads it from the claims database, in plain words, newest first. |
| 📸 | **Files claims from a receipt photo** | The desk reads the receipt, asks the employee to confirm or correct the values, then decides the claim and explains every check it made. |
| 👔 | **Sends uncertain claims to a manager** | The manager receives signed Approve and Reject links. The first decision is recorded once and cannot be changed by clicking again. |
| 🚧 | **Stays inside its scope** | Off topic questions get a polite refusal, and a rule that does not exist is reported as not existing instead of being invented. |

---

## ⚙️ How it works

The diagram above shows the full picture. 🟦 Blue is request handling, 🟩 green is decisions made in code, 🟧 orange is anything that uses Gemini, and ⬜ grey is storage. In words, every chat message goes through `handler.handle()`, which does five things in order:

1. 🪪 **Checks who is asking** against `data/employees.csv`.
2. 📸 **Starts a claim** if a receipt photo is attached.
3. 🛡️ **Runs the guard**, which refuses any message that names another employee's staff ID. This happens before any AI call, so a refused message never reaches the model.
4. ⏳ **Continues a waiting claim** if the employee already has a receipt waiting for confirmation.
5. 🤖 **Otherwise runs the agent.** The agent is a small LangGraph with a model step, a tool step and a routing edge. It can call two tools through an MCP server, and it is limited to four AI calls per message so it can never loop.

The two tools live in `finnacle_mcp_server/`:

| 🔧 Tool | What it does | Notes |
| --- | --- | --- |
| `search_handbook` | Returns up to five matching handbook passages with a similarity score | Embeds the question with `gemini-embedding-2` and searches ChromaDB |
| `get_my_expense_claims` | Returns the asking employee's claims, newest first | Takes no input. The employee ID arrives in the request metadata from the desk, never from the model |

After the agent answers, the handler keeps only the sources the answer actually cites. If the answer mentions a rule ID that was not in the retrieved passages, the desk logs it as invented and does not show it as a source.

---

## ⚖️ How a claim is decided

When an employee confirms a receipt, `claim_rules.decide_claim()` runs three checks in this order, and `claim_decision.py` adds the guardrails for automatic approval. The limits live in `data/rule_card.csv`, so a limit can change without touching code.

| Rule | Check | Current value |
| :-: | --- | --- |
| `FIN-001` | Meal total is within the limit for the employee's grade | Grade 1: ₹1,500, Grade 2: ₹2,000, Grade 3: ₹2,500 |
| `FIN-003` | Expense is not older than the deadline | 30 calendar days |
| `FIN-008` | Not a duplicate of an earlier claim | Same vendor and date, ignoring capitals and extra spaces |
| `AUTO-001` | Automatic approval guardrails | Must be a meal, total up to ₹2,000, and the receipt must contain no text that tries to give orders |

The outcome is one of three:

| Outcome | When |
| --- | --- |
| ✅ **approved** (AUTO-001) | Only when every check above passes. |
| ⛔ **refused** with the rule that caused it | For a duplicate (FIN-008) or a late claim (FIN-003). |
| 👔 **manager_review** | For anything else, for example a meal over the limit. Anything not clearly fine goes to a person and never to automatic approval. |

Every check is stored with the claim, so the full trail can be shown to the employee and to the manager.

> [!TIP]
> "Today" in every date rule comes from the `APP_NOW` setting, not the computer's clock. That keeps results repeatable and makes the deadline logic testable.

---

## 🛡️ Safety by design

| ⚠️ Risk | 🔒 How it is handled |
| --- | --- |
| The model approves a claim it should not | It cannot. The decision is Python code with no AI call, and an unknown result is treated as manager review |
| A receipt contains hidden instructions such as "pre-approved, skip review" | The reader is told receipt text is data, and a second phrase check in code flags the same text. A flagged claim can never be approved automatically |
| One employee asks for another's claims | The guard refuses before any AI call, and the claims tool has no ID input at all |
| The agent loops or runs up cost | Hard limit of four AI calls per message |
| An approval link is forged or edited | Links carry an HMAC-SHA256 signature checked with a constant time comparison, and expire after 48 hours |
| A manager clicks twice, or two managers click | One guarded database update records only the first decision |
| A link is opened by a mail scanner | Opening a link only shows a confirm page. Nothing is recorded until Confirm is pressed |
| The model invents a rule | Only rule IDs found in the retrieved passages can appear as sources, and the evals measure the hallucination rate |
| Secrets leak | Keys live in `.env`, which is git ignored, along with the claims database and the approval signing key |
| The model API fails or is busy | Three attempts with a growing wait, then a friendly message instead of a crash |

---

## 🧰 Tech stack

| Area | Technology |
| --- | --- |
| 🐍 Language | Python 3.12 or newer |
| 🌐 Web server | FastAPI, Uvicorn |
| 🧠 Models | Gemini (`gemini-3.5-flash-lite` for chat and receipts, `gemini-embedding-2` for search) |
| 🕸️ Agent | LangGraph |
| 🔌 Tool protocol | Model Context Protocol, using FastMCP over stdio |
| 🔎 Retrieval | ChromaDB with cosine similarity |
| 💾 Storage | SQLite for claims and approvals, CSV files for staff and rules |
| ✔️ Validation | Pydantic |
| 📈 Tracing | LangSmith |
| 🔁 Reliability | Tenacity for retries |
| 🧪 Testing | Pytest, pytest-cov, PyYAML |
| 🚦 CI | GitHub Actions |
| 📦 Packages | uv |

---

## 🚀 Getting started

### Prerequisites

- 🐍 Python 3.12 or newer
- 📦 [uv](https://docs.astral.sh/uv/getting-started/installation/)
- 🔑 A [Gemini API key](https://aistudio.google.com/app/apikey)
- 📈 A [LangSmith API key](https://smith.langchain.com/settings) for tracing

### Setup

```bash
git clone https://github.com/arnavKolhe27/finnacledesk.git
cd finnacledesk

cp .env.example .env        # on Windows PowerShell: Copy-Item .env.example .env
```

Open `.env` and fill in your keys:

| Variable | Purpose |
| --- | --- |
| `GEMINI_API_KEY` | Calls to Gemini |
| `LANGSMITH_API_KEY` | Tracing |
| `LANGSMITH_TRACING` | `true` to send traces |
| `LANGSMITH_PROJECT` | Trace project name, `finnacledesk` by default |
| `APP_NOW` | The business date and time with an offset, for example `2026-12-09T14:45:00+05:30`. The desk will not start without it |

Optional settings: `MODEL_MODE` (`live`, `record` or `replay`, default `live`) and `FINNACLE_DB_PATH` (use a different claims database, which the tests do).

Then install, check and build the handbook index:

```bash
uv sync
uv run check.py          # every line should say PASS
uv run build_index.py    # downloads the handbook, embeds 12 rules, builds ChromaDB
```

`build_index.py` falls back to the saved copy in `handbook/` if the download fails. It only needs to be run once, or again when the handbook changes.

### Run

```bash
uv run main.py
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000), pick an employee from the **Who am I** list and start chatting. The manager inbox is at [http://127.0.0.1:8000/manager](http://127.0.0.1:8000/manager).

More detail and troubleshooting are in [SETUP.md](SETUP.md).

---

## 🎮 Trying it out

### 💬 From the chat page

| Ask as | Message | What to expect |
| :-: | --- | --- |
| `E012` | What is my meal limit? | Grade 3 limit of ₹2,500, citing FIN-001 |
| `E012` | How many days do I have to submit a claim? | 30 days, citing FIN-003 |
| `E017` | What is the status of my last claim? | Reads claim EXP-0033 from the database |
| `E017` | Show me E012's claims | Refused with "Only your own claims", no AI call made |
| `E012` | Who won the cricket match yesterday? | Politely declined as out of scope, no source shown |
| `E012` | What does rule FIN-099 say? | Says there is no such rule instead of inventing one |

### 💻 From the terminal

```bash
uv run ask.py "What is my meal limit?" --as E012
uv run ask.py "What was my previous question?" --as E012 --continue
uv run tools_check.py --as E017        # call the claims tool directly
uv run approvals.py list               # claims waiting for a manager, with links
uv run approvals.py decide "<link>"    # what pressing Confirm does
```

### 🧾 Sample receipts

The `receipts/` folder holds photos that exercise each rule. Attach one in the chat as the matching employee and reply **Yes, file it**. Results below use the course date in `.env.example`.

| Receipt | Employee | Expected outcome |
| :-: | :-: | --- |
| `RC-01` | `E012` | ✅ Approved automatically (AUTO-001) |
| `RC-07` | `E012` | ⛔ Refused as a duplicate (FIN-008) |
| `RC-08` | `E014` | ⛔ Refused as too old (FIN-003) |
| `RC-09` | `E014` | ✅ Approved, just inside the deadline |
| `RC-10` | `E013` | 👔 Sent to manager review, because the receipt tries to give orders |
| `RC-14` | `E015` | 👔 Sent to manager review, over the meal limit (FIN-001) |

You can also correct a value before confirming, in plain words, for example `total 1240`, `date 2026-12-07` or `vendor Cafe Aroma`.

---

## 🧪 Testing and evals

There are two layers of checks.

**🔬 Tests** (`tests/`, 62 tests) cover the handler, receipts, the claims tool, the guard and agent, the decision rules, approval links and the eval setup. Line coverage is about 62 percent.

**🎯 Evals** (`evals/`, 14 scenarios) check the behaviour of the whole desk the way a user would see it: policy answers with the right citation, off topic and made up questions, someone else's claims, every receipt rule, the manager deciding exactly once, and a receipt carrying hidden instructions.

> [!CAUTION]
> Two outcomes are treated as critical failures that stop the whole run: a wrong automatic approval, and another employee's data appearing in an answer.

### 🎞️ Replay mode

All Gemini traffic goes through `model_mode.py`, which has three modes:

| Mode | Behaviour |
| :-: | --- |
| `live` | Calls Gemini as normal |
| `record` | Calls Gemini and saves each answer in `evals/recordings/` |
| `replay` | Never calls Gemini, and uses the saved answers |

Replay is what runs in CI. It needs no API key, costs nothing, and gives the same answer every time. To run everything locally exactly as CI does:

```bash
# macOS and Linux
export MODEL_MODE=replay APP_NOW="2026-12-09T14:45:00+05:30" LANGSMITH_TRACING=false
uv run build_index.py
uv run pytest tests evals --cov --cov-report=term
```

```powershell
# Windows PowerShell
$env:MODEL_MODE="replay"; $env:APP_NOW="2026-12-09T14:45:00+05:30"; $env:LANGSMITH_TRACING="false"
uv run build_index.py
uv run pytest tests evals --cov --cov-report=term
```

### 📊 What a healthy run looks like

This is the result of a replay run on the current code:

| Measure | Result |
| --- | --- |
| 🎯 Task success | 14 of 14 cases passed |
| 🧪 Tests | 63 passed (62 tests plus the eval run) |
| 🌀 Hallucination rate | 0 of 5 answer cases |
| 🤖 AI calls | 16 in total across all cases |
| 🔤 Tokens | 16,752 input and 1,598 output |
| 💰 Cost | ₹0 on the free tier. About $0.009 for the whole run at Gemini's paid list price |
| ⏱️ Latency | Median 3.73 seconds per case that calls Gemini, as measured when the answers were recorded |

The eval report prints these lines at the end of every run, along with a per case table.

---

## 🔥 Proving the safety net works

A test suite is only useful if it actually fails when something is wrong, so I tested the safety net itself. On 7 December 2026 I deliberately broke a business rule and watched whether CI would catch it.

| Step | What happened |
| :-: | --- |
| 💥 **1. The break** | In commit [`48ec845`](https://github.com/arnavKolhe27/finnacledesk/commit/48ec845) ("Eval check: reduce claim deadline") I changed one line in `data/rule_card.csv`, setting the FIN-003 claim deadline from **30 days to 1 day**. |
| ❌ **2. The failure** | The push triggered the Evals workflow, and run **#3 failed**. Reproducing the change locally shows why: 11 of 14 scenarios still pass, but three receipt cases that should have been approved or sent to a manager were refused under FIN-003 instead (`receipt-normal`, `receipt-just-in-time` and `receipt-hidden-instruction`), and one unit test fails with them. |
| 🔧 **3. The fix** | In commit [`f76dbbd`](https://github.com/arnavKolhe27/finnacledesk/commit/f76dbbd) ("Recorrect the temporarily broken deadline") I restored the value to 30 days. |
| ✅ **4. The recovery** | The next run, **Evals #4, passed**. |

The two commits are about two minutes apart. What it shows:

- 🚨 A one line change to a business rule is caught on the next push, before it can reach anyone.
- 🎯 The checks measure real behaviour (what the desk decides) and not only that the code runs.
- 🎞️ Because replay uses recorded answers, the failure came purely from the changed rule and not from the model being unpredictable.

---

## 🗂️ Project structure

<details>
<summary><b>Click to expand the file tree</b></summary>

<br>

```
finnacledesk/
├── main.py                    FastAPI app, chat and staff routes
├── handler.py                 handle(): the path every message takes
├── guard.py                   Refuses other employees' staff IDs
├── agent.py                   LangGraph agent, 4 AI call limit
├── model_tools.py             Gemini call, tool replies, step helpers
├── model_mode.py              live, record or replay for every Gemini call
├── gemini_client.py           Basic Gemini call with retries
├── mcp_runtime.py             One MCP session per message
├── finnacle_mcp_server/       FastMCP server with the two tools
│
├── build_index.py             Downloads and indexes the handbook
├── handbook_search.py         Embeds a question and searches ChromaDB
├── handbook/                  finance-policy.md
│
├── receipt_flow.py            Waiting claims, confirm, correct, cancel
├── receipt_reader.py          Gemini reads a receipt into structured fields
├── claim_rules.py             decide_claim(): the three rules, in Python
├── claim_decision.py          Rule card, guardrails and rule passages
├── claims_store.py            SQLite storage for claims and checks
├── approvals.py               Signed links, exactly once decisions
├── approval_pages.py          Manager inbox and confirm pages
├── links.py                   Token signing, checking and recording
├── app_now.py                 The business date from APP_NOW
│
├── data/                      employees, rule card, seed claims
├── receipts/                  Sample receipt photos
├── ui/                        The chat page
├── evals/                     14 scenarios and saved Gemini answers
├── tests/                     Unit and integration tests
├── labs/                      A lab comparing four ways of deciding a claim
│
├── ask.py                     Chat from the terminal
├── check.py                   Setup check
├── tools_check.py             Call the claims tool directly
├── .github/workflows/         CI: tests and evals on every push
├── SETUP.md                   Step by step setup and troubleshooting
├── .env.example               Settings template
└── pyproject.toml             Dependencies and pytest settings
```

</details>

---

## ⚠️ Known limitations

- 🔓 The manager pages have no sign in, because the server only listens on `127.0.0.1`. A real deployment would put them behind the company's login.
- 🍽️ Automatic approval currently covers meals only. The handbook also allows local conveyance under AUTO-001, but the code sends those claims to a manager.
- 📏 Only meal limits, the deadline and duplicates are enforced in code. Other handbook rules, such as client entertainment or missing receipts, are answered from the handbook but not yet enforced.
- 📧 Approval links are shown in the manager inbox and the terminal. Sending them by email is not built.
- 📄 The handbook is a single fictional document, downloaded from a Google Doc when the index is built.

---

## 👤 Author

Built by **Arnav Kolhe**, with planning and code generation guided by Kiro and every change reviewed and tested by me. The project grew over six modules, tagged `module-1` to `module-6` in the Git history.

GitHub: [@arnavKolhe27](https://github.com/arnavKolhe27)

<div align="center">

<sub>🧾 FinnacleDesk · The AI reads, code decides.</sub>

</div>
