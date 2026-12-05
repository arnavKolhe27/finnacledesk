# Module 2: Requirements

## Goal

Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The desk must show sources so the finance team can verify every answer, and must never cite rule IDs that don't exist (like FIN-099).

## Functional Requirements

### FR1: Split handbook into searchable rules
The handbook must be split into individual rules, one passage per rule. Each rule has:
- **rule_id**: the identifier (e.g., FIN-001)
- **title**: the rule's title (e.g., Meals)
- **text**: the rule's content, from the end of its heading to the start of the next rule heading
- **full_content**: the text that gets embedded, formatted as `"{rule_id} {title}\n\n{text}"`

A rule's text stops at the next ### heading that matches the RULE_ID_PATTERN. Leading and trailing whitespace is trimmed. Rules with no text content are skipped.

**Test:** `test_the_handbook_splits_into_its_12_rules()` checks that the saved handbook yields exactly 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 has the correct structure and doesn't include FIN-003's content.

### FR2: Search by semantic similarity
Given a question, return the TOP_K (5) most relevant handbook passages, ranked best-first by semantic similarity. Each result includes:
- The rule's metadata: **rule_id**, **title**, **text**, **source**
- A **score** from 0 to 1, calculated as `max(0, min(1, 1 - cosine_distance))`

The search embeds the question using Gemini's embedding model (task type RETRIEVAL_QUERY), then queries the Chroma collection (which uses cosine distance).

**Test:** `test_the_closest_rule_comes_first()` verifies the most similar passage ranks first with a score near 1. `test_passages_are_best_first_with_all_their_fields()` checks descending order, score range, and all required fields.

### FR3: Filter citations to real rule IDs only
Extract the rule IDs mentioned in Gemini's reply, keeping only those that the search actually found. Return them in the order the reply first mentions them, deduplicated (each ID appears once).

This prevents hallucinated rule IDs (like FIN-099) from appearing as sources. The function uses plain Python pattern matching — no AI call.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` checks that FIN-099 is filtered out when it's not in the passages. `test_a_made_up_rule_is_never_shown_as_a_source()` verifies the full flow through handler.py, ensuring made-up IDs never reach the citations list.

## Guardrails

### G1: Never cite rules the search didn't find
**What must never happen:** A rule ID that Gemini invents (such as FIN-099) must never appear in the citations list shown to the user.

**How code enforces it:** `found_rule_ids()` filters the reply's mentioned IDs against the passages' rule_id fields. Only IDs present in the search results are returned. The handler uses this filtered list to build citations.

**Verification:** Test `test_a_made_up_rule_is_never_shown_as_a_source()` simulates a reply mentioning FIN-099, which is not in the passages. The test asserts FIN-099 is absent from the citations.

### G2: Rules must not swallow each other
**What must never happen:** One rule's text must not include another rule's content. For example, FIN-001's text must stop before FIN-003 begins.

**How code enforces it:** When splitting, each rule's text is extracted from its heading's end to the start of the next heading that matches RULE_ID_PATTERN. The pattern matches only ### headings with rule IDs.

**Verification:** Test `test_each_rule_has_its_id_title_and_text()` checks that FIN-001's text does not contain "FIN-003".

### G3: Score must stay in valid range
**What must never happen:** A similarity score outside [0, 1] would confuse the confidence calculation.

**How code enforces it:** After computing `1 - distance`, the score is clamped using `max(0, min(1, score))`. This handles any floating-point edge cases from Chroma.

**Verification:** Test `test_the_closest_rule_comes_first()` asserts the score is greater than 0.99. Test `test_passages_are_best_first_with_all_their_fields()` checks all scores satisfy `0.0 <= s <= 1.0`.

## How Requirements Are Tested

| Requirement | Test | Assertion |
|-------------|------|-----------|
| FR1: Split into 12 rules | `test_the_handbook_splits_into_its_12_rules()` | `len(rules) == 12` and all IDs match pattern |
| FR1: Each rule has correct fields | `test_each_rule_has_its_id_title_and_text()` | FIN-001 has title "Meals", text contains "2,500", no "FIN-003" |
| FR2: Closest passage ranks first | `test_the_closest_rule_comes_first()` | `passages[0]["rule_id"] == "FIN-003"` and `score > 0.99` |
| FR2: Best-first ordering | `test_passages_are_best_first_with_all_their_fields()` | Scores descending, all in [0, 1], all fields present |
| FR3: Filter to found IDs only | `test_only_rule_ids_the_search_found_are_kept()` | FIN-099 excluded, FIN-001 included |
| G1: No hallucinated citations | `test_a_made_up_rule_is_never_shown_as_a_source()` | FIN-099 not in `citations` |

Additional verification at module completion:
- `uv run build_index.py` ends with "Rules indexed: 12"
- `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001
- `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
- `uv run check.py` passes every line
