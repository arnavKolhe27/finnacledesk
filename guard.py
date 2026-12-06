"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Pattern matches E### (case-insensitive) with word boundaries
    pattern = r'\b[Ee]\d{3}\b'
    found_ids = re.findall(pattern, text)
    
    # Normalize for comparison
    asker_id_upper = asker_id.upper()
    
    # Check if any found ID is not the asker's
    for found_id in found_ids:
        if found_id.upper() != asker_id_upper:
            return {
                "title": "Access Restricted",
                "reason": "I can only answer questions about your own expense claims, not other employees'."
            }
    
    # No other employee IDs found
    return None
