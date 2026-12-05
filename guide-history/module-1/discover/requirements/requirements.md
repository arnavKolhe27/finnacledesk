# Requirements - Module 1: Gemini API Client

## Goal
Implement `call_gemini(message_text, system_instruction)` to send a user's question to Google's Gemini API and return the answer with accurate token counts. The function must be reliable (retry on failures) and transparent (report real costs through token counts and timing).

## Functional Requirements

### FR1: Send message to Gemini with system instruction
The function creates a Gemini client using the API key from the environment variable `GEMINI_API_KEY`, then calls `generate_content()` with the specified model, the user's message text, and a system instruction that shapes how Gemini answers.

**How it's tested:** Test "it_sends_the_question_and_the_instruction" verifies the correct model, message content, and system instruction are passed.

### FR2: Return Gemini's answer text
Extract the response text from Gemini's reply and return it in the `reply` field. If Gemini returns no text (empty or missing), return an empty string.

**How it's tested:** Test "it_returns_the_answer" checks that the reply field contains Gemini's response text.

### FR3: Return real token counts from Gemini
Read `prompt_token_count`, `candidates_token_count`, and `total_token_count` from the response's `usage_metadata`. Map them to `input_tokens`, `output_tokens`, and `total_tokens` in the returned dict. Validate that these counts exist and are non-negative. Never estimate or calculate token counts.

**How it's tested:** Test "it_returns_the_real_token_counts" verifies the exact values from usage_metadata are returned.

### FR4: Retry failed calls up to 3 attempts
If `generate_content()` raises any exception, retry the call. Allow up to 3 attempts total, with exponential backoff between retries (wait 1, 2, then 4 seconds). After 3 failures, raise `GeminiAPIError` with a brief error message.

**How it's tested:** 
- Test "a_failure_is_retried" shows one failure followed by success results in 2 calls total.
- Test "it_gives_up_after_three_attempts" shows 3 failures raise `GeminiAPIError` and make exactly 3 calls.

### FR5: Measure and report total duration
Record the time from when the function starts until it returns, including all retry attempts and waits. Return this as `duration` in seconds (float or int).

**How it's tested:** Test "it_reports_how_long_the_call_took" checks that duration is a number >= 0.

### FR6: Integrate with LangSmith tracing
Keep the `@traceable` decorator unchanged. The function must return the token counts in `usage_metadata` so LangSmith can calculate and display the cost of each call.

**How it's tested:** The decorator remains in place; LangSmith will read usage_metadata from the returned dict.

## Guardrails

### G1: API key security
The API key is read only from the environment variable `GEMINI_API_KEY` (loaded from `.env` at module import). The key must never appear in logs, error messages, or any file.

**Enforcement:** 
- Use `os.getenv("GEMINI_API_KEY")` to read the key
- No logging or printing of the key value
- Verification: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` finds nothing in staged files

### G2: Accurate token reporting
Token counts come directly from Gemini's `usage_metadata`. The function validates their presence and that they are non-negative. It never estimates, hardcodes, or calculates tokens, since billing and cost tracking depend on these numbers.

**Enforcement:**
- Read values from `response.usage_metadata` only
- Validate counts exist and are >= 0
- Raise an error if validation fails (which triggers retry, then `GeminiAPIError`)

### G3: Respect retry limits
The function tries at most 3 times total. After 3 failures, it must raise `GeminiAPIError` and not make further attempts, preventing infinite loops and excessive API usage.

**Enforcement:**
- Use tenacity's `stop_after_attempt(3)`
- Tests verify exactly 3 calls are made when all fail

## Return Value Structure
```python
{
    "reply": str,              # Gemini's answer text, or "" if none
    "usage_metadata": {
        "input_tokens": int,   # from prompt_token_count
        "output_tokens": int,  # from candidates_token_count
        "total_tokens": int    # from total_token_count
    },
    "duration": float          # seconds including retries
}
```

## Success Criteria
1. `uv run pytest tests/test_module1.py` - all tests pass
2. `uv run ask.py "What is FinnacleDesk?" --as E012` - returns a reply with token counts > 0
3. `uv run check.py` - all checks pass
