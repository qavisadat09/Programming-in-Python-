"""Input validation functions.

Each function takes raw input (usually text typed by the user), checks it,
and either returns a clean value or raises ValidationError with a message
that can be shown to the user directly.
"""

import math
import re
from datetime import date, datetime

from config import AGE_RANGE, DATE_FORMAT, HEMOGLOBIN_RANGE, WEIGHT_RANGE
from exceptions import ValidationError

NAME_PATTERN = re.compile(r"^[A-Za-z][A-Za-z .'-]*$")


def validate_name(text):
    name = " ".join(str(text).split())  # trim and collapse repeated spaces
    if not name:
        raise ValidationError("Name cannot be empty.")
    if not 2 <= len(name) <= 50:
        raise ValidationError("Name must be between 2 and 50 characters.")
    if not NAME_PATTERN.match(name):
        raise ValidationError("Name may only contain letters, spaces, dots, hyphens and apostrophes.")
    return name


def validate_age(text):
    try:
        age = int(str(text).strip())
    except ValueError:
        raise ValidationError("Age must be a whole number, e.g. 22.") from None
    low, high = AGE_RANGE
    if not low <= age <= high:
        raise ValidationError(f"Donor age must be between {low} and {high} years.")
    return age


def _validate_number(text, value_range, label, example):
    """Shared check for decimal values such as weight and hemoglobin."""
    try:
        value = float(str(text).strip())
    except ValueError:
        raise ValidationError(f"{label} must be a number, e.g. {example}.") from None
    if not math.isfinite(value):
        raise ValidationError(f"{label} must be a real number.")
    low, high = value_range
    if not low <= value <= high:
        raise ValidationError(f"{label} must be between {low:g} and {high:g}.")
    return round(value, 1)


def validate_weight(text):
    return _validate_number(text, WEIGHT_RANGE, "Weight (kg)", "58.5")


def validate_hemoglobin(text):
    return _validate_number(text, HEMOGLOBIN_RANGE, "Hemoglobin (g/dL)", "13.5")


def validate_choice(value, options, field_name):
    if value not in options:
        raise ValidationError(f"Please choose a valid {field_name}.")
    return value


def parse_date(text, allow_future=False):
    try:
        parsed = datetime.strptime(str(text).strip(), DATE_FORMAT).date()
    except ValueError:
        raise ValidationError("Date must be in YYYY-MM-DD format, e.g. 2026-05-14.") from None
    if not allow_future and parsed > date.today():
        raise ValidationError("Donation date cannot be in the future.")
    return parsed
