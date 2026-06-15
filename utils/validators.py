"""
utils/validators.py
Shared validation utilities used across the UI and core layers.
"""

import re
from typing import Optional, Tuple


def validate_email(email: str) -> Tuple[bool, Optional[str]]:
    """Return (is_valid, error_message)."""
    if not email:
        return True, None  # email is optional
    pattern = r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"
    if re.match(pattern, email):
        return True, None
    return False, f"'{email}' is not a valid email address."


def validate_phone(phone: str) -> Tuple[bool, Optional[str]]:
    """Allow digits, spaces, dashes, plus sign — at least 7 chars."""
    if not phone:
        return True, None
    cleaned = re.sub(r"[\s\-\(\)]", "", phone)
    if re.match(r"^\+?\d{7,15}$", cleaned):
        return True, None
    return False, "Phone number must contain 7–15 digits."


def validate_required(value: str, field_name: str) -> Tuple[bool, Optional[str]]:
    if not value or not value.strip():
        return False, f"'{field_name}' is required."
    return True, None


def validate_age(age_str: str) -> Tuple[bool, Optional[str]]:
    if not age_str:
        return True, None
    try:
        age = int(age_str)
        if 1 <= age <= 120:
            return True, None
        return False, "Age must be between 1 and 120."
    except ValueError:
        return False, "Age must be a number."
