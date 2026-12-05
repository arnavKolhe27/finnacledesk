# Module 2: Code Generation Plan

## Implementation steps

### Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] Convert matches to a list to access them by index
- [x] Loop through matches, extracting rule_id (group 1) and title (group 2)
- [x] For each match, extract text from after the match to the start of the next match
- [x] Strip leading/trailing whitespace from each rule's text
- [x] Skip rules where text.strip() is empty
- [x] Build full_content as f"{rule_id} {title}\n\n{text}"
- [x] Return list of dicts with rule_id, title, text, full_content

**Why this order:** The pattern matching is the foundation. Once we have match positions, slicing text between them is straightforward.

### Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the embedding vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract ids[0], metadatas[0], distances[0] from the result (Chroma wraps in nested lists)
- [x] Zip these together and iterate to build passage dicts
- [x] For each passage: extract rule_id, title, text, source from metadata
- [x] Calculate score as max(0, min(1, 1 - distance))
- [x] Return the list of passage dicts

**Why this order:** Get the data first (embed and query), then transform Chroma's format into our passage structure.

### Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Build a set of rule IDs from passages: `found = {p["rule_id"] for p in passages}`
- [x] Use `RULE_ID.findall(reply)` to get all rule ID mentions in the reply
- [x] Iterate through the findall results, keeping only IDs in the `found` set
- [x] Use a seen set to track IDs already added (for deduplication)
- [x] Build the result list in order of first appearance
- [x] Return the filtered, deduplicated list

**Why this order:** Build the lookup set first, then filter and deduplicate the reply's mentions.

### Step 4: Run tests and verify
- [x] Run `uv run pytest tests/test_module2.py` and confirm all pass
- [x] Run `uv run build_index.py` and verify it ends with "Rules indexed: 12"
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and check FIN-001 is cited
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012` and verify no FIN-099 citation
- [x] Run `uv run check.py` and confirm all lines PASS

**Why this order:** Unit tests first (fastest feedback), then the full index build, then end-to-end CLI tests, then linting.

## Technical notes

**Chroma query response structure:** The query() method returns a dict with keys `ids`, `metadatas`, `documents`, and `distances`. Each is a list-of-lists: the outer list is per query (we send one query), the inner list is the results for that query. So we access `[0]` to unwrap the outer list.

**Cosine distance to similarity:** Chroma uses cosine distance, where 0 means identical and 2 means opposite. We convert to similarity (1 = identical, 0 = unrelated) with `1 - distance`. Clamping handles floating-point edge cases.

**Rule ID pattern:** The RULE_ID_PATTERN in build_index.py matches `### **FIN-001 Meals**` with groups (FIN-001, Meals). The RULE_ID pattern in handbook_search.py matches just the ID part (FIN-001) for extraction from text.

**Empty rule handling:** Per the student's answer to Q6, rules with no text content are skipped entirely, not included with empty text.
