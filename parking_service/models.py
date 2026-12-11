from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum

from parking_service.errors import InvalidInputError


class VehicleType(StrEnum):
    CAR = "car"
    MOTO = "moto"
    TRUCK = "truck"
    EV = "ev"
    BUS = "bus"


class TicketType(StrEnum):
    NORMAL = "normal"
    LOST = "lost"
    SUBSCRIPTION = "subscription"
    VALET = "valet"


class DiscountType(StrEnum):
    NONE = "none"
    STUDENT = "student"
    DISABLED = "disabled"
    SENIOR = "senior"


@dataclass(frozen=True)
class ParkingSession:
    plate: str
    vehicle: VehicleType
    ticket: TicketType
    entry_time: datetime
    exit_time: datetime
    discount: DiscountType = DiscountType.NONE

    def __post_init__(self) -> None:
        if self.exit_time <= self.entry_time:
            raise InvalidInputError("exit time must be after entry time")

    @property
    def minutes(self) -> int:
        return int((self.exit_time - self.entry_time).total_seconds() / 60)


@dataclass(frozen=True)
class Receipt:
    plate: str
    vehicle: VehicleType
    ticket: TicketType
    minutes: int
    amount: float


@dataclass(frozen=True)
class Report:
    total_revenue: float
    receipts: tuple[Receipt, ...]

    @property
    def count(self) -> int:
        return len(self.receipts)

    @property
    def average(self) -> float:
        return self.total_revenue / self.count if self.count else 0.0
