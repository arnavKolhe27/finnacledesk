# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py` - Implement the guard
**What:** Fill in `refusal_for(text, asker_id)` to detect and refuse questions about other employees.

**Implementation:**
- Use regex `r'\b[Ee]\d{3}\b'` to find all staff IDs (E### case-insensitive)
- Compare each found ID against `asker_id` (case-insensitive comparison)
- If any ID doesn't match the asker's, return `{"title": "...", "reason": "..."}`
- Otherwise return `None`

**Why this order:** The guard must be working first so we can test refusals independently before building the agent.

### 2. `agent.py` - Implement the agent
**What:** Fill in `answer(session, text, asker_id)` as a LangGraph StateGraph with model step, tool step, and routing edge.

**Implementation:**
- Define state schema using TypedDict with: conversation, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results
- Create model_step node: calls `call_model()`, appends ai_step, increments ai_calls, accumulates tokens
- Create tool_step node: calls `call_tool()` for each request, appends tool_step for each, collects results
- Create routing edge: checks ai_calls < MAX_AI_CALLS and whether model requested tools
- Build StateGraph, compile, invoke with initial state
- Extract and return the final dict with reply, steps, ai_calls, tokens, tool_results

**Why this order:** The agent depends on the guard already being in handler.py (which it is), but can be tested independently with the fake model in tests.

## Tests to Write

**No new test files needed.** The locked test file `tests/test_module3b.py` already contains all required tests:
- Guard tests: refuses other IDs, allows own ID or none
- Agent tests: calls tools then answers, maintains step order, sums tokens, stops at 4 calls
- Integration test: two messages through chat page route

**If I want extra tests** (optional), I'll create `tests/test_module3b_extra.py` without modifying the locked file.

## What Will Not Be Done

The following are mentioned in the rules as being in the full build but not part of this module:
- **Conversation memory across messages:** Each message is independent in this module
- **Questions back to the user:** The agent answers immediately without asking clarifying questions
- **YAML allow-list for sensitive topics:** No topic filtering beyond the employee ID guard

## Verification Steps

After implementing both files:
1. Run `uv run pytest tests/test_module3b.py` - all 7 tests must pass
2. Run `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
3. Run `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033
4. Run `uv run ask.py "Show me E012's claims" --as E017` - should be refused with 0 AI/tool calls
5. Run `uv run check.py` - all lines must pass

## Order of Work

1. Implement `guard.refusal_for()` first (simpler, no dependencies)
2. Implement `agent.answer()` second (needs LangGraph setup)
3. Run tests after each implementation
4. Run all verification commands to confirm integration
