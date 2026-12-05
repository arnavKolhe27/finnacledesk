# Requirements Verification Questions - Module 1

## Question 1: Error handling scope
When a Gemini API call fails, which exceptions should trigger a retry?

**Options:**
- A. Only specific HTTP errors (503, 429)
- B. Any exception raised by `generate_content()`
- C. Only `RuntimeError` (as shown in tests)
- D. Other (please describe)

**Recommended:** B - Any exception raised by `generate_content()`

**Why:** The tests show a generic `RuntimeError` being retried. In practice, transient network issues, rate limits, and service overload can appear as different exception types. Retrying all exceptions is safer for reliability, and after 3 attempts we raise `GeminiAPIError` anyway.

[Answer]:B

---

## Question 2: Response text handling
If Gemini's response has no text (empty or missing), what should we return in the `reply` field?

**Options:**
- A. Empty string "" (as the docstring states)
- B. A fallback message like "No response"
- C. Raise an error
- D. Other (please describe)

**Recommended:** A - Empty string ""

**Why:** The docstring explicitly says `"" if there is none`. The handler can decide how to present this to the user.

[Answer]:A

---

## Question 3: Duration measurement
Should the `duration` field include only the final successful call, or all attempts including retries?

**Options:**
- A. Only the final successful call
- B. All attempts including retries and waits
- C. Either is acceptable
- D. Other (please describe)

**Recommended:** B - All attempts including retries and waits

**Why:** The docstring says "the seconds the call took, including any retries." This gives a true picture of how long the user waited and helps identify performance issues.

[Answer]:B

---

## Question 4: Logging
Should `call_gemini()` log retry attempts and failures?

**Options:**
- A. Yes, log each retry attempt at INFO level
- B. Yes, log each retry at DEBUG or WARNING level
- C. No, let tenacity handle retry logging
- D. Other (please describe)

**Recommended:** C - No explicit logging in the function body

**Why:** The file already sets up logging, and tenacity has its own retry logging if configured. The tests don't check for logs. Keep the function simple; if needed, tenacity can be configured to log retries later.

[Answer]:C

---

## Question 5: Token count validation
Should we validate that token counts from Gemini are present and positive?

**Options:**
- A. Yes, raise an error if missing or zero
- B. No, trust Gemini's response
- C. Use zero if missing
- D. Other (please describe)

**Recommended:** B - Trust Gemini's response

**Why:** Gemini's API should always provide usage_metadata. If it's malformed, we'll get an `AttributeError` or `KeyError` which will trigger a retry, then ultimately a `GeminiAPIError`. Adding extra validation adds complexity without clear benefit for this module.

[Answer]:A

---

## Question 6: Client creation
Should we create the Gemini client once (outside the retry loop) or on each attempt?

**Options:**
- A. Once, before the retry loop
- B. Fresh client on each retry attempt
- C. Either is acceptable
- D. Other (please describe)

**Recommended:** A - Once, before the retry loop

**Why:** The API key doesn't change between retries. Creating the client once is more efficient. If there's a client initialization issue, we'll still get an error and retry if needed.

[Answer]:A

---

## Assumptions

1. **Environment**: The `GEMINI_API_KEY` is set in `.env` and loaded by `load_dotenv()` at module import time (already done in `gemini_client.py`).

2. **API stability**: The structure of Gemini's response (`response.text` and `response.usage_metadata` with `prompt_token_count`, `candidates_token_count`, `total_token_count`) matches what the tests expect.

3. **Tenacity configuration**: Using `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)` is acceptable, or we can use tenacity's `Retrying` context manager - both achieve the same result.

4. **Model availability**: The model name `gemini-3.5-flash-lite` is valid and available through the API (this will be verified in the live test).

5. **Timing precision**: Python's `time.time()` provides sufficient precision for duration measurement.

6. **Test isolation**: The tests will pass with the fake client, and the live test (when run) will work with the real Gemini API.
