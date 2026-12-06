"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State schema for the agent graph."""
    conversation: list[types.Content]
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    
    # Node functions that close over session and asker_id
    async def model_step(state: AgentState) -> AgentState:
        """Call the AI model and update state."""
        tools = await list_tools(session)
        result = await call_model(state["conversation"], tools)
        
        # Append model's response to conversation
        state["conversation"].append(result["content"])
        
        # Increment AI call counter
        state["ai_calls"] += 1
        
        # Record the step
        state["steps"].append(ai_step(state["ai_calls"], result))
        
        # Accumulate tokens
        usage = result["usage_metadata"]
        state["input_tokens"] += usage["input_tokens"]
        state["output_tokens"] += usage["output_tokens"]
        state["total_tokens"] += usage["total_tokens"]
        
        return state
    
    async def tool_step(state: AgentState) -> AgentState:
        """Call requested tools and update state."""
        # Get the last message (model's reply with tool calls)
        last_content = state["conversation"][-1]
        tool_calls = [part.function_call for part in last_content.parts if part.function_call]
        
        # Call each tool
        calls_and_results = []
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, call.name, dict(call.args), asker_id)
            except Exception as e:
                result = e
            seconds = round(time.time() - start, 2)
            
            # Record the step
            state["steps"].append(make_tool_step(call.name, result, seconds))
            
            # Collect result for citation logic in handler
            if not isinstance(result, Exception):
                state["tool_results"].append({"name": call.name, "data": result})
            
            # Collect for tool_reply
            calls_and_results.append((call, result))
        
        # Add tool results to conversation
        reply = tool_reply(calls_and_results)
        state["conversation"].append(reply)
        
        return state
    
    def route_after_model(state: AgentState) -> str:
        """Route to tools, model, or end based on state."""
        # Stop if we've hit the limit
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        # Check if model requested tools
        last_content = state["conversation"][-1]
        has_tool_calls = any(part.function_call for part in last_content.parts)
        
        if has_tool_calls:
            return "tools"
        else:
            return END
    
    # Build the graph
    graph = StateGraph(AgentState)
    graph.add_node("model", model_step)
    graph.add_node("tools", tool_step)
    graph.set_entry_point("model")
    graph.add_conditional_edges("model", route_after_model, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    
    # Compile and run
    app = graph.compile()
    
    # Initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
    }
    
    # Run the agent
    final_state = await app.ainvoke(initial_state)
    
    # Extract reply from the last model message
    reply = ""
    for content in reversed(final_state["conversation"]):
        if content.role == "model":
            reply = "".join(part.text for part in content.parts if part.text and not part.thought).strip()
            break
    
    # Return result
    return {
        "reply": reply,
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
