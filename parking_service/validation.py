import re
from datetime import datetime
from enum import Enum

from parking_service.errors import InvalidInputError

DATETIME_FORMAT = "%Y-%m-%d %H:%M"
PLATE_PATTERNS = (
    re.compile(r"[0-9]{2}[A-Z]{3}[0-9]{3}"),
    re.compile(r"[0-9]{3}[A-Z]{3}[0-9]{2}"),
)


def parse_plate(text: str) -> str:
    if not any(pattern.fullmatch(text) for pattern in PLATE_PATTERNS):
        raise InvalidInputError(f"bad plate: {text!r}")
    return text


def parse_datetime(text: str) -> datetime:
    try:
        return datetime.strptime(text, DATETIME_FORMAT)
    except ValueError as exc:
        raise InvalidInputError(f"bad date: {text!r}") from exc


def parse_hours(text: str) -> float:
    try:
        hours = float(text)
    except ValueError as exc:
        raise InvalidInputError(f"bad hours: {text!r}") from exc
    if hours < 0:
        raise InvalidInputError("hours must not be negative")
    return hours


def parse_enum[E: Enum](enum_class: type[E], text: str, label: str) -> E:
    try:
        return enum_class(text)
    except ValueError as exc:
        raise InvalidInputError(f"unknown {label}: {text!r}") from exc
