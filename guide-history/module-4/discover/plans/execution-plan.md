# Execution Plan — Module 4

## Files to Change

### 1. `claim_rules.py` (modify)
Replace the `NotImplementedError` stub in `decide_claim()` with the implementation of three rules: FIN-001 meal limit check, FIN-003 deadline check, and FIN-008 duplicate check. The function will:
- Parse the expense date string to a `datetime.date` object
- Build a set of normalized (vendor, date) pairs from `earlier_claims` for fast duplicate lookup
- Check each rule in order and record the check result
- Determine the final decision and `decided_by` based on which checks pass

This is the only file that changes in this module.

## Tests to Write

No new test files. The locked tests in `tests/test_module4.py` define the requirements completely. If I want to add extra tests (for example, edge cases like leap years or unicode in vendor names), I would create `tests/test_module4_extra.py`, but that's not needed to complete the module.

## Tests to Run

1. `uv run pytest tests/test_module4.py` — the 11 locked tests that define the contract
2. `uv run pytest` — all tests including earlier modules (1, 2, 3a, 3b) to confirm nothing broke
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` — integration test through the full receipt flow
4. `uv run check.py` — code quality checks (linting, formatting)

## What We Will Not Do

- Change the locked test file `tests/test_module4.py`
- Modify the given files `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, or `handler.py`
- Add configuration files or change the rule card CSV
- Write helper functions outside `decide_claim()` — the entire implementation fits in one function
- Add logging, metrics, or telemetry — this is a pure function for learning
- Optimize prematurely — the set-based duplicate check is already efficient

## Implementation Notes

The implementation is straightforward because the requirements and tests are precise:
- Vendor normalization uses `"".join(vendor.split()).upper()` to remove all spaces and convert to uppercase
- Date comparison uses `(today - expense_date).days <= rules["max_age_days"]`
- The duplicate set is built once at the start: `{("".join(c["vendor"].split()).upper(), c["expense_date"]) for c in earlier_claims}`
- Each check creates a dict with `rule_id`, `name`, `checked`, and `passed`
- The final decision logic: if all pass → "approved"; if FIN-008 fails → "refused" by FIN-008; if FIN-003 fails → "refused" by FIN-003; otherwise → "manager_review"
