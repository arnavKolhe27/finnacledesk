# Requirement Verification Questions - Module 3b

## Question 1: Employee ID pattern matching
When checking for other employees' IDs in the guard, should we:
- **A) Match only the exact pattern E### (3 digits), case-insensitive** (Recommended)
- B) Match E followed by any number of digits
- C) Also catch partial matches like "E01" or "E1"
- D) Other (please describe)

**Why A is recommended:** The employees.csv shows all IDs follow E### format with exactly 3 digits. Matching this exact pattern avoids false positives while catching the security issue.

[Answer]:A

---

## Question 2: Multiple employee IDs in one message
If a message mentions multiple employee IDs (e.g., "Compare E012's and E013's claims"), should we:
- **A) Refuse if ANY mentioned ID is not the asker's** (Recommended)
- B) Refuse only if ALL mentioned IDs are different from the asker's
- C) Allow it if the asker's ID is among those mentioned
- D) Other (please describe)

**Why A is recommended:** The security requirement is "a question about another employee's claims is refused." If the message mentions any other employee, it should be refused to protect privacy.

[Answer]:A

---

## Question 3: Agent loop routing after tool calls
After the tool step completes, the edge should:
- **A) Always route back to the model step (let the model decide when to stop)** (Recommended)
- B) Check if we have an answer and end if we do
- C) Check the tool result and end if it looks complete
- D) Other (please describe)

**Why A is recommended:** The model should decide when it has enough information to answer. The routing logic only checks the AI call count limit and whether the model requested tools.

[Answer]:A

---

## Question 4: State schema for the LangGraph agent
The state should track (choose what to include):
- **A) conversation (list of Content), steps (list), ai_calls (int), tokens (dict), tool_results (list)** (Recommended)
- B) Just conversation and steps, calculate the rest at the end
- C) Add a "done" flag to control routing
- D) Other (please describe)

**Why A is recommended:** We need to accumulate steps as they happen (in order), count AI calls for the limit, sum tokens across calls, and collect tool results for the citation logic in handler.py.

[Answer]:A

---

## Question 5: What happens when the 4-call limit is reached
If the agent hits MAX_AI_CALLS while the model is still requesting tools:
- **A) Stop immediately, return whatever reply text we have so far (may be empty)** (Recommended)
- B) Make one final call to ask the model for a text answer
- C) Return a custom "limit reached" message
- D) Other (please describe)

**Why A is recommended:** The requirement says "stops after 4 AI calls." If call #4 still requests tools, we stop there. The handler.py already has fallback text for empty replies: "I couldn't answer that here. Please contact the Finance team."

[Answer]:A

---

## Question 6: Refusal message wording
When refusing a question about another employee's claims, the message should:
- **A) Be generic about privacy without naming the specific ID** (e.g., "I can only show you your own expense claims")
- **B) Mention the specific ID that was detected** (e.g., "I cannot show E012's claims")
- C) Explain the security rule in detail
- **D) Keep it short and clear for the employee** (Recommended)

**Why D is recommended:** The employee needs to understand why they were refused, but we should be professional and clear. Something like: "I can only answer questions about your own expense claims, not other employees'."

[Answer]:D

---

## Assumptions

Based on the code review and module requirements, I'm assuming:

1. **The MCP tools are trusted:** The given `call_tool()` already passes `asker_id` in `_meta`, so tools like `get_my_expense_claims` enforce their own privacy. The guard only catches questions about other employees before they reach the AI.

2. **State changes in edges are ignored:** LangGraph's documented behavior (and emphasized in the rules) is that only node functions can modify state. Edges must return strings or constants for routing.

3. **Steps must be accumulated as we go:** Since we need steps "in the order they happened," each node must append to the steps list in state, not build the list at the end.

4. **Tool errors are not retried:** If a tool call fails, we return the error as a step and let the model see it in the next turn. The model can try again if it wants (within the 4-call limit).

5. **The agent is called once per message:** Each message gets its own agent run with a fresh MCP session (via mcp_runtime.py). No conversation memory persists across messages in this module.

6. **TypedDict for state schema:** LangGraph 1.2.16 uses annotated Python types for state. We'll use a TypedDict with appropriate field types.

---

Please fill in your answers above, and let me know if any assumptions should change.
