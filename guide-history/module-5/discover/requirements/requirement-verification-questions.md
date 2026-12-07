# Requirement Verification Questions for Module 5

## Question 1: Signature encoding
When creating the HMAC-SHA256 signature in `sign()`, what format should the output be?

A. Raw bytes (32 bytes)
B. Base64 encoding
C. 64 lowercase hexadecimal characters
D. 64 uppercase hexadecimal characters

**Recommendation:** C (64 lowercase hexadecimal characters)
**Reason:** The docstring specifies "64 lower-case hexadecimal characters" and the test expects this format.

[Answer]: C

---

## Question 2: Token validation strictness
When `check_token()` encounters a malformed token (wrong number of parts, non-numeric expiry, wrong signature length), should it:

A. Return ("invalid", "", "") immediately without checking the signature
B. Try to extract whatever parts it can and check the signature anyway
C. Raise an exception
D. Return a different error code for each type of format problem

**Recommendation:** A (Return ("invalid", "", "") immediately)
**Reason:** The docstring says to check "wrong form" before checking the signature match. This is more efficient and clearer.

[Answer]: A

---

## Question 3: Expiry boundary condition
When the current time (`now`) exactly equals the expiry timestamp, should the token be:

A. Accepted as "ok"
B. Rejected as "expired"
C. Either is acceptable
D. Other (please describe)

**Recommendation:** B (Rejected as "expired")
**Reason:** The docstring says "now is at or after the expiry", and the test confirms this with `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`.

[Answer]: B

---

## Question 4: Claim ID pattern validation
Should `check_token()` validate that the claim_id matches the pattern "EXP-" followed by digits?

A. Yes, enforce the pattern strictly
B. No, any claim_id format is acceptable as long as other parts are valid
C. Validate only if it's easy to do
D. Other (please describe)

**Recommendation:** A (Yes, enforce the pattern strictly)
**Reason:** The docstring says "claim IDs look like EXP-0035" as part of checking "wrong form".

[Answer]: A

---

## Question 5: Database transaction behavior
In `record_decision()`, after executing the UPDATE statement, should we:

A. Check the row count, then let the caller commit or rollback
B. Commit immediately if the row count is 1
C. Always commit
D. Other (please describe)

**Recommendation:** A (Check the row count, then let the caller commit or rollback)
**Reason:** The rules state "`record_decision()` doesn't commit; `approvals.py` runs it inside its own transaction." We just return True/False based on the row count.

[Answer]: A

---

## Question 6: Whitespace handling in tokens
Should `check_token()` accept tokens with leading or trailing whitespace?

A. Yes, strip whitespace before validating
B. No, reject any token with whitespace
C. Only strip whitespace if it makes the token valid
D. Other (please describe)

**Recommendation:** B (No, reject any token with whitespace)
**Reason:** The token format is strict. However, `approvals.py` does call `.strip()` on the token before passing it to us, so this is already handled upstream.

[Answer]: B

---

## Assumptions

1. **HMAC payload encoding:** The payload string (e.g., "EXP-0035.approve.1795755245") will be encoded as UTF-8 bytes before creating the HMAC signature.

2. **Signature comparison timing:** We use `hmac.compare_digest()` for constant-time comparison to prevent timing attacks that could reveal partial signature matches.

3. **Database schema:** The `claims` table has columns `claim_id` (TEXT), `status` (TEXT), and `decided_by` (TEXT), and the UPDATE will set `status` to the new_status and `decided_by` to 'manager'.

4. **Token format validation order:** We validate the token format and structure first, then check the signature, then check expiry. This follows the principle of "fail fast" on obvious errors.

5. **No logging or error messages in links.py:** Since these are low-level functions called by `approvals.py`, we don't add logging here. The calling code handles that.

6. **Valid decision values:** The only valid decision values are "approve" and "reject" (lowercase).
