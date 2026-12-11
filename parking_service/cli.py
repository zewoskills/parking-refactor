from collections.abc import Callable

from parking_service.config import FREE_MINUTES
from parking_service.errors import InvalidInputError
from parking_service.models import (
    DiscountType,
    ParkingSession,
    TicketType,
    VehicleType,
)
from parking_service.service import ParkingService
from parking_service.validation import (
    parse_datetime,
    parse_enum,
    parse_hours,
    parse_plate,
)

MENU = "1) checkout  2) quick estimate  3) report  4) visits  5) exit"
EXIT_CHOICE = "5"


class ParkingCli:
    def __init__(
        self,
        service: ParkingService,
        input_fn: Callable[[str], str] = input,
        print_fn: Callable[[str], None] = print,
    ) -> None:
        self._service = service
        self._input = input_fn
        self._print = print_fn
        self._commands: dict[str, Callable[[], None]] = {
            "1": self._checkout,
            "2": self._estimate,
            "3": self._report,
            "4": self._visits,
        }

    def run(self) -> None:
        self._print("PARKING SYSTEM v2")
        while True:
            self._print(MENU)
            choice = self._input("> ")
            if choice == EXIT_CHOICE:
                self._print("bye")
                return
            command = self._commands.get(choice)
            if command is None:
                self._print("???")
                continue
            try:
                command()
            except InvalidInputError as exc:
                self._print(f"Error: {exc}")

    def _checkout(self) -> None:
        plate = self._input("plate: ")
        vehicle = self._input("vehicle (car/moto/truck/ev/bus): ")
        ticket = self._input("ticket (normal/lost/subscription/valet): ")
        entry = self._input("entry YYYY-MM-DD HH:MM: ")
        exit_time = self._input("exit YYYY-MM-DD HH:MM: ")
        discount = self._input("discount (none/student/disabled/senior): ")
        session = ParkingSession(
            plate=parse_plate(plate),
            vehicle=parse_enum(VehicleType, vehicle, "vehicle"),
            ticket=parse_enum(TicketType, ticket, "ticket"),
            entry_time=parse_datetime(entry),
            exit_time=parse_datetime(exit_time),
            discount=parse_enum(DiscountType, discount, "discount"),
        )
        receipt = self._service.checkout(session)
        if receipt.minutes <= FREE_MINUTES:
            self._print("free, first 15 minutes")
            return
        self._print(
            f"Plate: {receipt.plate} | Vehicle: {receipt.vehicle} | "
            f"Minutes: {receipt.minutes} | To pay: {receipt.amount}"
        )

    def _estimate(self) -> None:
        vehicle = parse_enum(VehicleType, self._input("vehicle: "), "vehicle")
        hours = parse_hours(self._input("hours: "))
        ticket = parse_enum(TicketType, self._input("ticket: "), "ticket")
        discount = parse_enum(DiscountType, self._input("discount: "), "discount")
        self._print(f"estimate: {self._service.estimate(vehicle, hours, ticket, discount)}")

    def _report(self) -> None:
        report = self._service.report()
        self._print("=== REPORT ===")
        self._print(f"revenue: {report.total_revenue}")
        for receipt in report.receipts:
            self._print(
                f"{receipt.plate} - {receipt.vehicle} - {receipt.minutes} min - {receipt.amount}"
            )
        self._print(f"total cars: {report.count}")
        if report.count:
            self._print(f"average: {report.average}")

    def _visits(self) -> None:
        for plate, count in self._service.visit_counts().items():
            self._print(f"{plate} -> {count}")
        best = self._service.most_frequent_plate()
        if best is not None:
            self._print(f"most frequent: {best}")
