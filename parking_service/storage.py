from pathlib import Path
from typing import Protocol

from parking_service.models import Receipt


class VisitRepository:
    def __init__(self) -> None:
        self._counts: dict[str, int] = {}

    def register(self, plate: str) -> int:
        self._counts[plate] = self._counts.get(plate, 0) + 1
        return self._counts[plate]

    def counts(self) -> dict[str, int]:
        return dict(self._counts)

    def most_frequent(self) -> str | None:
        if not self._counts:
            return None
        return max(self._counts, key=self._counts.__getitem__)


class ReceiptStore(Protocol):
    def add(self, receipt: Receipt) -> None: ...

    def all(self) -> tuple[Receipt, ...]: ...


class InMemoryReceiptStore:
    def __init__(self) -> None:
        self._receipts: list[Receipt] = []

    def add(self, receipt: Receipt) -> None:
        self._receipts.append(receipt)

    def all(self) -> tuple[Receipt, ...]:
        return tuple(self._receipts)


class FileReceiptStore(InMemoryReceiptStore):
    def __init__(self, path: Path) -> None:
        super().__init__()
        self._path = path

    def add(self, receipt: Receipt) -> None:
        super().add(receipt)
        line = (
            f"{receipt.plate};{receipt.vehicle};{receipt.ticket};"
            f"{receipt.minutes};{receipt.amount}\n"
        )
        with self._path.open("a", encoding="utf-8") as file:
            file.write(line)
