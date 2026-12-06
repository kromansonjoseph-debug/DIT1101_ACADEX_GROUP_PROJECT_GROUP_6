from __future__ import annotations

import re


def is_valid_account_email(email: str) -> tuple[bool, str]:
    clean = (email or "").strip().lower()
    if not clean or not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", clean):
        return False, "Enter a valid email address."
    return True, ""


def preview_email_status(email: str) -> tuple[str, str]:
    clean = (email or "").strip()
    if not clean:
        return "idle", "Enter any email and password to enter immediately."
    if "@" not in clean or "." not in clean.split("@")[-1]:
        return "warning", "Finish typing email address..."
    return "valid", "Ready — press Enter or click Continue."