from __future__ import annotations

from datetime import datetime
from typing import Protocol

from qbo_mileage.models import CalendarEvent


class CalendarAdapter(Protocol):
    source_name: str

    def fetch_events(self, start: datetime, end: datetime) -> list[CalendarEvent]:
        ...
