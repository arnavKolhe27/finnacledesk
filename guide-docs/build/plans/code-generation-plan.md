# Code Generation Plan — Module 4

## Step 1: Parse the expense date
- [x] Parse `claim["expense_date"]` from string "YYYY-MM-DD" to `datetime.date` using `date.fromisoformat()`
- [x] This ensures we compare dates as date objects, not strings (requirement G3)

## Step 2: Build the duplicate lookup set
- [x] Create a set comprehension from `earlier_claims` to hold `(normalized_vendor, expense_date)` tuples
- [x] Normalize each vendor by removing all spaces with `"".join(vendor.split())` and converting to uppercase with `.upper()`
- [x] This makes duplicate checks O(1) lookups regardless of how many earlier claims exist

## Step 3: Check FIN-001 meal limit
- [x] Look up the employee's grade in `rules["meal_limit"]` to get the limit
- [x] If the grade is not in the dict (unknown grade), the check fails
- [x] Compare `claim["amount"]` to the limit: pass if `amount <= limit`, fail otherwise
- [x] Create the check dict with `rule_id="FIN-001"`, `name="Meal limit for grade"`, `checked=` description showing amount vs limit, and `passed=` boolean

## Step 4: Check FIN-003 deadline
- [x] Calculate the age in days: `(today - expense_date).days`
- [x] Compare to `rules["max_age_days"]`: pass if `age <= max_age_days`, fail otherwise
- [x] Create the check dict with `rule_id="FIN-003"`, `name="Expense within deadline"`, `checked=` description showing the age and limit, and `passed=` boolean

## Step 5: Check FIN-008 duplicate
- [x] Normalize the current claim's vendor the same way as step 2
- [x] Look up `(normalized_vendor, claim["expense_date"])` in the duplicate set
- [x] Pass if not in the set (not a duplicate), fail if found
- [x] Create the check dict with `rule_id="FIN-008"`, `name="Not a duplicate"`, `checked=` description saying whether a match was found, and `passed=` boolean

## Step 6: Determine the final decision
- [x] Start with `decision = "approved"` and `decided_by = "AUTO-001"`
- [x] If FIN-003 check failed, set `decision = "refused"` and `decided_by = "FIN-003"`
- [x] If FIN-008 check failed, set `decision = "refused"` and `decided_by = "FIN-008"` (this overwrites FIN-003 if both failed, giving FIN-008 precedence)
- [x] If FIN-001 check failed, set `decision = "manager_review"` and `decided_by = ""` (this overwrites refusals, because over-limit claims go to a manager, not automatic refusal)
- [x] If all three checks passed, leave as "approved" and "AUTO-001"

## Step 7: Return the result
- [x] Return a dict with keys `decision`, `decided_by`, and `checks` (the list of three check dicts)

## Step 8: Run tests and verify
- [x] Run `uv run pytest tests/test_module4.py` and confirm all 11 tests pass
- [x] Run `uv run pytest` and confirm all earlier module tests still pass
- [x] Run the integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` and confirm "Approved automatically (AUTO-001)"
- [x] Run `uv run check.py` and confirm all checks pass
