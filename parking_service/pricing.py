from datetime import datetime, timedelta

from parking_service.config import (
    DAILY_CAPS,
    DISCOUNT_RATES,
    FIRST_WEEKEND_WEEKDAY,
    HOURLY_RATES,
    LOYALTY_DISCOUNT,
    LOYALTY_VISITS_THRESHOLD,
    MINUTES_PER_DAY,
    NIGHT_END_HOUR,
    NIGHT_MULTIPLIER,
    NIGHT_START_HOUR,
    TAX_RATE,
    WEEKEND_MULTIPLIER,
)
from parking_service.models import (
    DiscountType,
    ParkingSession,
    TicketType,
    VehicleType,
)
from parking_service.strategies import TICKET_STRATEGIES, TicketContext


def is_night(moment: datetime) -> bool:
    return moment.hour >= NIGHT_START_HOUR or moment.hour < NIGHT_END_HOUR


def is_weekend(moment: datetime) -> bool:
    return moment.weekday() >= FIRST_WEEKEND_WEEKDAY


def hourly_base_amount(
    entry_time: datetime, exit_time: datetime, hourly_rate: int
) -> tuple[float, float]:
    """Return (amount, billed_hours) charging hour by hour from the entry moment."""
    total = 0.0
    billed_hours = 0.0
    current = entry_time
    while current < exit_time:
        following = min(current + timedelta(hours=1), exit_time)
        part = (following - current).total_seconds() / 3600.0
        amount = hourly_rate * part
        if is_night(current):
            amount *= NIGHT_MULTIPLIER
        if is_weekend(current):
            amount *= WEEKEND_MULTIPLIER
        total += amount
        billed_hours += part
        current = following
    return total, billed_hours


def apply_daily_cap(amount: float, vehicle: VehicleType, minutes: int) -> float:
    days_started = minutes // MINUTES_PER_DAY + 1
    return min(amount, DAILY_CAPS[vehicle] * days_started)


def reduce_by_rate(amount: float, rate: float) -> float:
    return amount - amount * rate


def add_tax_and_round(amount: float) -> float:
    return round(amount + amount * TAX_RATE, 2)


def calculate_amount(session: ParkingSession, visit_number: int) -> float:
    base, billed_hours = hourly_base_amount(
        session.entry_time, session.exit_time, HOURLY_RATES[session.vehicle]
    )
    base = apply_daily_cap(base, session.vehicle, session.minutes)
    context = TicketContext(session.vehicle, base, billed_hours)
    amount = TICKET_STRATEGIES[session.ticket].apply(context)
    amount = reduce_by_rate(amount, DISCOUNT_RATES[session.discount])
    if visit_number > LOYALTY_VISITS_THRESHOLD:
        amount = reduce_by_rate(amount, LOYALTY_DISCOUNT)
    return add_tax_and_round(amount)


def estimate_amount(
    vehicle: VehicleType, hours: float, ticket: TicketType, discount: DiscountType
) -> float:
    base = HOURLY_RATES[vehicle] * hours
    amount = TICKET_STRATEGIES[ticket].apply(TicketContext(vehicle, base, hours))
    amount = reduce_by_rate(amount, DISCOUNT_RATES[discount])
    return add_tax_and_round(amount)
