from pathlib import Path

from parking_service.cli import ParkingCli
from parking_service.service import ParkingService
from parking_service.storage import FileReceiptStore, VisitRepository

LOG_PATH = Path("parking_log.txt")


def main() -> None:
    service = ParkingService(VisitRepository(), FileReceiptStore(LOG_PATH))
    ParkingCli(service).run()


if __name__ == "__main__":
    main()
