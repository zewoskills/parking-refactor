from parking_service.cli import ParkingCli
from parking_service.service import ParkingService
from parking_service.storage import InMemoryReceiptStore, VisitRepository


def run_cli(answers: list[str]) -> list[str]:
    service = ParkingService(VisitRepository(), InMemoryReceiptStore())
    queue = iter(answers)
    output: list[str] = []
    ParkingCli(service, input_fn=lambda _: next(queue), print_fn=output.append).run()
    return output


def test_checkout_flow_prints_amount():
    output = run_cli(
        [
            "1",
            "01ABC123",
            "car",
            "normal",
            "2026-12-11 09:00",
            "2026-12-11 12:30",
            "student",
            "5",
        ]
    )
    assert any("To pay: 1058.4" in line for line in output)


def test_free_stay_prints_free_message():
    output = run_cli(
        [
            "1",
            "01ABC123",
            "car",
            "normal",
            "2026-12-11 09:00",
            "2026-12-11 09:10",
            "none",
            "5",
        ]
    )
    assert "free, first 15 minutes" in output


def test_bad_plate_prints_error_and_continues():
    output = run_cli(
        [
            "1",
            "bad",
            "car",
            "normal",
            "2026-12-11 09:00",
            "2026-12-11 10:00",
            "none",
            "5",
        ]
    )
    assert any(line.startswith("Error:") for line in output)
    assert output[-1] == "bye"


def test_unknown_menu_choice():
    assert "???" in run_cli(["9", "5"])


def test_estimate_flow():
    output = run_cli(["2", "car", "2", "normal", "none", "5"])
    assert "estimate: 672.0" in output


def test_estimate_with_unknown_vehicle_prints_error():
    output = run_cli(["2", "spaceship", "2", "normal", "none", "5"])
    assert any(line.startswith("Error:") for line in output)


def test_report_and_visits_after_checkout():
    output = run_cli(
        [
            "1",
            "01ABC123",
            "car",
            "normal",
            "2026-12-11 09:00",
            "2026-12-11 10:00",
            "none",
            "3",
            "4",
            "5",
        ]
    )
    assert "total cars: 1" in output
    assert "most frequent: 01ABC123" in output
