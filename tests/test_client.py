import requests
import responses
import pytest

from fuel_efficiency.client import (
    TAPFuelLogClient,
    FuelLogError,
    FlightNotFoundError,
    InvalidResponseError,
)

BASE_URL = TAPFuelLogClient.BASE_URL


@pytest.fixture
def client() -> TAPFuelLogClient:
    return TAPFuelLogClient()


@responses.activate
def test_successful_response(client: TAPFuelLogClient):
    payload = {"id": "TP302", "start_fuel": 5000, "end_fuel": 1200, "distance": 800}
    responses.get(f"{BASE_URL}/TP302", json=payload, status=200)

    record = client.get_fuel_log("TP302")

    assert record == payload


@responses.activate
def test_404_raises_flight_not_found(client: TAPFuelLogClient):
    responses.get(f"{BASE_URL}/TP999", status=404)

    with pytest.raises(FlightNotFoundError, match="TP999"):
        client.get_fuel_log("TP999")


@responses.activate
def test_500_raises_fuel_log_error(client: TAPFuelLogClient):
    responses.get(f"{BASE_URL}/TP302", status=500)

    with pytest.raises(FuelLogError, match="500"):
        client.get_fuel_log("TP302")


@responses.activate
def test_invalid_json_raises_invalid_response(client: TAPFuelLogClient):
    responses.get(f"{BASE_URL}/TP302", body="not json", status=200)

    with pytest.raises(InvalidResponseError, match="Invalid JSON"):
        client.get_fuel_log("TP302")


@responses.activate
def test_missing_fields_raises_invalid_response(client: TAPFuelLogClient):
    responses.get(f"{BASE_URL}/TP302", json={"id": "TP302"}, status=200)

    with pytest.raises(InvalidResponseError, match="Missing fields"):
        client.get_fuel_log("TP302")


@responses.activate
def test_network_error_raises_fuel_log_error(client: TAPFuelLogClient):
    responses.get(f"{BASE_URL}/TP302", body=requests.ConnectionError("timeout"))

    with pytest.raises(FuelLogError, match="Request failed"):
        client.get_fuel_log("TP302")


@responses.activate
def test_flight_id_is_url_encoded(client: TAPFuelLogClient):
    payload = {"id": "TP/302", "start_fuel": 5000, "end_fuel": 1200, "distance": 800}
    responses.get(f"{BASE_URL}/TP%2F302", json=payload, status=200)

    record = client.get_fuel_log("TP/302")

    assert record["id"] == "TP/302"
