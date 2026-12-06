# Requirements - Module 3a: Employee Expense Claims Tool

## Goal

Add the `get_my_expense_claims` tool to the MCP server so that employees can retrieve their own expense claims through the AI desk. This tool enforces data privacy: an employee sees only their own claims, never anyone else's, regardless of how they phrase their question.

## Functional Requirements

**FR1: Tool returns employee's own claims only**
The tool reads `data/expense_claims.csv` and returns all claims where `employee_id` matches the asker's ID, with no input parameters. The asker's ID comes from the request metadata (`_meta.asker_id`), which the desk sets and the AI model never sees.

**FR2: Claims returned newest first**
Claims are sorted by `submitted_on` date in descending order (most recent submission first).

**FR3: Complete claim data in JSON**
Each claim includes all CSV columns as JSON fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates use YYYY-MM-DD format. Amounts are numbers representing rupees.

**FR4: No input parameters**
The tool accepts zero inputs. A Pydantic model with no fields enforces this, so the AI model has no way to specify an employee ID in the tool arguments.

**FR5: Empty result for no claims**
If the asker has no claims in the CSV, the tool returns an empty list `[]`.

## Guardrails (what must never happen)

**G1: No cross-employee data access**
The tool must never return claims from a different employee, even if the AI model is instructed to ask for them. This is enforced by reading the asker from system metadata only, with no input parameter for employee ID.

**How enforced:** The tool reads `asker_id` with `getattr(ctx.request_context.meta, "asker_id", None)` and filters the CSV to that one employee. The Pydantic input model has zero fields.

**G2: No execution without asker identification**
If the request has no `asker_id` in its metadata, the tool must fail with a clear error. It must never return all claims or proceed without knowing who is asking.

**How enforced:** If `asker_id` is `None`, raise `RuntimeError("No asker_id in request metadata")` before reading the CSV.

**G3: No output contamination**
The MCP server communicates over standard output. Any print statement breaks the protocol. The tool must log to standard error only.

**How enforced:** Use `logger.info()` for logging, never `print()`. The logger is already configured in `server.py` to write to stderr.

## How Each Requirement Will Be Tested

**FR1 (own claims only):** `test_an_employee_sees_only_their_own_claims` calls the tool as E017 and verifies the result contains only claim EXP-0033 (which belongs to E017).

**FR2 (newest first):** `test_claims_come_newest_first` calls the tool as E012, who has two claims, and verifies they appear in the order EXP-0031, EXP-0027 (submitted 2026-12-02 and 2026-11-21).

**FR3 (complete data):** `test_each_claim_has_the_described_fields` checks that one claim has all eight fields and that `expense_date` is formatted as YYYY-MM-DD.

**FR4 (no inputs):** `test_the_tool_takes_no_inputs` reads the tool's input schema and verifies it has no properties.

**FR5 (empty for no claims):** `test_an_unknown_employee_gets_no_claims` calls the tool as E999 (not in CSV) and expects `[]`.

**G2 (asker required):** `test_a_call_with_no_asker_is_refused` calls the tool without setting `_meta` and verifies it returns an error mentioning "asker".

**G1 and G3:** Verified by all tests passing (no cross-employee leaks, no broken protocol).

The module also runs `tools_check.py --as E017` and `--as E012` to confirm real CLI behavior, and `check.py` to verify code style.

