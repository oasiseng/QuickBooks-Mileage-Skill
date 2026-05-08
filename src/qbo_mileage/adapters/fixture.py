from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

from qbo_mileage.dates import default_end, parse_datetime
from qbo_mileage.models import CalendarEvent


class FixtureAdapter:
    def __init__(self, source_name: str, settings: dict[str, Any], timezone: str) -> None:
        self.source_name = source_name
        self.settings = settings
        self.timezone = timezone

    def fetch_events(self, start: datetime, end: datetime) -> list[CalendarEvent]:
        path = Path(self.settings["path"])
        if not path.is_absolute():
            path = Path(self.settings.get("base_dir", ".")).joinpath(path)
        data = json.loads(path.read_text(encoding="utf-8"))
        events = [self._to_event(item) for item in data]
        return [event for event in events if start <= event.start < end]

    def _to_event(self, item: dict[str, Any]) -> CalendarEvent:
        start = parse_datetime(item.get("start") or item.get("date"), self.timezone)
        end_value = item.get("end")
        end = parse_datetime(end_value, self.timezone) if end_value else default_end(start)
        return CalendarEvent(
            id=str(item.get("id") or f"fixture-{start.isoformat()}-{item.get('title', '')}"),
            start=start,
            end=end,
            title=str(item.get("title") or "Untitled"),
            location=_clean(item.get("location")),
            description=_clean(item.get("description")),
            source=self.source_name,
            vehicle=_clean(item.get("vehicle")),
            trip_type=_clean(item.get("type")),
            metadata=dict(item.get("metadata", {})),
        )


def _clean(value: object) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None
