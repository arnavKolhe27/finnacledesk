# Code Generation Plan - Module 3b

## Step 1: Implement guard.refusal_for() in guard.py
- [x] Import `re` module at the top
- [x] Define regex pattern `r'\b[Ee]\d{3}\b'` to match staff IDs (E### case-insensitive)
- [x] Use `re.findall()` to extract all staff IDs from the message text
- [x] Convert asker_id to uppercase for comparison
- [x] Loop through found IDs: if any ID (uppercased) != asker_id, return refusal dict
- [x] Refusal dict has keys "title" and "reason" with clear employee-facing messages
- [x] If no other employee IDs found, return None

**Why this works:** The regex `\b[Ee]\d{3}\b` matches word boundaries, so "E012" and "e012" are caught but "BE012" or "E0123" are not. Case-insensitive comparison ensures E012 == e012.

## Step 2: Define state schema in agent.py
- [x] Import required types: `TypedDict` from typing, `Annotated` from typing_extensions or typing
- [x] Import LangGraph: `StateGraph`, `END` from langgraph.graph
- [x] Import model_tools helpers: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Import google.genai.types for `Content` type
- [x] Define `AgentState` TypedDict with fields:
  - `conversation`: list of Content objects
  - `steps`: list of step dicts
  - `ai_calls`: int
  - `input_tokens`: int
  - `output_tokens`: int
  - `total_tokens`: int
  - `tool_results`: list of tool result dicts
- [x] Keep MAX_AI_CALLS = 4 constant as defined

**Why TypedDict:** LangGraph 1.2.16 uses Python type annotations to define state schemas. TypedDict provides clear field names and types.

## Step 3: Implement model_step() function
- [x] Define `async def model_step(state: AgentState) -> AgentState`
- [x] Get tools list: `tools = await list_tools(session)` - needs session from closure
- [x] Call model: `result = await call_model(state["conversation"], tools)`
- [x] Append model's content to conversation: `state["conversation"].append(result["content"])`
- [x] Increment ai_calls counter: `state["ai_calls"] += 1`
- [x] Create and append ai_step: `state["steps"].append(ai_step(state["ai_calls"], result))`
- [x] Accumulate tokens: add result["usage_metadata"] values to state token counters
- [x] Return modified state

**Why this works:** The model step calls the AI, adds its response to the conversation (needed for Gemini's thought signatures), tracks the call count, records the step, and sums tokens.

## Step 4: Implement tool_step() function
- [x] Define `async def tool_step(state: AgentState) -> AgentState`
- [x] Get the last message in conversation (the model's reply with tool calls)
- [x] Extract tool_calls from the last Content (from function_call parts)
- [x] Loop through each tool call:
  - Call the tool: `result = await call_tool(session, call.name, call.args, asker_id)`
  - If exception, catch it and store the exception as result
  - Record timing for the step
  - Append tool_step to state["steps"]
  - Append `{"name": call.name, "data": result}` to state["tool_results"]
  - Collect (call, result) tuple for tool_reply
- [x] Create tool reply message: `reply = tool_reply(calls_and_results)`
- [x] Append reply to conversation
- [x] Return modified state

**Why this works:** The tool step extracts what tools the model requested, calls each one via MCP (with error handling), records each tool call as a step, and adds the results to the conversation for the model's next turn.

## Step 5: Implement routing function
- [x] Define `def route_after_model(state: AgentState) -> str`
- [x] Check if ai_calls >= MAX_AI_CALLS: return END (stop due to limit)
- [x] Get last message in conversation
- [x] Check if it has tool_calls (function_call parts): return "tools" (call tools next)
- [x] Otherwise return END (model provided text answer, we're done)

**Why this works:** The routing edge checks the two end conditions (call limit or final answer) and decides whether to call tools or stop. It's a pure function that only reads state.

## Step 6: Build and compile the StateGraph
- [x] Inside answer(), create `graph = StateGraph(AgentState)`
- [x] Add nodes: `graph.add_node("model", model_step_wrapper)` and `graph.add_node("tools", tool_step_wrapper)`
- [x] Set entry point: `graph.set_entry_point("model")`
- [x] Add conditional edge from model: `graph.add_conditional_edges("model", route_after_model, {"tools": "tools", END: END})`
- [x] Add edge from tools back to model: `graph.add_edge("tools", "model")`
- [x] Compile: `app = graph.compile()`

**Why this structure:** Model → (route) → Tools → Model → (route) → END. The loop continues until the model answers or we hit the limit.

## Step 7: Create node wrapper functions and invoke
- [x] Define wrappers for model_step and tool_step that close over session and asker_id
- [x] Create initial state with user message: `conversation = [types.Content(role="user", parts=[types.Part(text=text)])]`
- [x] Initialize other state fields: empty steps list, 0 counters, empty tool_results
- [x] Invoke the graph: `final_state = await app.ainvoke(initial_state)`
- [x] Extract reply text from last model message in conversation (if any)
- [x] Return dict with reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results

**Why this works:** The wrappers give the node functions access to session and asker_id. The graph runs until it reaches END, and we extract the final state to return.

## Step 8: Handle edge cases
- [x] If conversation ends with no model text (hit limit while requesting tools), reply is ""
- [x] Empty reply is fine: handler.py has fallback text "I couldn't answer that here"
- [x] Tool errors are caught as exceptions and recorded in steps, model sees them in next turn
- [x] Session is managed by mcp_runtime.run_with_mcp, we just use it

**Why this matters:** The 4-call limit can interrupt the model mid-loop. The empty reply signals this, and the handler provides a user-friendly fallback.

## Verification After Each Step
- After Step 1 (guard): run `uv run pytest tests/test_module3b.py -k guard` - 3 guard tests should pass
- After Step 7 (agent complete): run `uv run pytest tests/test_module3b.py` - all 7 tests should pass
- After Step 8 (edge cases): run all 5 success criteria commands
