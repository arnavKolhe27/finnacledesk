# Module 2: Execution Plan

## Scope

This module implements retrieval-augmented generation (RAG) for FinnacleDesk. I will fill three functions in two files, with no changes to the given infrastructure.

## Files to modify

### 1. `build_index.py` — `split_into_rules()`
**What changes:** Implement the function that parses cleaned handbook markdown into individual rule passages.

**How it works:** Use `RULE_ID_PATTERN.finditer()` to find all rule headings (### **FIN-001 Meals**, etc.). For each match, extract the rule_id (group 1) and title (group 2). The text runs from after the heading to the start of the next match (or end of file). Skip rules with no text content. Return a list of dicts with rule_id, title, text (stripped), and full_content.

**Why this approach:** Regular expressions efficiently find all headings in one pass. Using match positions lets us slice the text between consecutive headings without complex parsing.

### 2. `handbook_search.py` — `search()`
**What changes:** Implement semantic search over the indexed handbook.

**How it works:**
1. Call `embed_question(question)` to get the question's embedding vector
2. Call `open_collection()` to get the Chroma collection
3. Query the collection with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
4. Extract the results from Chroma's response structure (ids, metadatas, distances)
5. For each result, build a dict with rule_id, title, text, source from metadata, plus score = max(0, min(1, 1 - distance))
6. Return the list (already best-first from Chroma)

**Why this approach:** Chroma handles the vector similarity math. We just need to convert its response format into our passage dicts and transform distance into a 0-1 score.

### 3. `handbook_search.py` — `found_rule_ids()`
**What changes:** Filter the reply's mentioned rule IDs to only those the search found.

**How it works:**
1. Extract the set of rule IDs from passages: `found = {p["rule_id"] for p in passages}`
2. Find all rule ID mentions in the reply using `RULE_ID.findall(reply)`
3. Keep only IDs that are in `found`, preserving order and removing duplicates
4. Return the filtered list

**Why this approach:** A set lookup is fast and clear. Using findall() gives us the IDs in the order they appear in the reply text, which matches citation order.

## Tests to run

### During development
- `uv run pytest tests/test_module2.py -v` — Run after implementing each function to verify correctness

### Final verification
- `uv run pytest tests/test_module2.py` — All tests pass (live test skipped without RUN_LIVE=1)
- `uv run build_index.py` — Ends with "Rules indexed: 12"
- `uv run ask.py "What is my meal limit?" --as E012` — Cites FIN-001
- `uv run ask.py "What does rule FIN-099 say?" --as E012` — Shows no citation for FIN-099
- `uv run check.py` — All lines PASS

## What I will NOT do

- Change any given functions: `download_handbook()`, `embed_passages()`, `build_index()`, `open_collection()`, `embed_question()`, or the handler
- Modify the existing test file `tests/test_module2.py`
- Change the ChromaDB version (stays at 1.5.9)
- Touch `.env` or print API keys
- Add new dependencies beyond what's already in pyproject.toml
- Modify the UI, main.py, or any Module 1 code

## Work units

This is a single unit of work: implement three functions that work together to enable handbook search. The functions have dependencies (split_into_rules must work before the index can be built, search must work before found_rule_ids can be tested in context), but they're small enough to implement in one session.
