# Requirements Verification Questions — Module 4

## Question 1: Edge case for exact age
When a claim is exactly 30 days old (the expense date is 30 days before today), should it pass or fail the FIN-003 deadline check?

**Options:**
- A. Pass (30 days is within the limit) ✓ **Recommended** — The docstring says "at most max_age_days old passes (30 days passes, 31 fails)", and the test confirms this.
- B. Fail (30 days is too old)
- C. Send to manager review to decide
- D. Other (please describe)

**Reason:** The test `test_thirty_days_old_passes()` and the docstring make this clear, but I want to confirm you read them the same way.

[Answer]: A

---

## Question 2: Check order and early exit
If a claim fails multiple rules (for example it's both a duplicate and past the deadline), which rule should decide_by report?

**Options:**
- A. FIN-008 (duplicate) always wins if it fails ✓ **Recommended** — The test `test_a_duplicate_wins_over_the_deadline()` shows this, and checking in order (FIN-001, FIN-003, FIN-008) means FIN-008 is checked last and its refusal stands.
- B. FIN-003 (deadline) wins because it comes earlier in the rule numbering
- C. Report the first rule that fails
- D. Other (please describe)

**Reason:** This affects whether we check all rules every time or exit early. The test shows FIN-008 wins, so I'll check all three and let the last refusal stand.

[Answer]: A

---

## Question 3: Vendor normalization details
When comparing vendors for duplicates, should we:

**Options:**
- A. Remove all extra spaces and convert to uppercase, then compare ✓ **Recommended** — The test shows "Cafe  Aroma " (with extra spaces) matches "CAFE AROMA", which means we normalize both to "CAFEAROMA" or similar.
- B. Strip leading/trailing spaces only, then case-insensitive compare
- C. Use a fuzzy match algorithm
- D. Other (please describe)

**Reason:** The test `test_a_duplicate_is_refused_by_fin_008()` has "Cafe  Aroma " (two spaces, trailing space) matching "CAFE AROMA", so I'll collapse all whitespace and uppercase both sides.

[Answer]: A

---

## Question 4: Empty or missing grade
When an employee's grade is an empty string "", should the claim:

**Options:**
- A. Go to manager review ✓ **Recommended** — The test `test_no_known_limit_for_the_grade_goes_to_the_manager()` confirms this, and the rule is "anything not clearly fine goes to manager_review, never to approval".
- B. Be refused
- C. Assume a default grade (such as grade 1 with the lowest limit)
- D. Other (please describe)

**Reason:** We can't approve what we can't verify, so this goes to a person.

[Answer]: A

---

## Question 5: What the "checked" field should contain
Each check dict has a "checked" field that describes what was compared. Should this be:

**Options:**
- A. A human-readable sentence like "₹2,600 against the grade 3 limit of ₹2,500" ✓ **Recommended** — The test `test_each_check_says_what_was_compared()` requires that `check["checked"]` exists and is truthy, suggesting a readable description.
- B. A short code like "2600 > 2500"
- C. A dict with the actual values compared
- D. Other (please describe)

**Reason:** A readable sentence shows what the code actually looked at, which helps anyone auditing the decision later.

[Answer]: A

---

## Question 6: Date parsing from expense_date
The claim has expense_date as a string "YYYY-MM-DD". Should decide_claim():

**Options:**
- A. Parse it to a datetime.date, then compare ✓ **Recommended** — The rule says "compare dates as dates (datetime.date), never as text", and the test passes dates as strings in the claim dict.
- B. Assume it arrives already as a date object
- C. Compare as strings since YYYY-MM-DD sorts correctly
- D. Other (please describe)

**Reason:** The docstring says expense_date is "YYYY-MM-DD" (a string), and the rule requires date comparison, so I'll parse it.

[Answer]: A

---

## Assumptions

1. **Rules are checked in order FIN-001, FIN-003, FIN-008**, and the result of the last failing rule stands. If FIN-003 refuses and FIN-008 also refuses, we report FIN-008.

2. **The "checks" list always contains all three checks** with their pass/fail status, even if the claim is refused early. This lets the manager see what else was wrong.

3. **A claim at exactly the meal limit passes** (2500 against a 2500 limit is approved, 2501 is not).

4. **Vendor normalization** means removing all spaces and converting to uppercase for comparison, so "Cafe  Aroma " becomes "CAFEAROMA".

5. **Unknown grades** (empty string or a grade not in the meal_limit dict) go to manager review, with the FIN-001 check marked as failed.

6. **The age calculation** is `(today - expense_date).days`, and 30 passes, 31 fails.
