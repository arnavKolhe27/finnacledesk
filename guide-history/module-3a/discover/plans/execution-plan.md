# Execution Plan - Module 3a

## Files to Add or Change

**Changed:**
1. `finnacle_mcp_server/server.py` - Add the `get_my_expense_claims` tool function

**Not changed:**
- `tests/test_module3a.py` (locked, given)
- `mcp_runtime.py` (given, already works)
- `data/expense_claims.csv` (given data)
- `data/employees.csv` (given data)
- `pyproject.toml` (mcp 1.30.0 already pinned)

## Tests to Write

No new test files needed. The module's tests are already complete in the locked `tests/test_module3a.py`:
- Tool existence check
- Privacy enforcement (only own claims returned)
- Sort order (newest first by `submitted_on`)
- Field completeness and format
- Zero-input validation
- Missing asker error handling
- Unknown employee handling (empty list)

The success criteria add CLI verification with `tools_check.py` as E017 and E012.

## Work Units

This module has one unit of work:

**Unit 1: Add the get_my_expense_claims tool to server.py**
- Create a Pydantic model with no fields (empty input schema)
- Write the tool function with `@mcp.tool()` decorator
- Read asker_id from `ctx.request_context.meta` using `getattr()`
- Raise RuntimeError if asker_id is None
- Read and parse `data/expense_claims.csv`
- Filter claims to match the asker's employee_id
- Sort by `submitted_on` descending (newest first)
- Return as JSON with all CSV columns
- Log the call to stderr using `logger.info()`
- Write a comprehensive docstring for the AI model describing output format

## What We Will Not Do

- Not caching CSV data in memory (read on each call, keeping it simple for this learning module)
- Not adding pagination (one employee won't have thousands of claims)
- Not adding date range or status filters (the AI model can filter the JSON result)
- Not reading `employees.csv` (unnecessary dependency; unknown employees just get empty results)
- Not changing the tool description after module 3b (the agent will be built separately)

