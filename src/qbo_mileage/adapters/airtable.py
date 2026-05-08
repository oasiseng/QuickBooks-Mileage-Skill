from __future__ import annotations

import urllib.parse
from datetime import datetime
from typing import Any

from qbo_mileage.dates import default_end, parse_datetime
from qbo_mileage.http import request_json
from qbo_mileage.models import CalendarEvent


class AirtableAdapter:
    def __init__(self, source_name: str, settings: dict[str, Any], timezone: str) -> None:
        self.source_name = source_name
        self.settings = settings
        self.timezone = timezone
        self.fields = dict(settings.get("fields", {}))

    def fetch_events(self, start: datetime, end: datetime) -> list[CalendarEvent]:
        api_key = self.settings.get("api_key")
        base_id = self.settings.get("base_id")
        table_name = self.settings.get("table_name")
        if not api_key:
            raise ValueError("Airtable api_key is required")
        if not base_id:
            raise ValueError("Airtable base_id is required")
        if not table_name:
            raise ValueError("Airtable table_name is required")

        table_path = urllib.parse.quote(str(table_name), safe="")
        url = f"https://api.airtable.com/v0/{base_id}/{table_path}"
        offset = None
        events: list[CalendarEvent] = []
        while True:
            payload = request_json(
                "GET",
                url,
                headers={"Authorization": f"Bearer {api_key}"},
                params={
                    "pageSize": 100,
                    "offset": offset,
                    "view": self.settings.get("view"),
                    "filterByFormula": self.settings.get("filter_formula"),
                },
                timeout=60,
            )
            for record in payload.get("records", []):
                event = self._record_to_event(record)
                if start <= event.start < end:
                    events.append(event)
            offset = payload.get("offset")
            if not offset:
                break
        return events

    def _record_to_event(self, record: dict[str, Any]) -> CalendarEvent:
        values = record.get("fields", {})
        start_value = self._field(values, "start") or self._field(values, "date")
        start = parse_datetime(start_value, self.timezone)
        end_value = self._field(values, "end")
        end = parse_datetime(end_value, self.timezone) if end_value else default_end(start)
        location = self._field(values, "location")
        title = self._field(values, "title") or "Inspection"
        description = self._field(values, "description")
        metadata = {
            "airtable_record_id": record.get("id"),
            "start_address": self._field(values, "start_address"),
            "end_address": self._field(values, "end_address"),
        }
        return CalendarEvent(
            id=str(record.get("id")),
            start=start,
            end=end,
            title=_stringify(title) or "Inspection",
            location=_stringify(location),
            description=_stringify(description),
            source=self.source_name,
            vehicle=_stringify(self._field(values, "vehicle")),
            trip_type=_stringify(self._field(values, "type")),
            metadata={key: value for key, value in metadata.items() if value},
        )

    def _field(self, values: dict[str, Any], logical_name: str) -> Any:
        field_name = self.fields.get(logical_name)
        if not field_name:
            return None
        return values.get(field_name)


def _stringify(value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, list):
        text = ", ".join(_stringify(item) or "" for item in value)
    elif isinstance(value, dict):
        text = value.get("name") or value.get("text") or value.get("email") or str(value)
    else:
        text = str(value)
    text = text.strip()
    return text or None
