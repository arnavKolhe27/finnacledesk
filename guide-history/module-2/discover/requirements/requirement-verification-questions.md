# Module 2: Requirement Verification Questions

## Questions for the student

### 1. Rule text boundaries
When splitting the handbook, a rule's text runs from the end of its heading to the start of the next heading. The handbook has headings at different levels (## and ###). Should we:

**A.** Stop at the next ### heading only (rule-level headings)  
**B.** Stop at any heading (## or ###), so section breaks end rules too  
**C.** Stop at the next line matching RULE_ID_PATTERN specifically  
**D.** Other (please describe)

**Recommended:** A — The pattern matches ### headings with rule IDs, and the tests show rules don't swallow each other.

**Reasoning:** The handbook has section headings (##) like "Expense rules" and rule headings (###) like "FIN-001 Meals". A rule's content should run until the next rule heading, not until a section heading.

[Answer]:A

---

### 2. Whitespace handling in rule text
When extracting a rule's text, should we:

**A.** Strip leading/trailing whitespace only  
**B.** Strip whitespace and also normalize internal whitespace (multiple spaces → one space)  
**C.** Keep all whitespace exactly as it appears  
**D.** Other (please describe)

**Recommended:** A — The docstring says "with spaces trimmed", meaning leading and trailing.

**Reasoning:** Trimming edges keeps passages clean, but preserving internal formatting (like bullet lists) maintains readability.

[Answer]:A

---

### 3. Score clamping
The score is "1 minus the cosine distance that Chroma returns, kept between 0 and 1." If Chroma returns a distance outside [0, 1] (theoretically possible due to floating-point rounding), should we:

**A.** Clamp the final score to [0, 1] using max(0, min(1, score))  
**B.** Trust that Chroma never returns invalid distances  
**C.** Raise an error if the distance is out of range  
**D.** Other (please describe)

**Recommended:** A — The requirement explicitly says "kept between 0 and 1", which implies clamping.

**Reasoning:** Defensive programming. Cosine distance should be [0, 2], but floating-point math can produce edge cases.

[Answer]:A

---

### 4. Rule ID extraction order
When extracting rule IDs from the reply, "in the order the reply first names them" means:

**A.** The order of first appearance in the reply text (left to right)  
**B.** The order the passages appear in the search results  
**C.** Alphabetical order of the IDs  
**D.** Other (please describe)

**Recommended:** A — "the order the reply first names them" is the natural reading order of the reply text.

**Reasoning:** This matches how citations work: the first rule mentioned in the answer should be the first citation shown.

[Answer]:A

---

### 5. Duplicate rule IDs in reply
If the reply mentions the same rule ID multiple times (e.g., "FIN-001... and FIN-003... and FIN-001 again"), should found_rule_ids() return:

**A.** Each ID once only, in order of first mention  
**B.** The ID every time it appears (duplicates included)  
**C.** Other (please describe)

**Recommended:** A — Citations are typically deduplicated, and "first names them" suggests first occurrence.

**Reasoning:** The handler builds a list of citation objects, one per rule. Duplicates would be redundant.

[Answer]:A

---

### 6. Empty or missing fields
If a rule heading matches RULE_ID_PATTERN but has no text content (empty paragraph between it and the next heading), should we:

**A.** Include it with an empty text field  
**B.** Skip it entirely  
**C.** Raise an error  
**D.** Other (please describe)

**Recommended:** A — The handbook shouldn't have empty rules, but if it does, include them with empty text.

**Reasoning:** The index builder shouldn't silently drop rules. The 12-rule count test would catch it anyway.

[Answer]:B

---

## Assumptions

Based on the existing code and tests, I'm assuming:

1. **The saved handbook has exactly 12 rules** matching RULE_ID_PATTERN (the test checks this explicitly).

2. **Chroma's query() method returns distances** in its result structure, which we convert to scores. The ChromaDB 1.5.9 API returns `{"distances": [[...]], "metadatas": [[...]], "documents": [[...]], "ids": [[...]]}` from query().

3. **The TOP_K constant (5) is a maximum**, not a minimum — if the collection has fewer rules, we return what we have.

4. **Rule IDs are case-sensitive** and must match exactly (FIN-001, not fin-001 or Fin-001).

5. **The RULE_ID regex in handbook_search.py** (`\b[A-Z]+-\d{3}\b`) is the same pattern for matching IDs in replies that we use in build_index.py for splitting.

6. **The search is synchronous** — no async/await needed.

If any of these assumptions are incorrect, please let me know.
