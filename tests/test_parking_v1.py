import pytest

import parking


@pytest.fixture(autouse=True)
def clean_state(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    parking.TOTAL_REVENUE = 0
    parking.LOG.clear()
    parking.VISITS.clear()


def checkout(vehicle="car", ticket="normal", entry="2026-12-11 09:00",
             exit_="2026-12-11 10:00", discount="none", plate="01ABC123"):
    return parking.calc_and_print(plate, vehicle, ticket, entry, exit_, discount)


def test_first_15_minutes_are_free():
    assert checkout(entry="2026-12-11 09:00", exit_="2026-12-11 09:15") == 0


def test_16_minutes_are_charged():
    assert checkout(entry="2026-12-11 09:00", exit_="2026-12-11 09:16") > 0


def test_car_two_hours_weekday_with_tax():
    assert checkout(exit_="2026-12-11 11:00") == pytest.approx(672.0)


@pytest.mark.parametrize(
    ("vehicle", "expected"),
    [("car", 336.0), ("moto", 168.0), ("truck", 672.0), ("ev", 268.8), ("bus", 1008.0)],
)
def test_one_hour_rate_per_vehicle(vehicle, expected):
    assert checkout(vehicle=vehicle) == pytest.approx(expected)


def test_night_hour_is_half_price():
    result = checkout(entry="2026-12-11 23:00", exit_="2026-12-12 00:00")
    assert result == pytest.approx(168.0)


def test_weekend_hour_has_surcharge():
    result = checkout(entry="2026-12-12 10:00", exit_="2026-12-12 11:00")
    assert result == pytest.approx(403.2)


def test_daily_cap_limits_car_price():
    result = checkout(entry="2026-12-11 08:00", exit_="2026-12-11 18:00")
    assert result == pytest.approx(2800.0)


def test_lost_ticket_adds_fine():
    assert checkout(ticket="lost") == pytest.approx(5936.0)


def test_subscription_up_to_8_hours_is_free():
    result = checkout(ticket="subscription", entry="2026-12-11 09:00", exit_="2026-12-11 17:00")
    assert result == 0


def test_subscription_pays_only_hours_over_8():
    result = checkout(ticket="subscription", entry="2026-12-11 08:00", exit_="2026-12-11 18:00")
    assert result == pytest.approx(672.0)


def test_valet_truck_has_extra_fees():
    assert checkout(vehicle="truck", ticket="valet") == pytest.approx(3472.0)


@pytest.mark.parametrize(
    ("discount", "expected"),
    [("none", 336.0), ("student", 302.4), ("senior", 268.8), ("disabled", 0)],
)
def test_discount_types(discount, expected):
    assert checkout(discount=discount) == pytest.approx(expected)


def test_loyalty_discount_after_ten_visits():
    results = [checkout() for _ in range(11)]
    assert results[9] == pytest.approx(336.0)
    assert results[10] == pytest.approx(285.6)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"entry": "not a date"},
        {"entry": "2026-12-11 10:00", "exit_": "2026-12-11 09:00"},
        {"vehicle": "spaceship"},
        {"ticket": "free-pass"},
        {"discount": "vip"},
    ],
)
def test_invalid_input_returns_none(kwargs):
    assert checkout(**kwargs) is None


def test_checkout_writes_log_file(tmp_path):
    checkout()
    content = (tmp_path / "parking_log.txt").read_text()
    assert "01ABC123" in content


def test_quick_estimate_matches_checkout_for_simple_case():
    assert parking.quick_estimate("car", 2, "normal", "none") == pytest.approx(672.0)


def test_quick_estimate_unknown_vehicle_returns_none():
    assert parking.quick_estimate("spaceship", 2, "normal", "none") is None
