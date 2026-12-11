from datetime import datetime

import pytest

from parking_service.errors import InvalidInputError
from parking_service.models import (
    DiscountType,
    ParkingSession,
    TicketType,
    VehicleType,
)
from parking_service.service import ParkingService
from parking_service.storage import FileReceiptStore, VisitRepository


def at(day: int, hour: int, minute: int = 0) -> datetime:
    return datetime(2026, 12, day, hour, minute)


def make_session(
    vehicle: VehicleType = VehicleType.CAR,
    ticket: TicketType = TicketType.NORMAL,
    entry_time: datetime | None = None,
    exit_time: datetime | None = None,
    discount: DiscountType = DiscountType.NONE,
    plate: str = "01ABC123",
) -> ParkingSession:
    return ParkingSession(
        plate=plate,
        vehicle=vehicle,
        ticket=ticket,
        entry_time=entry_time or at(11, 9),
        exit_time=exit_time or at(11, 10),
        discount=discount,
    )


@pytest.fixture
def log_path(tmp_path):
    return tmp_path / "parking_log.txt"


@pytest.fixture
def service(log_path) -> ParkingService:
    return ParkingService(VisitRepository(), FileReceiptStore(log_path))


def test_first_15_minutes_are_free(service):
    receipt = service.checkout(make_session(exit_time=at(11, 9, 15)))
    assert receipt.amount == 0


def test_16_minutes_are_charged(service):
    receipt = service.checkout(make_session(exit_time=at(11, 9, 16)))
    assert receipt.amount > 0


def test_car_two_hours_weekday_with_tax(service):
    receipt = service.checkout(make_session(exit_time=at(11, 11)))
    assert receipt.amount == pytest.approx(672.0)


@pytest.mark.parametrize(
    ("vehicle", "expected"),
    [
        (VehicleType.CAR, 336.0),
        (VehicleType.MOTO, 168.0),
        (VehicleType.TRUCK, 672.0),
        (VehicleType.EV, 268.8),
        (VehicleType.BUS, 1008.0),
    ],
)
def test_one_hour_rate_per_vehicle(service, vehicle, expected):
    assert service.checkout(make_session(vehicle=vehicle)).amount == pytest.approx(expected)


def test_night_hour_is_half_price(service):
    receipt = service.checkout(make_session(entry_time=at(11, 23), exit_time=at(12, 0)))
    assert receipt.amount == pytest.approx(168.0)


def test_weekend_hour_has_surcharge(service):
    receipt = service.checkout(make_session(entry_time=at(12, 10), exit_time=at(12, 11)))
    assert receipt.amount == pytest.approx(403.2)


def test_night_and_weekend_multipliers_combine(service):
    receipt = service.checkout(make_session(entry_time=at(12, 23), exit_time=at(13, 0)))
    assert receipt.amount == pytest.approx(300 * 0.5 * 1.2 * 1.12)


def test_daily_cap_limits_car_price(service):
    receipt = service.checkout(make_session(entry_time=at(11, 8), exit_time=at(11, 18)))
    assert receipt.amount == pytest.approx(2800.0)


def test_daily_cap_grows_with_each_started_day(service):
    receipt = service.checkout(make_session(entry_time=at(11, 8), exit_time=at(13, 8, 1)))
    assert 2800.0 < receipt.amount <= 2500 * 3 * 1.12


def test_lost_ticket_adds_fine(service):
    receipt = service.checkout(make_session(ticket=TicketType.LOST))
    assert receipt.amount == pytest.approx(5936.0)


def test_subscription_up_to_8_hours_is_free(service):
    session = make_session(
        ticket=TicketType.SUBSCRIPTION, entry_time=at(11, 9), exit_time=at(11, 17)
    )
    assert service.checkout(session).amount == 0


def test_subscription_pays_only_hours_over_8(service):
    session = make_session(
        ticket=TicketType.SUBSCRIPTION, entry_time=at(11, 8), exit_time=at(11, 18)
    )
    assert service.checkout(session).amount == pytest.approx(672.0)


def test_valet_truck_has_extra_fees(service):
    session = make_session(vehicle=VehicleType.TRUCK, ticket=TicketType.VALET)
    assert service.checkout(session).amount == pytest.approx(3472.0)


@pytest.mark.parametrize(
    ("discount", "expected"),
    [
        (DiscountType.NONE, 336.0),
        (DiscountType.STUDENT, 302.4),
        (DiscountType.SENIOR, 268.8),
        (DiscountType.DISABLED, 0),
    ],
)
def test_discount_types(service, discount, expected):
    assert service.checkout(make_session(discount=discount)).amount == pytest.approx(expected)


def test_loyalty_discount_after_ten_visits(service):
    amounts = [service.checkout(make_session()).amount for _ in range(11)]
    assert amounts[9] == pytest.approx(336.0)
    assert amounts[10] == pytest.approx(285.6)


def test_exit_before_entry_is_rejected():
    with pytest.raises(InvalidInputError):
        make_session(entry_time=at(11, 10), exit_time=at(11, 9))


def test_exit_equal_to_entry_is_rejected():
    with pytest.raises(InvalidInputError):
        make_session(entry_time=at(11, 10), exit_time=at(11, 10))


def test_checkout_writes_log_file(service, log_path):
    service.checkout(make_session())
    assert "01ABC123;car;normal;60;336.0" in log_path.read_text()


def test_free_stay_is_not_logged_but_counts_as_visit(service, log_path):
    service.checkout(make_session(exit_time=at(11, 9, 10)))
    assert not log_path.exists()
    assert service.visit_counts() == {"01ABC123": 1}


def test_report_totals_receipts(service):
    service.checkout(make_session(plate="01ABC123"))
    service.checkout(make_session(plate="02ABC123", vehicle=VehicleType.MOTO))
    report = service.report()
    assert report.count == 2
    assert report.total_revenue == pytest.approx(336.0 + 168.0)
    assert report.average == pytest.approx(252.0)


def test_empty_report_has_zero_average(service):
    assert service.report().average == 0


def test_most_frequent_plate(service):
    assert service.most_frequent_plate() is None
    service.checkout(make_session(plate="01ABC123"))
    service.checkout(make_session(plate="02ABC123"))
    service.checkout(make_session(plate="02ABC123"))
    assert service.most_frequent_plate() == "02ABC123"


def test_estimate_car_two_hours(service):
    result = service.estimate(VehicleType.CAR, 2, TicketType.NORMAL, DiscountType.NONE)
    assert result == pytest.approx(672.0)
