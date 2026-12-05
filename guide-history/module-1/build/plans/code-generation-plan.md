# Code Generation Plan - Module 1: Gemini API Client

## Steps to Implement `call_gemini()`

### Step 1: Set up timing and client
- [x] Record start time using `time.time()` to measure total duration
- [x] Create Gemini client with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Store client in a variable for reuse across retry attempts

**Why:** The client creation happens once (per student's answer to Q6). Starting the timer at the top ensures we measure the total time including all retries.

### Step 2: Define the retry wrapper
- [x] Use tenacity's `Retrying` context manager with:
  - `stop=stop_after_attempt(3)` - maximum 3 attempts total
  - `wait=wait_exponential(multiplier=1, min=1, max=4)` - wait 1s, 2s, 4s between attempts
  - `reraise=True` - let the last exception bubble up if all attempts fail

**Why:** The manual retry approach gives clear control over the loop and makes it easy to wrap in try/except for the final error handling.

### Step 3: Make the API call inside the retry loop
- [x] Call `client.models.generate_content()` with:
  - `model=MODEL_NAME`
  - `contents=message_text`
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Store the response in a variable

**Why:** This follows the exact API signature specified in the task rules and docstring.

### Step 4: Extract and validate the response text
- [x] Get response text using `response.text`
- [x] If text is missing or empty, use empty string `""`
- [x] Store in `reply` variable

**Why:** Per student's answer to Q2, we return empty string when there's no text, matching the docstring.

### Step 5: Extract and validate token counts
- [x] Access `response.usage_metadata`
- [x] Read `prompt_token_count`, `candidates_token_count`, `total_token_count`
- [x] Validate all three exist and are >= 0 (raise error if not)
- [x] Map to dict with keys `input_tokens`, `output_tokens`, `total_tokens`

**Why:** Per student's answer to Q5 (option A), we validate token counts. This ensures LangSmith gets accurate data for cost calculation.

### Step 6: Calculate duration and return result
- [x] Calculate `duration = time.time() - start_time`
- [x] Return dict with `reply`, `usage_metadata`, and `duration`

**Why:** Per student's answer to Q3, duration includes all retry time, giving a true picture of how long the user waited.

### Step 7: Handle final failure after all retries
- [x] Wrap the retry loop in try/except
- [x] Catch any exception that escapes after 3 attempts
- [x] Raise `GeminiAPIError` with a brief message (e.g., "Failed after 3 attempts")

**Why:** After 3 failed attempts, we must raise `GeminiAPIError` per the requirements. The handler will convert this to a friendly user message.

## Code Structure

```python
def call_gemini(message_text: str, system_instruction: str) -> dict:
    # Step 1: Start timer and create client
    start_time = time.time()
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    
    try:
        # Step 2 & 3: Retry loop with API call
        for attempt in Retrying(stop=stop_after_attempt(3), 
                               wait=wait_exponential(multiplier=1, min=1, max=4),
                               reraise=True):
            with attempt:
                response = client.models.generate_content(
                    model=MODEL_NAME,
                    contents=message_text,
                    config=types.GenerateContentConfig(system_instruction=system_instruction)
                )
        
        # Step 4: Extract reply text
        reply = getattr(response, "text", "") or ""
        
        # Step 5: Extract and validate token counts
        usage = response.usage_metadata
        if not hasattr(usage, "prompt_token_count") or \
           not hasattr(usage, "candidates_token_count") or \
           not hasattr(usage, "total_token_count"):
            raise ValueError("Missing token counts in response")
        
        if usage.prompt_token_count < 0 or \
           usage.candidates_token_count < 0 or \
           usage.total_token_count < 0:
            raise ValueError("Invalid negative token counts")
        
        usage_metadata = {
            "input_tokens": usage.prompt_token_count,
            "output_tokens": usage.candidates_token_count,
            "total_tokens": usage.total_token_count
        }
        
        # Step 6: Calculate duration and return
        duration = time.time() - start_time
        return {
            "reply": reply,
            "usage_metadata": usage_metadata,
            "duration": duration
        }
        
    except Exception as e:
        # Step 7: Final failure handling
        raise GeminiAPIError(f"Failed after 3 attempts: {str(e)}")
```

## Verification After Implementation

- Run `uv run pytest tests/test_module1.py` - expect all tests pass (live test skipped)
- Run `uv run ask.py "What is FinnacleDesk?" --as E012` - expect reply with tokens
- Run `uv run check.py` - expect all 7 checks pass
