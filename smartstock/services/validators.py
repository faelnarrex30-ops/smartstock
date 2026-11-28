"""Small input checks shared by the services."""
from . import ValidationError


def clean_text(value, field, max_len=80):
    text = " ".join((value or "").split())  # trims and removes double spaces
    if not text:
        raise ValidationError(f"{field} is required.")
    if len(text) > max_len:
        raise ValidationError(f"{field} must be {max_len} characters or less.")
    return text


def whole_number(value, field, minimum=0):
    """Accept only whole numbers like 5 or 12. Rejects 2.5, -1, abc, blank."""
    text = str(value if value is not None else "").strip()
    if not text.isdigit():
        if minimum > 0:
            raise ValidationError(f"{field} must be a whole number greater than 0.")
        raise ValidationError(f"{field} must be a whole number (0 or more).")
    number = int(text)
    if number < minimum:
        raise ValidationError(f"{field} must be at least {minimum}.")
    if number > 1_000_000:
        raise ValidationError(f"{field} is too large. Please check the number.")
    return number
