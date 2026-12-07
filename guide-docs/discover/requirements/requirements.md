# Module 5 Requirements: Signed Links and "First Click Wins"

## Goal

Implement four security functions in `links.py` that enable manager approval of expense claims through signed, tamper-proof links with single-use enforcement.

## Functional Requirements

### FR1: HMAC-SHA256 Signature Creation
**Function:** `sign(payload: str, key: bytes) -> str`

Create an HMAC-SHA256 signature of a payload string using a secret key.

- Input: A payload string (e.g., "EXP-0035.approve.1795755245") and a 32-byte secret key
- Output: 64 lowercase hexadecimal characters representing the signature
- The payload is encoded as UTF-8 bytes before signing

**Test:** `test_the_signature_is_hmac_sha256_in_hex()` verifies the signature format and that different payloads or keys produce different signatures.

### FR2: Token Generation
**Function:** `make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`

Create a complete approval token with signature.

- Input: claim_id (e.g., "EXP-0035"), decision ("approve" or "reject"), expiry timestamp (seconds since epoch), and secret key
- Output: Token in the format `claim_id.decision.expires_at.signature`
- The signature covers the first three parts joined by dots

**Test:** `test_a_good_link_works()` verifies the token format has four dot-separated parts.

### FR3: Token Validation
**Function:** `check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`

Validate a token's format, signature, and expiry.

- Input: A token string, the secret key, and the current time (seconds since epoch)
- Output: A tuple `(outcome, claim_id, decision)` where outcome is:
  - `"invalid"` if the token format is wrong (not four parts, claim_id doesn't match pattern EXP-\d+, decision isn't "approve" or "reject", expiry isn't numeric, signature isn't 64 hex characters) or the signature doesn't match (return "", "" for claim_id and decision)
  - `"expired"` if the current time is at or after the expiry timestamp (return the claim_id and decision)
  - `"ok"` if all checks pass (return the claim_id and decision)
- Signatures are compared using `hmac.compare_digest()` for constant-time comparison to prevent timing attacks

**Test:** `test_a_changed_letter_is_refused()`, `test_a_link_signed_with_another_key_is_refused()`, `test_a_badly_formed_token_is_refused()`, and `test_an_expired_link_is_refused()` verify rejection of tampered, malformed, or expired tokens.

### FR4: First-Click-Wins Decision Recording
**Function:** `record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`

Record a manager's decision only if the claim is still waiting for review.

- Input: A database connection, claim_id, and new_status ("approved" or "rejected")
- Output: `True` if this was the first click (decision recorded), `False` if someone already decided
- Uses one UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- The row count (1 or 0) indicates whether the update succeeded
- Does not commit; the caller manages the transaction

**Test:** `test_the_first_click_records_the_decision()`, `test_a_second_click_changes_nothing()`, and `test_a_claim_that_is_not_waiting_is_never_changed()` verify single-use enforcement and no changes to already-decided claims.

## Guardrails

### G1: Tamper Detection
**What must never happen:** An altered or forged link must never be accepted.

**How code enforces it:**
- `sign()` creates HMAC-SHA256 signatures using a secret key that only the server holds
- `check_token()` validates that the signature matches by recomputing it and comparing with `hmac.compare_digest()`
- Any change to claim_id, decision, or expiry breaks the signature
- Constant-time comparison prevents timing attacks that could reveal partial matches

**Test:** `test_a_changed_letter_is_refused()` changes one character in various parts of the token and verifies it's rejected.

### G2: Race Condition Safety
**What must never happen:** Two simultaneous clicks on Approve and Reject (or Approve twice) must not both record decisions.

**How code enforces it:**
- `record_decision()` uses a single UPDATE with a WHERE clause checking `status = 'manager_review'`
- Only one of two simultaneous UPDATEs can find a row with that status
- The row count immediately tells us if we were first
- No separate read-then-write that could race

**Test:** `test_a_second_click_changes_nothing()` calls `record_decision()` twice and verifies only the first changes the status.

### G3: Key Confidentiality
**What must never happen:** The secret key must never appear in logs, output, or version control.

**How code enforces it:**
- `links.py` receives the key as a parameter but never prints or logs it
- `approvals.py` keeps the key in `data/approval.key`, which is in `.gitignore`
- No debug prints or error messages expose the key

**Test:** Manual check at Finish stage verifies no keys are staged for commit.

## Changes Made

**Files modified:** `links.py` only (the four functions)

**Files unchanged:** `approvals.py`, `approval_pages.py`, `tests/test_module5.py` (all given and working)
