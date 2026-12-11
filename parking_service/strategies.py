from dataclasses import dataclass
from typing import Protocol

from parking_service.config import (
    HEAVY_VEHICLES,
    HOURLY_RATES,
    LOST_TICKET_FINE,
    SUBSCRIPTION_FREE_HOURS,
    VALET_FEE,
    VALET_HEAVY_SURCHARGE,
)
from parking_service.models import TicketType, VehicleType


@dataclass(frozen=True)
class TicketContext:
    vehicle: VehicleType
    base_amount: float
    billed_hours: float


class TicketStrategy(Protocol):
    def apply(self, context: TicketContext) -> float: ...


class NormalTicket:
    def apply(self, context: TicketContext) -> float:
        return context.base_amount


class LostTicket:
    def apply(self, context: TicketContext) -> float:
        return context.base_amount + LOST_TICKET_FINE


class SubscriptionTicket:
    def apply(self, context: TicketContext) -> float:
        extra_hours = context.billed_hours - SUBSCRIPTION_FREE_HOURS
        if extra_hours <= 0:
            return 0.0
        return extra_hours * HOURLY_RATES[context.vehicle]


class ValetTicket:
    def apply(self, context: TicketContext) -> float:
        amount = context.base_amount + VALET_FEE
        if context.vehicle in HEAVY_VEHICLES:
            amount += VALET_HEAVY_SURCHARGE
        return amount


TICKET_STRATEGIES: dict[TicketType, TicketStrategy] = {
    TicketType.NORMAL: NormalTicket(),
    TicketType.LOST: LostTicket(),
    TicketType.SUBSCRIPTION: SubscriptionTicket(),
    TicketType.VALET: ValetTicket(),
}
