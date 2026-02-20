from __future__ import annotations

import sys

from fuel_efficiency import FuelEfficiencyProcessor, TAPFuelLogClient
from fuel_efficiency.client import FuelLogError
from fuel_efficiency.processor import InvalidFlightDataError


def main() -> None:
    flight_ids = sys.argv[1:]
    if not flight_ids:
        print("Usage: fuel-efficiency <flight_id> [flight_id ...]")
        sys.exit(1)

    client = TAPFuelLogClient()
    processor = FuelEfficiencyProcessor(client)

    try:
        results = processor.process(flight_ids)
    except FuelLogError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
    except InvalidFlightDataError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    for r in results:
        print(
            f"{r.flight_id}: "
            f"fuel_spent={r.fuel_spent:.1f}, "
            f"consumption_rate={r.fuel_consumption_rate:.4f}"
        )


if __name__ == "__main__":
    main()
