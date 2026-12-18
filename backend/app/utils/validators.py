import re

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_email(email: str) -> bool:
    return bool(email and isinstance(email, str) and EMAIL_REGEX.match(email.strip()))


def validate_int(value, min_val: int, max_val: int, field_name: str):
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        raise ValueError(f"{field_name} must be a valid integer")
    if parsed < min_val or parsed > max_val:
        raise ValueError(f"{field_name} must be between {min_val} and {max_val}")
    return parsed


def validate_float(value, min_val: float, max_val: float, field_name: str):
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{field_name} must be a valid number")
    if parsed < min_val or parsed > max_val:
        raise ValueError(f"{field_name} must be between {min_val} and {max_val}")
    return parsed


def sanitize_str(value, max_len: int = 255, default: str = "") -> str:
    if value is None:
        return default
    return str(value).strip()[:max_len]


def normalize_cgpa_to_10(cgpa: float) -> float:
    """Supports either 4.0-scale or 10.0-scale CGPA smoothly."""
    if cgpa <= 4.0:
        return min(10.0, cgpa * 2.5)
    return min(10.0, cgpa)
