import pytest

from fuel_efficiency.client import FlightNotFoundError, FlightRecord
from fuel_efficiency.processor import (
    FuelEfficiencyProcessor,
    FuelEfficiencyResult,
    InvalidFlightDataError,
)


class FakeFuelLogClient:
    def __init__(self, records: dict[str, FlightRecord]) -> None:
        self._records = records

    def get_fuel_log(self, flight_id: str) -> FlightRecord:
        if flight_id not in self._records:
            raise FlightNotFoundError(f"Flight {flight_id} not found")
        return self._records[flight_id]


def _make_client(*records: FlightRecord) -> FakeFuelLogClient:
    return FakeFuelLogClient({r["id"]: r for r in records})


class TestFuelEfficiencyProcessor:
    def test_single_flight(self):
        client = _make_client(
            {"id": "TP302", "start_fuel": 5000, "end_fuel": 1200, "distance": 800}
        )
        processor = FuelEfficiencyProcessor(client)
        results = processor.process(["TP302"])

        assert len(results) == 1
        assert results[0] == FuelEfficiencyResult(
            flight_id="TP302",
            fuel_spent=3800.0,
            fuel_consumption_rate=4.75,
        )

    def test_multiple_flights(self):
        client = _make_client(
            {"id": "TP302", "start_fuel": 5000, "end_fuel": 1200, "distance": 800},
            {"id": "TP501", "start_fuel": 10000, "end_fuel": 3000, "distance": 3500},
        )
        processor = FuelEfficiencyProcessor(client)
        results = processor.process(["TP302", "TP501"])

        assert len(results) == 2
        assert results[0].flight_id == "TP302"
        assert results[0].fuel_spent == 3800.0
        assert results[1].flight_id == "TP501"
        assert results[1].fuel_spent == 7000.0
        assert results[1].fuel_consumption_rate == 2.0

    def test_empty_flight_list(self):
        client = _make_client()
        processor = FuelEfficiencyProcessor(client)
        results = processor.process([])

        assert results == []

    def test_fuel_consumption_rate_calculation(self):
        client = _make_client(
            {"id": "TP100", "start_fuel": 2000, "end_fuel": 1000, "distance": 500}
        )
        processor = FuelEfficiencyProcessor(client)
        results = processor.process(["TP100"])

        assert results[0].fuel_spent == 1000.0
        assert results[0].fuel_consumption_rate == 2.0

    def test_zero_distance_raises(self):
        client = _make_client(
            {"id": "TP999", "start_fuel": 5000, "end_fuel": 1000, "distance": 0}
        )
        processor = FuelEfficiencyProcessor(client)

        with pytest.raises(InvalidFlightDataError, match="distance must be positive"):
            processor.process(["TP999"])

    def test_negative_distance_raises(self):
        client = _make_client(
            {"id": "TP999", "start_fuel": 5000, "end_fuel": 1000, "distance": -100}
        )
        processor = FuelEfficiencyProcessor(client)

        with pytest.raises(InvalidFlightDataError, match="distance must be positive"):
            processor.process(["TP999"])

    def test_negative_fuel_spent_raises(self):
        client = _make_client(
            {"id": "TP888", "start_fuel": 1000, "end_fuel": 5000, "distance": 800}
        )
        processor = FuelEfficiencyProcessor(client)

        with pytest.raises(InvalidFlightDataError, match="negative fuel spent"):
            processor.process(["TP888"])

    def test_zero_fuel_spent(self):
        client = _make_client(
            {"id": "TP700", "start_fuel": 3000, "end_fuel": 3000, "distance": 500}
        )
        processor = FuelEfficiencyProcessor(client)
        results = processor.process(["TP700"])

        assert results[0].fuel_spent == 0.0
        assert results[0].fuel_consumption_rate == 0.0

    def test_flight_not_found_raises(self):
        client = _make_client()
        processor = FuelEfficiencyProcessor(client)

        with pytest.raises(FlightNotFoundError):
            processor.process(["NONEXISTENT"])

    def test_result_uses_caller_flight_id(self):
        records = {"query-id": FlightRecord(
            id="canonical-id", start_fuel=5000, end_fuel=1200, distance=800
        )}
        client = FakeFuelLogClient(records)
        processor = FuelEfficiencyProcessor(client)
        results = processor.process(["query-id"])

        assert results[0].flight_id == "query-id"
