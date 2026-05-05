from typing import Optional

def validate_username(username: str) -> Optional[str]:
    """
    Validates username: required, min 3 chars.
    Returns None if valid, or an error message.
    """
    if not username or not username.strip():
        return "Username is required."
    if len(username.strip()) < 3:
        return "Username must be at least 3 characters long."
    return None

def validate_measured_size(size_str: str) -> Optional[str]:
    """
    Validates measured size: required, numeric, > 0.
    Returns None if valid, or an error message.
    """
    if not size_str:
        return "Measured size is required."
    try:
        size = float(size_str)
        if size <= 0:
            return "Measured size must be greater than zero."
    except ValueError:
        return "Measured size must be a numeric value."
    return None
