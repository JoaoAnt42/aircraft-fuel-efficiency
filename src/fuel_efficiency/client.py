from __future__ import annotations

from typing import Protocol, TypedDict
from urllib.parse import quote

import requests


class FlightRecord(TypedDict):
    id: str
    start_fuel: float
    end_fuel: float
    distance: float


REQUIRED_FIELDS = {"id", "start_fuel", "end_fuel", "distance"}


class FuelLogError(Exception):
    pass


class FlightNotFoundError(FuelLogError):
    pass


class InvalidResponseError(FuelLogError):
    pass


class FuelLogClient(Protocol):
    def get_fuel_log(self, flight_id: str) -> FlightRecord:
        """Fetch a flight's fuel log.

        Raises:
            FlightNotFoundError: If the flight_id does not exist.
            FuelLogError: On any other retrieval failure.
        """
        ...


class TAPFuelLogClient:
    BASE_URL = "https://api.tap.pt/v1/fuel-logs"
    TIMEOUT = (5, 30)

    def __init__(self) -> None:
        self._session = requests.Session()

    def get_fuel_log(self, flight_id: str) -> FlightRecord:
        url = f"{self.BASE_URL}/{quote(flight_id, safe='')}"
        try:
            response = self._session.get(url, timeout=self.TIMEOUT)
        except requests.RequestException as exc:
            raise FuelLogError(f"Request failed for flight {flight_id}") from exc

        if response.status_code == 404:
            raise FlightNotFoundError(f"Flight {flight_id} not found")
        try:
            response.raise_for_status()
        except requests.HTTPError as exc:
            raise FuelLogError(
                f"API error {response.status_code} for flight {flight_id}"
            ) from exc

        try:
            data = response.json()
        except requests.JSONDecodeError as exc:
            raise InvalidResponseError(
                f"Invalid JSON response for flight {flight_id}"
            ) from exc

        missing = REQUIRED_FIELDS - data.keys()
        if missing:
            raise InvalidResponseError(
                f"Missing fields {missing} in response for flight {flight_id}"
            )

        return data
