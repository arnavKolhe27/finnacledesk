# Module 5 Code Generation Plan

## Preparation
- [x] Read the current `links.py` to verify the function signatures and docstrings
- [x] Import required modules at the top: `import hmac`, `import hashlib`, `import re`, `import sqlite3`

## Step 1: Implement `sign()` function
- [x] Remove the `raise NotImplementedError` line
- [x] Encode the payload string as UTF-8 bytes: `payload_bytes = payload.encode('utf-8')`
- [x] Create HMAC object: `h = hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return hexadecimal digest: `return h.hexdigest()`
- [x] Verify the function signature matches the test expectation (64 lowercase hex characters)

## Step 2: Implement `make_token()` function
- [x] Remove the `raise NotImplementedError` line
- [x] Construct the payload by joining the first three parts: `payload = f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign()` to generate the signature: `signature = sign(payload, key)`
- [x] Return the complete token: `return f"{payload}.{signature}"`

## Step 3: Implement `check_token()` function - Part A (Format Validation)
- [x] Remove the `raise NotImplementedError` line
- [x] Split the token by dots: `parts = token.split('.')`
- [x] Check if there are exactly 4 parts: `if len(parts) != 4: return ("invalid", "", "")`
- [x] Extract the parts: `claim_id, decision, expires_str, provided_signature = parts`
- [x] Validate claim_id matches pattern EXP-\d+ using regex: `if not re.match(r'^EXP-\d+$', claim_id): return ("invalid", "", "")`
- [x] Validate decision is "approve" or "reject": `if decision not in ("approve", "reject"): return ("invalid", "", "")`
- [x] Validate expires_str is 1-12 digits: `if not re.match(r'^\d{1,12}$', expires_str): return ("invalid", "", "")`
- [x] Validate signature is exactly 64 hex characters: `if not re.match(r'^[0-9a-f]{64}$', provided_signature): return ("invalid", "", "")`

## Step 4: Implement `check_token()` function - Part B (Signature Verification)
- [x] Reconstruct the payload: `payload = f"{claim_id}.{decision}.{expires_str}"`
- [x] Compute the expected signature: `expected_signature = sign(payload, key)`
- [x] Compare signatures using constant-time comparison: `if not hmac.compare_digest(provided_signature, expected_signature): return ("invalid", "", "")`
- [x] Convert expires_str to integer: `expires_at = int(expires_str)`

## Step 5: Implement `check_token()` function - Part C (Expiry Check)
- [x] Check if the token has expired (now >= expires_at): `if now >= expires_at: return ("expired", claim_id, decision)`
- [x] If all checks pass, return success: `return ("ok", claim_id, decision)`

## Step 6: Implement `record_decision()` function
- [x] Remove the `raise NotImplementedError` line
- [x] Execute the guarded UPDATE query: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?", (new_status, "manager", claim_id, "manager_review"))`
- [x] Get the number of rows changed: `row_count = cursor.rowcount`
- [x] Return True if one row was updated (first click), False otherwise: `return row_count == 1`
- [x] Verify that this function does NOT call `conn.commit()`

## Step 7: Run Module 5 Tests
- [x] Run `uv run pytest tests/test_module5.py -v` to test all module functions
- [x] Verify all 10 tests pass
- [x] Check the output for any warnings or errors

## Step 8: Run All Tests
- [x] Run `uv run pytest -v` to ensure earlier modules still pass
- [x] Verify no regressions were introduced

## Step 9: Test with Terminal Commands
- [x] Run `uv run approvals.py list` to show waiting claims with links
- [x] Copy one Approve link from the output
- [x] Run `uv run approvals.py decide "<approve-link>"` and verify it prints "Decision recorded: approved"
- [x] Run the same command again and verify it prints "Decision already recorded"

## Step 10: Run Project Checks
- [x] Run `uv run check.py` to verify all project-wide checks pass
- [x] Review any failures and fix them

## Step 11: Write Test Report
- [x] Document the test results with real quoted output from each command
- [x] Include the pytest summary line showing all tests passed
- [x] Include the terminal command outputs for the approval workflow
- [x] Include the check.py output showing all passes
