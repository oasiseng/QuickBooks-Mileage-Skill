from __future__ import annotations

from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

WINDOWS_TO_IANA = {
    "Eastern Standard Time": "America/New_York",
    "Central Standard Time": "America/Chicago",
    "Mountain Standard Time": "America/Denver",
    "Pacific Standard Time": "America/Los_Angeles",
    "Alaskan Standard Time": "America/Anchorage",
    "Hawaiian Standard Time": "Pacific/Honolulu",
    "UTC": "UTC",
}

IANA_TO_WINDOWS = {value: key for key, value in WINDOWS_TO_IANA.items()}


def month_bounds(month: str, tz_name: str) -> tuple[datetime, datetime]:
    year_text, month_text = month.split("-", 1)
    year = int(year_text)
    month_num = int(month_text)
    tz = zoneinfo_for(tz_name)
    start = datetime(year, month_num, 1, tzinfo=tz)
    if month_num == 12:
        end = datetime(year + 1, 1, 1, tzinfo=tz)
    else:
        end = datetime(year, month_num + 1, 1, tzinfo=tz)
    return start, end


def parse_datetime(value: object, tz_name: str, default_time: time = time(9, 0)) -> datetime:
    if value is None:
        raise ValueError("datetime value is missing")
    if isinstance(value, datetime):
        dt = value
    elif isinstance(value, date):
        dt = datetime.combine(value, default_time)
    else:
        text = str(value).strip()
        if not text:
            raise ValueError("datetime value is empty")
        if text.endswith("Z"):
            text = text[:-1] + "+00:00"
        try:
            dt = datetime.fromisoformat(text)
        except ValueError:
            parsed_date = date.fromisoformat(text)
            dt = datetime.combine(parsed_date, default_time)

    tz = zoneinfo_for(tz_name)
    if dt.tzinfo is None:
        return dt.replace(tzinfo=tz)
    return dt.astimezone(tz)


def format_qbo_date(dt: datetime) -> str:
    return f"{dt.month}/{dt.day}/{dt.year}"


def iso_utc(dt: datetime) -> str:
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def default_end(start: datetime, minutes: int = 60) -> datetime:
    return start + timedelta(minutes=minutes)


def zoneinfo_for(tz_name: str) -> ZoneInfo:
    return ZoneInfo(WINDOWS_TO_IANA.get(tz_name, tz_name))


def windows_timezone_for(tz_name: str) -> str:
    return IANA_TO_WINDOWS.get(tz_name, tz_name)
