# parking-refactor

Parking fee service: refactoring of a legacy monolith (exam project).

- **v1** is the intentionally messy baseline: one 235-line file, `parking.py`. It is kept in Git history and marked with the tag `v1` (`git checkout v1` shows it).
- **v2** is the refactored version: the package `parking_service/`, covered by tests and protected by a Quality Gate.

## Business rules

- The first 15 minutes are free.
- Hourly rate by vehicle: car 300, moto 150, truck 600, ev 240, bus 900. Each vehicle has a daily cap.
- Night hours (22:00-06:00) cost 50% less, weekend hours cost 20% more.
- Ticket types: `normal`, `lost` (+5000 fine), `subscription` (first 8 hours free), `valet` (+1500, +1000 more for truck and bus).
- Discounts: student 10%, senior 20%, disabled 100%; loyalty 15% from the 11th visit of the same plate.
- 12% tax is added to the final amount.

## Structure (v2)

| Module | Responsibility |
|---|---|
| `models.py` | Enums and dataclasses: `ParkingSession`, `Receipt`, `Report` |
| `config.py` | All rates, limits and coefficients (no magic numbers elsewhere) |
| `strategies.py` | Strategy pattern for ticket types |
| `pricing.py` | Pure pricing functions, no I/O |
| `validation.py` | Parsing and validation of user input |
| `storage.py` | Visit counter and receipt storage (file writes use `with`) |
| `service.py` | `ParkingService`: use cases (checkout, estimate, report) |
| `cli.py` | The only module that uses `input()` and `print()` |
| `errors.py`, `__main__.py` | Custom exception, entry point |

## Run

```
python -m parking_service
```

## Tests

```
python -m pytest -q
```

57 test cases (pytest): positive scenarios, boundary values (15 free minutes, night and weekend hours, daily cap, 8 subscription hours, loyalty threshold) and invalid input. The service is a command line application, not a web service, so Playwright E2E tests do not apply; the CLI is tested through injected input and output.

## Linting and formatting

Rules are in `pyproject.toml`: Ruff `E, F, I, UP, B, SIM, C90` plus `ANN` (type hints), maximum complexity 10.

```
python -m ruff check .
python -m ruff format --check .
```

## Quality Gate (pre-commit hook)

The hook blocks a commit when `ruff check`, `ruff format --check` or `pytest` fails.

Install it once after cloning:

```
python scripts/install_hooks.py
```

This copies `scripts/pre-commit` to `.git/hooks/pre-commit`. The hook uses the interpreter from `.venv` when it exists.

## Metrics: was (v1) / now (v2)

| Metric | Was (v1) | Now (v2) |
|---|---|---|
| Ruff warnings, rules `E,F,I,UP,B,SIM,C90` | 26 | 0 |
| Ruff warnings, project config (with `ANN`) | 42 | 0 |
| Pylint messages (docstring checks `C0114, C0115, C0116, R0903` disabled) | 36 | 0 |
| Max cyclomatic complexity (radon) | 40 | 5 |
| Average cyclomatic complexity (radon) | 14.6 (C) | 1.7 (A) |
| Longest function | 127 lines | 23 lines |
| Modules (`.py` files) | 1 | 11 |
| `ruff format --check` | fails | passes |
| Tests | 0 | 57 |
| Type hints | none | all functions in `parking_service` |

Commands used:

```
ruff check . --select E,F,I,UP,B,SIM,C90
radon cc parking_service -s -a
pylint parking_service --disable=C0114,C0115,C0116,R0903
```

Note: v2 has no docstrings, so Pylint with default settings reports missing-docstring messages for it.

## Git flow

Work was done through GitHub Issues, one branch and one Pull Request per issue:

| Issue | Branch |
|---|---|
| #1 pytest safety net | `test/safety-net` |
| #2 split the God module, Strategy pattern | `refactor/decompose-strategy` |
| #3 Ruff and type hints | `chore/ruff-types` |
| #4 Quality Gate and README metrics | `ci/pre-commit-hook` |

## Known differences between v1 and v2

Prices are identical to v1 (checked on 20,000 random scenarios). Intentional changes:

1. Invalid input raises `InvalidInputError` instead of returning `None`.
2. Input is validated before the free-minutes rule (v1 accepted an unknown vehicle for stays under 15 minutes).
3. The quick estimate applies the same ticket rules as checkout (v1 ignored the subscription ticket there).
4. The console messages "lost ticket fine applied" and "loyalty discount" were removed.
