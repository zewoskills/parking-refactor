from parking_service.config import FREE_MINUTES
from parking_service.models import (
    DiscountType,
    ParkingSession,
    Receipt,
    Report,
    TicketType,
    VehicleType,
)
from parking_service.pricing import calculate_amount, estimate_amount
from parking_service.storage import ReceiptStore, VisitRepository


class ParkingService:
    def __init__(self, visits: VisitRepository, receipts: ReceiptStore) -> None:
        self._visits = visits
        self._receipts = receipts

    def checkout(self, session: ParkingSession) -> Receipt:
        visit_number = self._visits.register(session.plate)
        if session.minutes <= FREE_MINUTES:
            return self._build_receipt(session, 0.0)
        receipt = self._build_receipt(session, calculate_amount(session, visit_number))
        self._receipts.add(receipt)
        return receipt

    def estimate(
        self,
        vehicle: VehicleType,
        hours: float,
        ticket: TicketType,
        discount: DiscountType,
    ) -> float:
        return estimate_amount(vehicle, hours, ticket, discount)

    def report(self) -> Report:
        receipts = self._receipts.all()
        return Report(sum(r.amount for r in receipts), receipts)

    def visit_counts(self) -> dict[str, int]:
        return self._visits.counts()

    def most_frequent_plate(self) -> str | None:
        return self._visits.most_frequent()

    @staticmethod
    def _build_receipt(session: ParkingSession, amount: float) -> Receipt:
        return Receipt(
            plate=session.plate,
            vehicle=session.vehicle,
            ticket=session.ticket,
            minutes=session.minutes,
            amount=amount,
        )
