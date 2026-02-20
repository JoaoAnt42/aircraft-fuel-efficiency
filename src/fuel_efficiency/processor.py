from __future__ import annotations

from dataclasses import dataclass

from fuel_efficiency.client import FuelLogClient


@dataclass
class FuelEfficiencyResult:
    flight_id: str
    fuel_spent: float
    fuel_consumption_rate: float


class InvalidFlightDataError(ValueError):
    pass


class FuelEfficiencyProcessor:
    def __init__(self, client: FuelLogClient) -> None:
        self._client = client

    def process(self, flight_ids: list[str]) -> list[FuelEfficiencyResult]:
        results = []
        for flight_id in flight_ids:
            record = self._client.get_fuel_log(flight_id)

            fuel_spent = record["start_fuel"] - record["end_fuel"]
            if fuel_spent < 0:
                raise InvalidFlightDataError(
                    f"Flight {flight_id}: negative fuel spent "
                    f"(start={record['start_fuel']}, end={record['end_fuel']})"
                )

            distance = record["distance"]
            if distance <= 0:
                raise InvalidFlightDataError(
                    f"Flight {flight_id}: distance must be positive, got {distance}"
                )

            # Use the caller's flight_id, not the record's canonical id
            results.append(
                FuelEfficiencyResult(
                    flight_id=flight_id,
                    fuel_spent=fuel_spent,
                    fuel_consumption_rate=fuel_spent / distance,
                )
            )
        return results
