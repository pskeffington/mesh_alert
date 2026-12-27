"""Offline schema checks. Does not import monitor, open devices or contact models."""
from copy import deepcopy
from pathlib import Path
from datetime import datetime
import json
from jsonschema import Draft202012Validator, FormatChecker

SCHEMA = Path(__file__).with_name("observation.v1.schema.json")
schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
Draft202012Validator.check_schema(schema)
checker = FormatChecker()
# Explicitly enforce the contract's UTC dates even if optional RFC3339
# format-checker dependencies are not installed.
@checker.checks("date-time", raises=(ValueError, TypeError))
def valid_utc_date(value):
    if not isinstance(value, str) or not value.endswith("Z"):
        return False
    datetime.fromisoformat(value[:-1] + "+00:00")
    return True

validator = Draft202012Validator(schema, format_checker=checker)

base = {
    "version": "mesh-alert.observation/1",
    "station": "DEMO",
    "clip": 1,
    "skipped": 0,
    "processed_at": "2026-01-01T12:00:00Z",
    "age_ms": 100,
    "classification": {"status": "classified", "label": "ambient", "provider": "input_audio"},
    "direction_observation": {"status": "unknown", "reason": "mono_capture"},
    "advisory": {"status": "none"},
}


def patch(*pairs):
    record = deepcopy(base)
    for name, value in pairs:
        record[name] = value
    return record


def check(name, record, expected):
    errors = list(validator.iter_errors(record))
    if (not errors) != expected:
        raise AssertionError(f"{name}: expected valid={expected}; errors={errors}")
    print(f"PASS {name}")


if __name__ == "__main__":
    cases = [
        ("classified ambient", base, True),
        ("valid abstention", patch(("classification", {"status": "classified", "label": "unknown", "provider": "input_audio"})), True),
        ("unavailable null", patch(("classification", {"status": "unavailable", "label": None, "provider": "input_audio"})), True),
        ("stale null", patch(("classification", {"status": "stale", "label": None, "provider": "input_audio"})), True),
        ("human ambient note", patch(("direction_observation", {"status": "operator_reported", "source": "human", "frame": "station_relative", "sector": "left", "observed_at": "2026-01-01T12:00:00Z"})), True),
        ("classification cannot be prose", patch(("classification", {"status": "classified", "label": "maybe ambient", "provider": "input_audio"})), False),
        ("classified cannot be null", patch(("classification", {"status": "classified", "label": None, "provider": "input_audio"})), False),
        ("unavailable cannot assert label", patch(("classification", {"status": "unavailable", "label": "ambient", "provider": "input_audio"})), False),
        ("unavailable cannot submit", patch(("classification", {"status": "unavailable", "label": None, "provider": "input_audio"}), ("advisory", {"status": "submitted"})), False),
        ("stale cannot submit", patch(("classification", {"status": "stale", "label": None, "provider": "input_audio"}), ("advisory", {"status": "submitted"})), False),
        ("ambient cannot submit", patch(("advisory", {"status": "submitted"})), False),
        ("invalid station", patch(("station", "DEMO\nXX")), False),
        ("trailing station newline", patch(("station", "DEMO\n")), False),
        ("impossible calendar date", patch(("processed_at", "2026-02-30T12:00:00Z")), False),
        ("bad UTC", patch(("processed_at", "not-a-UTC-timeZ")), False),
        ("missing offset", patch(("processed_at", "2026-01-01T12:00:00")), False),
        ("boolean age is not integer", patch(("age_ms", True)), False),
        ("negative skipped", patch(("skipped", -1)), False),
        ("model cannot report direction", patch(("direction_observation", {"status": "operator_reported", "source": "model", "frame": "station_relative", "sector": "left", "observed_at": "2026-01-01T12:00:00Z"})), False),
        ("numeric bearing not in contract", patch(("direction_observation", {"status": "unknown", "reason": "mono_capture", "bearing": 90})), False),
        ("coordinates not in contract", patch(("coordinates", [0, 0])), False),
        ("raw audio not in contract", patch(("audio", "synthetic")), False),
    ]
    for name, record, expected in cases:
        check(name, record, expected)
    print(f"PASS {len(cases)} synthetic schema cases; no runtime or hardware evaluation")
