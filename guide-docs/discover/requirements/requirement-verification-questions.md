# Requirements Verification Questions - Module 3a

Please answer each question by filling in `[Answer]:` with your choice (A, B, C, D, or Other with description).

---

## Q1: Error handling for missing asker_id

When the tool is called without an `asker_id` in the request metadata, what should happen?

**Options:**
- A) Raise a RuntimeError with message "No asker_id in request metadata"
- B) Raise a ValueError with message "Missing asker: tool requires asker_id in metadata"
- C) Return an empty list (no claims)
- D) Log a warning and return all claims

**Recommended:** A - Clear error that stops execution and explains what's missing

**Why:** Security first. If we can't identify who is asking, we must refuse the request entirely. An error makes this explicit in logs and tests.

[Answer]:A

---

## Q2: Unknown employee behavior

When an employee_id exists in the metadata but has no claims in expense_claims.csv (like E999 in the test), should the tool:

**Options:**
- A) Return an empty list `[]`
- B) Raise an error "Employee not found"
- C) Return `{"claims": [], "message": "No claims found"}`
- D) Check if the employee exists in employees.csv first, then error if not found

**Recommended:** A - Return empty list

**Why:** An employee with no claims yet is valid. The test expects `[]`. Checking employees.csv adds complexity and a second file dependency.

[Answer]:A

---

## Q3: Date sorting

The requirement says "newest first". The CSV has `submitted_on` and `expense_date`. Which date should control the sort order?

**Options:**
- A) `submitted_on` - when the claim was submitted to the system
- B) `expense_date` - when the expense actually occurred
- C) `claim_id` - assuming higher IDs are newer
- D) Return unsorted; let the AI model sort if needed

**Recommended:** A - Sort by `submitted_on` descending

**Why:** "Newest" for a claim means when it entered the system. The test expects EXP-0031 before EXP-0027 for E012, and their submitted_on dates are 2026-12-02 and 2026-11-21, confirming this interpretation.

[Answer]:A

---

## Q4: Field names in JSON output

Should the JSON field names match the CSV column names exactly, or use different naming?

**Options:**
- A) Match CSV exactly: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`
- B) Use camelCase: `claimId`, `employeeId`, etc.
- C) Omit internal fields like `decided_by`
- D) Rename for clarity: `id` instead of `claim_id`, etc.

**Recommended:** A - Match CSV column names exactly

**Why:** The test checks for these exact field names. Consistency with the data source makes debugging easier.

[Answer]:A

---

## Q5: Amount field format

The CSV stores amounts as numbers (e.g., 4200). Should the JSON return them as:

**Options:**
- A) Numbers (integers or floats): `4200`
- B) Strings with currency: `"₹4200"`
- C) Strings with two decimals: `"4200.00"`
- D) Numbers, and state "in rupees" only in the tool description

**Recommended:** D - Return as numbers, document in description

**Why:** JSON numbers are easier for the AI model to compare and calculate with. The description will say "amount in rupees" so the model knows the currency.

[Answer]:D

---

## Q6: CSV file error handling

If `data/expense_claims.csv` is missing or unreadable, should the tool:

**Options:**
- A) Raise a clear error immediately when called
- B) Return an empty list
- C) Read the file once at server startup and cache it in memory
- D) Log the error and continue with empty data

**Recommended:** A - Raise an error when called

**Why:** A missing data file is a system problem, not a "no results" case. The error should surface immediately so it can be fixed. We won't cache (option C) because that's premature optimization for a learning module.

[Answer]:A

---

## Assumptions

I'm making these assumptions unless you tell me otherwise:

1. **CSV structure is stable:** The CSV has the exact columns shown in the sample, with headers in the first row.

2. **Employee IDs are case-sensitive:** "E017" and "e017" are different. The data uses uppercase.

3. **No pagination needed:** The tool returns all claims for one employee. Since this is personal expense data, one employee won't have thousands of claims.

4. **No date range filtering:** The tool returns all historical claims, not just recent ones. If the AI model needs a date range, it can filter the JSON result.

5. **Status field included:** Even pending claims are returned. The model can filter by status if the user asks "show approved claims."

6. **UTF-8 encoding:** The CSV is UTF-8, matching the handbook search pattern that uses `ensure_ascii=False`.

If any assumption is wrong, please correct me before I write the requirements.

