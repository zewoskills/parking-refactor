from datetime import datetime

import pytest

from parking_service.errors import InvalidInputError
from parking_service.models import DiscountType, TicketType, VehicleType
from parking_service.validation import (
    parse_datetime,
    parse_enum,
    parse_hours,
    parse_plate,
)


@pytest.mark.parametrize("plate", ["01ABC123", "123ABC45"])
def test_valid_plates_are_accepted(plate):
    assert parse_plate(plate) == plate


@pytest.mark.parametrize("plate", ["", "abc", "01abc123", "01ABC1234", "1ABC123"])
def test_bad_plates_are_rejected(plate):
    with pytest.raises(InvalidInputError):
        parse_plate(plate)


def test_datetime_is_parsed():
    assert parse_datetime("2026-12-11 09:30") == datetime(2026, 12, 11, 9, 30)


@pytest.mark.parametrize("text", ["not a date", "2026-12-11", "2026-13-01 10:00"])
def test_bad_datetime_is_rejected(text):
    with pytest.raises(InvalidInputError):
        parse_datetime(text)


@pytest.mark.parametrize(
    ("enum_class", "text", "expected"),
    [
        (VehicleType, "bus", VehicleType.BUS),
        (TicketType, "valet", TicketType.VALET),
        (DiscountType, "senior", DiscountType.SENIOR),
    ],
)
def test_enum_values_are_parsed(enum_class, text, expected):
    assert parse_enum(enum_class, text, "value") is expected


@pytest.mark.parametrize(
    ("enum_class", "text"),
    [(VehicleType, "spaceship"), (TicketType, "free-pass"), (DiscountType, "vip")],
)
def test_unknown_enum_values_are_rejected(enum_class, text):
    with pytest.raises(InvalidInputError):
        parse_enum(enum_class, text, "value")


def test_hours_are_parsed():
    assert parse_hours("2.5") == 2.5


@pytest.mark.parametrize("text", ["abc", "-1"])
def test_bad_hours_are_rejected(text):
    with pytest.raises(InvalidInputError):
        parse_hours(text)
