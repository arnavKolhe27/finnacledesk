# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. it is a Finance help desk employees ask questions through the chat and the backend handles them using handle function each part has its own responsibility which keeps the system simple and organised
Chat page, Server, handle, Agent, Tools --- 1

1. we added an MCP tool server that connects the desk to tools the get_my_expense_claims function tool allows employees to retrieve their own expense claims --- 3A

1. added an AI agent using LangGraph that can decide which tool to call The flow is AI call then tool call then again AI call, with a maximum of 4 AI calls per message --- 3B

1. uses recorded gemini responses in replay mode to run evaluations without making live API calls github actions automatically runs tests and evals on every push helping catch broken rules early --- 6


2. we use RAG to retrieve relevant handbook rules from chromaDB before sending them to gemini found_rule_ids method prevents unsupported rule ids from appearing as sources --- 2

2. we use evals to check whether the AI gives the expected result, including handling hidden instructions correctly we also check hallucination rate and run 14 recorded scenarios to verify consistent behaviour --- 6


3. the claims tool accepts no employee id from the ai it gets the employee identity from trusted system context preventing the ai from accessing another employee's claims --- 3A

3. the guard checks staff IDs before any AI call and refuses requests for another employee's claims the agent also has a limit of 4 calls to prevent endless loops and unnecessary API costs --- 3B

3. the AI is not allowed to approve claims or override financial rules the function decide_claim makes the decision in python and suspicious or unclear claims are handled safely and not sent to the manager --- 4

3. a manager's approval link cannot be forged or modified, and only the first decision is accepted. We enforce this using HMAC-SHA256 signatures and a guarded database update.


4. if gemini fails the system retries up to 3 times if it still does not work it shows a friendly error message instead of crashing --- 1


5. The users message is sent to gemini and the API key is loaded from env we never expose or print the API key --- 1

5. the claims tool reads the employee id from some method not from the user's message this keeps identity under system control --- 3A

6. we use embeddings cosine similarity and ChromaDB they help us find the most relevant handbook rules for a user's question instead of searching only for exact words --- 2

6. used LangGraph's stategygraph to manage the agent workflow it has model and tool steps with edges deciding whether to call a tool again or stop

6. we use a set of vendor, date pairs to detect duplicate claims vendor names are normalized before comparison making duplicate lookup fast even when there are many earlier claims --- 4

6. we use HMAC-SHA256 to sign approval links and hmac.compare_digest() to compare signatures securely. A single guarded sql update with a row count ensures only the first manager decision is recorded.

7. we track token usage response time and API cost gemini provides token counts and LangSmith helps us monitor usage and cost --- 1

7. Each gemini call is traced through LangSmith, which tracks token usage and cost the agent has a maximum of 4 AI calls per message to control usage --- 3B

7. we track gemini token usage and response time through usage_metadata and LangSmith the receipt-reading step uses AI but the final claim decision is made in python without another AI call --- 4

7. replay mode makes no Gemini API calls, so evals use no API credits and have no live-model cost we measure cost and latency in the eval report, along with task success and hallucination rate --- 6


8. I implemented the gemini api call in gemini_client.py including retry handling error handling and token usage tracking --- 1

8. I implemented handbook rule splitting, vector indexing and semantic search using ChromaDB, along with source id validation using rag. --- 2

8. I implemented the get_my_expense_claims MCP tool in finnacle_mcp_server/server.py, which securely returns only the asking employee's claims sorted newest first --- 3A

8. implemented the guard in guard.py and the LangGraph agent in agent.py also tested that another employee's claims are refused before any AI call and that the agent stops after 4 calls --- 3B

8. implemented the function decide_claim in claim_rules.py file which checks meal limits, the 30-day deadline and duplicate claims while sending uncertain cases for manager review --- 4

8. orked on secure manager approvals using signed links, token verification, and a database update that ensures only the first decision is accepted --- 5

8. added two evaluation scenarios -- a normal receipt that should be approved and a receipt containing hidden instructions that should go to manager review. I used Kiro, checked its changes, and verified the results through tests and github actions --- 6