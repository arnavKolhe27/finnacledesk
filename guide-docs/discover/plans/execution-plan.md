# Module 5 Execution Plan

## Files to Modify

### 1. `links.py`
Implement the four empty functions with their security logic:

1. **`sign(payload, key)`** - Create HMAC-SHA256 signature
   - Import `hmac` and `hashlib` modules
   - Encode payload as UTF-8
   - Use `hmac.new(key, payload_bytes, hashlib.sha256)`
   - Return hexadecimal digest (64 lowercase chars)

2. **`make_token(claim_id, decision, expires_at, key)`** - Build complete token
   - Construct payload: `f"{claim_id}.{decision}.{expires_at}"`
   - Call `sign()` to get signature
   - Return `f"{payload}.{signature}"`

3. **`check_token(token, key, now)`** - Validate token format, signature, and expiry
   - Split token by dots; must have exactly 4 parts
   - Validate claim_id matches pattern `EXP-\d+` (using regex)
   - Validate decision is "approve" or "reject"
   - Validate expires_at is numeric digits (1-12 digits)
   - Validate signature is exactly 64 hex characters
   - If any validation fails, return `("invalid", "", "")`
   - Reconstruct payload and compute expected signature with `sign()`
   - Compare signatures using `hmac.compare_digest()` (constant-time comparison)
   - If signature doesn't match, return `("invalid", "", "")`
   - Check if `now >= int(expires_at)`: if so, return `("expired", claim_id, decision)`
   - Otherwise return `("ok", claim_id, decision)`

4. **`record_decision(conn, claim_id, new_status)`** - Atomically record first click
   - Execute UPDATE with WHERE clause: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
   - Get row count from cursor
   - Return `True` if row count is 1 (first click), `False` if 0 (already decided)
   - Do not commit

## Tests to Run

1. **`uv run pytest tests/test_module5.py`** - Module 5 specific tests (10 tests)
2. **`uv run pytest`** - All tests including earlier modules
3. **`uv run approvals.py list`** - Show waiting claim with links
4. **`uv run approvals.py decide "<link>"`** - Test decision recording
5. **`uv run check.py`** - Project-wide checks

## What We Will Not Do

- Not changing any given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- Not adding logging or error messages in `links.py` (calling code handles that)
- Not creating web endpoints (already exist in `approval_pages.py`)
- Not managing the secret key (already handled in `approvals.py`)
- Not adding extra validation beyond what the tests require
- Not creating a test database or test fixtures (tests use in-memory databases)

## Implementation Order

1. Implement `sign()` first (needed by other functions)
2. Implement `make_token()` (uses `sign()`)
3. Implement `check_token()` (uses `sign()` for verification)
4. Implement `record_decision()` (independent, database operation)
5. Run all tests and verify success criteria
