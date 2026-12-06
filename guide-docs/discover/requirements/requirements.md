# Requirements — Module 4: decide_claim()

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim should be approved, refused, or sent to manager review using three finance policy rules. The function must be pure Python with no AI calls, file access, database queries, or system clock calls, so it can be tested reliably and can't be manipulated by prompt injection.

## Functional Requirements

### FR1: Check FIN-001 meal limit by grade
The claim amount must be at or under the meal limit for the employee's grade. Grade 1 allows ₹1,500, grade 2 allows ₹2,000, and grade 3 allows ₹2,500. A claim for exactly the limit passes; one rupee over fails. If the grade is unknown (empty string or not in the limits table), the check fails and the claim goes to manager review, because we cannot approve what we cannot verify.

**Test:** `test_exactly_at_the_meal_limit_passes()` confirms ₹2,500 for grade 3 is approved; `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval()` confirms ₹2,501 goes to manager review.

### FR2: Check FIN-003 deadline (30 days)
The expense date must be at most 30 calendar days before today. A claim exactly 30 days old passes; 31 days old is refused. Dates are compared as `datetime.date` objects, never as strings, to avoid timezone or format bugs.

**Test:** `test_thirty_days_old_passes()` and `test_thirty_one_days_old_is_refused_by_fin_003()` define the boundary.

### FR3: Check FIN-008 duplicate detection
A claim is refused if the employee has already filed a claim for the same vendor on the same date. Vendor names are normalized by removing all spaces and converting to uppercase, so "Cafe  Aroma " (with extra spaces) matches "CAFE AROMA". The comparison uses a set of (normalized_vendor, date) pairs built once from `earlier_claims`, making each lookup fast regardless of how many earlier claims exist.

**Test:** `test_a_duplicate_is_refused_by_fin_008()` shows the normalization; `test_same_vendor_on_another_day_is_not_a_duplicate()` shows same vendor with different dates is allowed.

### FR4: Return decision and checks
Return a dict with:
- `decision`: "approved", "refused", or "manager_review"
- `decided_by`: "AUTO-001" if approved, "FIN-003" or "FIN-008" if refused, or "" for manager review
- `checks`: a list of three check dicts, one per rule, each with `rule_id`, `name`, `checked` (a readable description of what was compared), and `passed` (boolean)

All three checks are always performed and recorded, so a manager can see everything that was wrong with a refused claim.

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved()` confirms the structure.

### FR5: Rule precedence
If multiple rules fail, the last failing rule (in check order FIN-001, FIN-003, FIN-008) determines `decided_by`. For example, if a claim is both past the deadline and a duplicate, `decided_by` is "FIN-008".

**Test:** `test_a_duplicate_wins_over_the_deadline()` confirms FIN-008 takes precedence.

## Guardrails

**G1: Anything unclear goes to manager review, never approval.** If a grade is unknown, or any rule check cannot be completed, the decision is "manager_review" with `decided_by` empty. This prevents the system from approving claims it cannot verify. Only claims that clearly pass all three rules are approved.

**How enforced:** The code checks if the grade exists in `rules["meal_limit"]`; if not, FIN-001 fails. The final decision logic only sets "approved" if all three checks pass.

**G2: No side effects or external calls.** `decide_claim()` has no AI calls, file reads, database queries, or clock access. Everything it needs arrives as arguments, making it testable, predictable, and immune to manipulation through prompt injection or file contents.

**How enforced:** Code review and the locked tests, which call `decide_claim()` directly with no external setup.

**G3: Dates are compared as date objects, not strings.** This avoids bugs from timezone handling or unexpected date formats.

**How enforced:** The code parses `claim["expense_date"]` with `datetime.date.fromisoformat()` and compares the result to `today` using subtraction and `.days`.

## How Each Requirement Will Be Tested

- **FR1 FIN-001:** `test_exactly_at_the_meal_limit_passes()`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval()`, `test_the_limit_depends_on_the_grade()`, `test_no_known_limit_for_the_grade_goes_to_the_manager()`
- **FR2 FIN-003:** `test_thirty_days_old_passes()`, `test_thirty_one_days_old_is_refused_by_fin_003()`
- **FR3 FIN-008:** `test_a_duplicate_is_refused_by_fin_008()`, `test_same_vendor_on_another_day_is_not_a_duplicate()`
- **FR4 Structure:** `test_a_claim_that_passes_all_three_rules_is_approved()`, `test_each_check_says_what_was_compared()`
- **FR5 Precedence:** `test_a_duplicate_wins_over_the_deadline()`
- **Full suite:** `uv run pytest tests/test_module4.py` must pass all tests
- **Integration:** `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` returns "Approved automatically (AUTO-001)"
- **Earlier modules:** `uv run pytest` passes all tests from modules 1-3
- **Code quality:** `uv run check.py` passes every line
