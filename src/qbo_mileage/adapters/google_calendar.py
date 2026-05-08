from __future__ import annotations

from datetime import datetime
from typing import Any
import urllib.parse

from qbo_mileage.dates import default_end, iso_utc, parse_datetime
from qbo_mileage.http import request_json
from qbo_mileage.models import CalendarEvent
from qbo_mileage.oauth import google_access_token


class GoogleCalendarAdapter:
    def __init__(self, source_name: str, settings: dict[str, Any], timezone: str) -> None:
        self.source_name = source_name
        self.settings = settings
        self.timezone = timezone

    def fetch_events(self, start: datetime, end: datetime) -> list[CalendarEvent]:
        token = self._access_token()
        calendar_ids = self.settings.get("calendar_ids") or [self.settings.get("calendar_id", "primary")]
        events: list[CalendarEvent] = []
        for calendar_id in calendar_ids:
            events.extend(self._fetch_calendar(str(calendar_id), token, start, end))
        return events

    def _fetch_calendar(
        self, calendar_id: str, token: str, start: datetime, end: datetime
    ) -> list[CalendarEvent]:
        encoded_id = urllib.parse.quote(calendar_id, safe="")
        page_token = None
        events: list[CalendarEvent] = []
        while True:
            payload = request_json(
                "GET",
                f"https://www.googleapis.com/calendar/v3/calendars/{encoded_id}/events",
                headers={"Authorization": f"Bearer {token}"},
                params={
                    "timeMin": iso_utc(start),
                    "timeMax": iso_utc(end),
                    "singleEvents": "true",
                    "orderBy": "startTime",
                    "pageToken": page_token,
                },
            )
            for item in payload.get("items", []):
                if item.get("status") == "cancelled":
                    continue
                events.append(self._item_to_event(calendar_id, item))
            page_token = payload.get("nextPageToken")
            if not page_token:
                break
        return events

    def _item_to_event(self, calendar_id: str, item: dict[str, Any]) -> CalendarEvent:
        start_data = item.get("start", {})
        end_data = item.get("end", {})
        start = parse_datetime(start_data.get("dateTime") or start_data.get("date"), self.timezone)
        end_value = end_data.get("dateTime") or end_data.get("date")
        end = parse_datetime(end_value, self.timezone) if end_value else default_end(start)
        return CalendarEvent(
            id=str(item.get("id")),
            start=start,
            end=end,
            title=str(item.get("summary") or "Untitled"),
            location=_clean(item.get("location")),
            description=_clean(item.get("description")),
            source=self.source_name,
            metadata={"calendar_id": calendar_id, "html_link": item.get("htmlLink")},
        )

    def _access_token(self) -> str:
        if self.settings.get("access_token"):
            return str(self.settings["access_token"])
        return google_access_token(
            str(self.settings.get("client_id", "")),
            str(self.settings.get("client_secret", "")),
            str(self.settings.get("refresh_token", "")),
        )


def _clean(value: object) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None
