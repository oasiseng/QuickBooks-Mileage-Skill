from __future__ import annotations

from datetime import datetime
from typing import Any

from qbo_mileage.dates import default_end, parse_datetime, windows_timezone_for
from qbo_mileage.http import request_json
from qbo_mileage.models import CalendarEvent
from qbo_mileage.oauth import microsoft_access_token


class OutlookAdapter:
    def __init__(self, source_name: str, settings: dict[str, Any], timezone: str) -> None:
        self.source_name = source_name
        self.settings = settings
        self.timezone = timezone
        self.graph_timezone = str(settings.get("graph_timezone") or windows_timezone_for(timezone))

    def fetch_events(self, start: datetime, end: datetime) -> list[CalendarEvent]:
        token = self._access_token()
        calendar_id = self.settings.get("calendar_id")
        if not calendar_id and self.settings.get("calendar_name"):
            calendar_id = self._find_calendar_id(token, str(self.settings["calendar_name"]))
        path = "/me/calendar/calendarView" if not calendar_id else f"/me/calendars/{calendar_id}/calendarView"
        return self._fetch_view(token, path, start, end)

    def _fetch_view(
        self, token: str, path: str, start: datetime, end: datetime
    ) -> list[CalendarEvent]:
        url = f"https://graph.microsoft.com/v1.0{path}"
        events: list[CalendarEvent] = []
        while url:
            payload = request_json(
                "GET",
                url,
                headers={
                    "Authorization": f"Bearer {token}",
                    "Prefer": f'outlook.timezone="{self.graph_timezone}"',
                },
                params={
                    "startDateTime": start.isoformat(),
                    "endDateTime": end.isoformat(),
                    "$top": 100,
                }
                if "?" not in url
                else None,
            )
            for item in payload.get("value", []):
                if item.get("isCancelled"):
                    continue
                events.append(self._item_to_event(item))
            url = payload.get("@odata.nextLink")
        return events

    def _find_calendar_id(self, token: str, calendar_name: str) -> str:
        payload = request_json(
            "GET",
            "https://graph.microsoft.com/v1.0/me/calendars",
            headers={"Authorization": f"Bearer {token}"},
        )
        for calendar in payload.get("value", []):
            if str(calendar.get("name", "")).lower() == calendar_name.lower():
                return str(calendar["id"])
        raise ValueError(f"Outlook calendar not found: {calendar_name}")

    def _item_to_event(self, item: dict[str, Any]) -> CalendarEvent:
        start = self._parse_graph_datetime(item.get("start"))
        end_data = item.get("end")
        end = self._parse_graph_datetime(end_data) if end_data else default_end(start)
        categories = item.get("categories") or []
        metadata = {"categories": categories, "web_link": item.get("webLink")}
        trip_type = "PERSONAL" if any(str(cat).lower() == "personal" for cat in categories) else None
        return CalendarEvent(
            id=str(item.get("id")),
            start=start,
            end=end,
            title=str(item.get("subject") or "Untitled"),
            location=_location(item.get("location")),
            description=_body_preview(item),
            source=self.source_name,
            trip_type=trip_type,
            metadata=metadata,
        )

    def _parse_graph_datetime(self, value: dict[str, Any] | None) -> datetime:
        if not value:
            raise ValueError("Microsoft Graph event is missing dateTime")
        return parse_datetime(value.get("dateTime"), value.get("timeZone") or self.timezone)

    def _access_token(self) -> str:
        if self.settings.get("access_token"):
            return str(self.settings["access_token"])
        return microsoft_access_token(
            str(self.settings.get("client_id", "")),
            str(self.settings.get("refresh_token", "")),
            tenant_id=str(self.settings.get("tenant_id", "consumers")),
            client_secret=self.settings.get("client_secret"),
            scope=str(self.settings.get("scope", "offline_access Calendars.Read Mail.Send")),
        )


def _location(value: Any) -> str | None:
    if not value:
        return None
    if isinstance(value, dict):
        text = value.get("displayName") or value.get("address", {}).get("street") or ""
    else:
        text = str(value)
    text = text.strip()
    return text or None


def _body_preview(item: dict[str, Any]) -> str | None:
    if item.get("bodyPreview"):
        return str(item["bodyPreview"])
    body = item.get("body")
    if isinstance(body, dict) and body.get("content"):
        return str(body["content"])
    return None
