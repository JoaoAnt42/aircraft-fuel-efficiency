# Aircraft Fuel Efficiency Processor

Processes fuel consumption data from the TAP fleet to monitor carbon emissions. Calculates fuel spent and consumption rate per flight.

## Setup

```bash
uv sync
```

## Usage

```bash
uv run fuel-efficiency TP302 TP501
```

Or programmatically:

```python
from fuel_efficiency import FuelEfficiencyProcessor, TAPFuelLogClient

client = TAPFuelLogClient()
processor = FuelEfficiencyProcessor(client)
results = processor.process(["TP302", "TP501"])

for r in results:
    print(f"{r.flight_id}: spent={r.fuel_spent}, rate={r.fuel_consumption_rate}")
```

## Testing

```bash
uv run pytest -v
```

## Linting & Type Checking

```bash
uv run ruff check src/ tests/
uv run mypy src/
```
