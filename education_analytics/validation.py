"""Input validation used by models, services, API, and CLI."""
from __future__ import annotations
import re
from .errors import ValidationError
from .utils import parse_date

EMAIL_RE=re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
ID_RE=re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*$")

def ensure_non_empty(value, field="value"):
    if value is None or str(value).strip()=="":
        raise ValidationError(f"{field} must not be empty")
    return str(value).strip()

def validate_id(value, field="id"):
    value=ensure_non_empty(value, field)
    if not ID_RE.match(value):
        raise ValidationError(f"{field} contains unsupported characters: {value!r}")
    return value

def validate_email(value):
    value=ensure_non_empty(value,"email").lower()
    if not EMAIL_RE.match(value):
        raise ValidationError(f"invalid email address: {value!r}")
    return value

def validate_score(score, max_score=100.0):
    try: score=float(score); max_score=float(max_score)
    except (TypeError,ValueError) as exc: raise ValidationError("score must be numeric") from exc
    if max_score<=0: raise ValidationError("max_score must be positive")
    if not 0 <= score <= max_score:
        raise ValidationError(f"score {score} outside 0..{max_score}")
    return score

def validate_percentage(value, field="percentage"):
    try: value=float(value)
    except (TypeError,ValueError) as exc: raise ValidationError(f"{field} must be numeric") from exc
    if not 0 <= value <= 100: raise ValidationError(f"{field} must be between 0 and 100")
    return value

def validate_positive(value, field="value", allow_zero=False):
    try: value=float(value)
    except (TypeError,ValueError) as exc: raise ValidationError(f"{field} must be numeric") from exc
    if value<0 or (value==0 and not allow_zero):
        raise ValidationError(f"{field} must be positive")
    return value

def validate_date_string(value, field="date"):
    try: return parse_date(value).isoformat()
    except ValidationError as exc: raise ValidationError(f"{field}: {exc}") from exc

def validate_choice(value, choices, field="value"):
    if value not in choices:
        raise ValidationError(f"{field} must be one of {sorted(choices)}")
    return value
