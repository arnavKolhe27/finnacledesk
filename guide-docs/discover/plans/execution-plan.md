# Execution Plan - Module 1: Gemini API Client

## Files to Change

### 1. `gemini_client.py` (modify existing)
**Current state:** The file has all imports, `MODEL_NAME`, `GeminiAPIError` class, and the `@traceable` decorator above an empty `call_gemini()` function that raises `NotImplementedError`.

**Changes needed:**
- Replace the `raise NotImplementedError(...)` with the complete function body
- Create a Gemini client using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- Wrap the API call in a retry mechanism using tenacity's `@retry` decorator or manual retry logic
- Call `client.models.generate_content()` with model, contents, and config parameters
- Extract the response text and token counts from the response
- Validate that token counts exist and are non-negative
- Track total duration including retries
- Return a dict with `reply`, `usage_metadata`, and `duration`
- Raise `GeminiAPIError` after 3 failed attempts

**Lines affected:** Approximately lines 29-35 (inside the function body only)

## Tests to Write

No new test files are needed. The existing `tests/test_module1.py` is locked and contains all required tests:
- `test_it_returns_the_answer` - verifies reply text
- `test_it_returns_the_real_token_counts` - verifies token count mapping
- `test_it_sends_the_question_and_the_instruction` - verifies API call parameters
- `test_it_reports_how_long_the_call_took` - verifies duration reporting
- `test_a_failure_is_retried` - verifies retry on failure
- `test_it_gives_up_after_three_attempts` - verifies 3-attempt limit
- `test_live_gemini_answers` - verifies real API (skipped unless `RUN_LIVE=1`)

The implementation must pass all these tests.

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module1.py`
   - Expected: All tests pass except the live test (skipped)

2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012`
   - Expected: JSON response with a reply and token counts > 0

3. **Full system check:** `uv run check.py`
   - Expected: All 7 checks pass

4. **Chat page test (manual via TestClient):** POST to `/api/chat` with test message
   - This is covered by `check.py`'s `check_chat_endpoint()` function

## What Will NOT Be Done

1. **No changes to given files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/*`, and the locked test file `tests/test_module1.py` remain untouched.

2. **No logging configuration:** The file already has logging setup. We won't add explicit retry logging per the student's answer to Q4.

3. **No new features:** No conversation history handling (that's Module 3), no image support (mentioned in handler but not for this module), no additional error types beyond `GeminiAPIError`.

4. **No environment file changes:** `.env` already exists with the required keys; we just read from it.

5. **No dependency changes:** `pyproject.toml` already has all required packages (`google-genai`, `tenacity`, `langsmith`, etc.) with correct versions.

## Implementation Approach

The implementation will use tenacity's retry mechanism in one of two ways:

**Option A - Decorator approach:**
```python
@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
def _make_api_call(client, message_text, system_instruction):
    # API call logic here
```

**Option B - Manual approach with Retrying context:**
```python
from tenacity import Retrying
for attempt in Retrying(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4)):
    with attempt:
        # API call logic here
```

Either approach achieves the same goal: up to 3 attempts with exponential backoff (1s, 2s, 4s waits).

## Summary

This is a focused, single-function implementation. Only `gemini_client.py` changes, specifically the body of `call_gemini()`. The function integrates Gemini's API, handles retries for reliability, validates and reports accurate token counts for cost tracking, and measures total duration including retries. All requirements are verified by the existing locked tests.
