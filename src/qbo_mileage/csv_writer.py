from __future__ import annotations

import csv
from pathlib import Path

from .dates import format_qbo_date
from .models import TripLeg

QBO_COLUMNS = [
    "Date",
    "Type",
    "Trip Purpose",
    "Vehicle",
    "Start Address",
    "End Address",
    "Distance",
    "Deduction",
    "Logging Method",
]


def write_qbo_csv(path: str | Path, legs: list[TripLeg]) -> Path:
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=QBO_COLUMNS)
        writer.writeheader()
        for leg in legs:
            writer.writerow(leg_to_row(leg))
    return output_path


def leg_to_row(leg: TripLeg) -> dict[str, str]:
    return {
        "Date": format_qbo_date(leg.date),
        "Type": leg.trip_type,
        "Trip Purpose": leg.purpose,
        "Vehicle": leg.vehicle,
        "Start Address": leg.start_address,
        "End Address": leg.end_address,
        "Distance": _format_float(leg.distance_miles, 1),
        "Deduction": _format_float(leg.deduction, 2),
        "Logging Method": leg.logging_method,
    }


def _format_float(value: float | None, digits: int) -> str:
    if value is None:
        return ""
    return f"{value:.{digits}f}"
