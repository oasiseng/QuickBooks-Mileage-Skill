from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass(frozen=True)
class CalendarEvent:
    id: str
    start: datetime
    end: datetime
    title: str
    location: str | None
    description: str | None
    source: str
    vehicle: str | None = None
    trip_type: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class TripLeg:
    date: datetime
    trip_type: str
    purpose: str
    vehicle: str
    start_address: str
    end_address: str
    source_event_id: str
    source: str
    distance_miles: float | None = None
    deduction: float | None = None
    logging_method: str = "Manual"
    notes: list[str] = field(default_factory=list)


@dataclass
class RunWarning:
    code: str
    message: str
    event_id: str | None = None
    source: str | None = None


@dataclass
class RunResult:
    month: str
    events: list[CalendarEvent]
    legs: list[TripLeg]
    warnings: list[RunWarning]
    csv_path: str | None = None
    report_path: str | None = None

    @property
    def total_miles(self) -> float:
        return round(sum(leg.distance_miles or 0 for leg in self.legs), 1)

    @property
    def total_deduction(self) -> float:
        return round(sum(leg.deduction or 0 for leg in self.legs), 2)
