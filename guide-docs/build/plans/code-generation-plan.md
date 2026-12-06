# Code Generation Plan - Module 3a

## Implementation Steps

### 1. Create the Input Model
- [x] Add a Pydantic `BaseModel` class named `GetMyExpenseClaimsInput` with no fields
- [x] This enforces that the tool accepts zero arguments, preventing the AI model from specifying an employee ID

### 2. Write the Tool Function Signature
- [x] Add `@mcp.tool()` decorator to register the function
- [x] Name the function `get_my_expense_claims`
- [x] Add `ctx: Context` parameter to access request metadata
- [x] Set return type as `str` (JSON string)

### 3. Write the Comprehensive Docstring
- [x] State that the tool retrieves the current employee's own expense claims
- [x] Specify "Takes no input" explicitly
- [x] List all output fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`
- [x] Document date format as YYYY-MM-DD
- [x] Document amount as a number in rupees
- [x] State that claims are returned newest first (by submission date)

### 4. Extract and Validate the Asker
- [x] Use `asker_id = getattr(ctx.request_context.meta, "asker_id", None)` to read who is asking
- [x] Check if `asker_id is None`
- [x] If None, raise `RuntimeError("No asker_id in request metadata")`
- [x] Log the call with `logger.info("get_my_expense_claims called by %s", asker_id)`

### 5. Read and Parse the CSV
- [x] Import `csv` module at the top of the file
- [x] Import `Path` from `pathlib` at the top of the file
- [x] Construct the CSV path: `Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open the file with UTF-8 encoding
- [x] Use `csv.DictReader` to read rows as dictionaries
- [x] Handle file not found by raising a clear error

### 6. Filter Claims for the Asker
- [x] Iterate through CSV rows
- [x] Keep only rows where `row["employee_id"] == asker_id`
- [x] Store matching claims in a list

### 7. Sort Claims by Submission Date
- [x] Sort the claims list by `submitted_on` field in descending order (newest first)
- [x] Use `sorted(claims, key=lambda c: c["submitted_on"], reverse=True)`

### 8. Convert Amount to Number
- [x] For each claim, convert the `amount` field from string to integer: `int(row["amount"])`
- [x] This happens during the filtering step (step 6)

### 9. Return as JSON
- [x] Use `json.dumps(claims, ensure_ascii=False)` to serialize the list
- [x] Return the JSON string

### 10. Verify Implementation Details
- [x] Confirm no `print()` statements exist (only `logger` calls)
- [x] Confirm the Pydantic input model is used (even though FastMCP doesn't require it in the signature for zero-input tools, it documents the design)
- [x] Confirm all CSV columns are preserved in the output

