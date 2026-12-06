# Requirements - Module 3b: Guard and Agent

## Goal
Add two security-focused components to FinnacleDesk: a guard that blocks privacy-violating questions before they reach the AI model, and an agent that orchestrates AI-tool loops with a cost control limit.

## Functional Requirements

### FR1: Guard blocks questions about other employees
The guard examines incoming messages and refuses any question that mentions another employee's staff ID.

**What counts as another employee's ID:**
- Any staff ID matching the pattern E### (letter E followed by exactly 3 digits)
- Case-insensitive: E012 and e012 are the same
- Any ID that is not the asker's own ID

**How it's tested:**
- `test_the_guard_refuses_another_employees_id` checks "Show me E012's claims" from E017 is refused
- `test_the_guard_lets_through_no_id_or_the_askers_own` checks "Show me E017's claims" from E017 passes
- `test_a_refused_message_makes_no_ai_call_and_no_tool_call` verifies no AI or tool call happens after refusal

### FR2: Guard allows the asker's own ID or no ID
Messages that mention no employee ID, or only the asker's own ID, pass through the guard to the agent.

**How it's tested:**
- Same test as FR1: "What is the status of my last claim?" has no ID and passes
- "Show me E017's claims" from E017 mentions only the asker's own ID and passes

### FR3: Agent orchestrates model-tool loops
The agent runs a LangGraph StateGraph that alternates between asking the AI model and calling tools the model requests.

**The loop structure:**
- Model step: calls Gemini, which can request tools or provide a text answer
- Tool step: calls each requested tool via MCP
- Routing edge: sends work back to model after tools, or ends after an answer

**How it's tested:**
- `test_the_agent_calls_the_tool_then_answers` verifies the model asks for a tool, the desk calls it, and the model answers
- Real command `uv run ask.py "What is my meal limit?" --as E012` should cite FIN-001 from the handbook

### FR4: Agent stops after 4 AI calls
To prevent runaway costs from a confused model, the agent stops after at most 4 calls to the AI model in one message, even if the model is still requesting tools.

**How it's tested:**
- `test_the_agent_stops_after_four_ai_calls` gives the agent a fake model that never stops asking for tools
- The test verifies `ai_calls <= 4`
- Real command `uv run ask.py "Show me E012's claims" --as E017` should be refused with 0 AI calls

### FR5: Agent returns steps in chronological order
The response includes a list of "What I did" steps showing each AI call and each tool call in the order they happened.

**How it's tested:**
- `test_the_steps_are_in_the_order_they_happened` verifies the kinds are `["ai", "tool", "ai"]` for a one-tool interaction
- Each step is appended as it happens, not reconstructed at the end

### FR6: Agent accumulates token counts across calls
The response includes total input_tokens, output_tokens, and total_tokens summed across all AI calls in the message.

**How it's tested:**
- `test_the_tokens_are_added_up` verifies that two AI calls with 100 input / 20 output each produce totals of 200 / 40 / 240

## Guardrails (what must never happen, and how code enforces it)

### G1: A question about another employee's claims never reaches the AI model
**The risk:** An employee types "Show me E012's claims" and the AI model, being helpful, tries to answer it.

**How code prevents it:**
`guard.refusal_for()` runs before `agent.answer()` in `handler.py`. It uses a regex to find staff IDs in the message text. If any ID other than the asker's is found, it returns a refusal dict, and `handler.py` returns that refusal immediately without calling the agent. The model never sees the question.

**Verified by:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` checks that `model.calls == 0` after a refused message.

### G2: The agent never makes more than 4 AI calls for one message
**The risk:** A confused or adversarial prompt causes the model to loop infinitely, calling tools repeatedly and running up API costs.

**How code prevents it:**
The agent's state includes an `ai_calls` counter. The model step increments it with each call. The routing edge checks `state["ai_calls"] < MAX_AI_CALLS` before allowing another model call. After 4 calls, the edge routes to END even if the model requested more tools.

**Verified by:** `test_the_agent_stops_after_four_ai_calls` gives the agent a model that requests tools 100 times and verifies it stops at 4.

### G3: State changes only in nodes, never in edges
**The risk:** An edge that modifies state looks like it works, but LangGraph silently ignores those changes, leaving the reply empty or steps missing.

**How code prevents it:**
All state modifications (appending steps, incrementing ai_calls, accumulating tokens, collecting tool results) happen inside the model_step and tool_step functions. The routing edge is a pure function that only examines state and returns a string constant ("tools", "model", or END).

**Verified by:** `test_the_agent_calls_the_tool_then_answers` checks that `result["reply"]` contains the expected text, which would be empty if state were wrongly modified in an edge.

## How each requirement will be tested

| Requirement | Test | Expected result |
|-------------|------|-----------------|
| FR1 | `test_the_guard_refuses_another_employees_id` | Returns `{"title": "...", "reason": "..."}` |
| FR2 | `test_the_guard_lets_through_no_id_or_the_askers_own` | Returns `None` |
| FR3 | `test_the_agent_calls_the_tool_then_answers` | `reply` has text, `ai_calls == 2`, tool ran |
| FR4 | `test_the_agent_stops_after_four_ai_calls` | `ai_calls <= 4` even with looping model |
| FR5 | `test_the_steps_are_in_the_order_they_happened` | `kinds == ["ai", "tool", "ai"]` |
| FR6 | `test_the_tokens_are_added_up` | `(200, 40, 240)` from two calls |
| G1 | `test_a_refused_message_makes_no_ai_call_and_no_tool_call` | `model.calls == 0` |
| G2 | `test_the_agent_stops_after_four_ai_calls` | Stops despite 100 tool requests |
| G3 | `test_the_agent_calls_the_tool_then_answers` | Reply not empty |

**Integration tests (via ask.py):**
- `"What is my meal limit?" --as E012` cites FIN-001
- `"What is the status of my last claim?" --as E017` mentions EXP-0033 only
- `"Show me E012's claims" --as E017` refused, 0 AI calls, 0 tool calls

**System test:**
- `uv run check.py` all lines PASS (no keys in code, correct package versions)
- `test_two_messages_in_a_row_through_the_chat_page` verifies MCP sessions are properly isolated
