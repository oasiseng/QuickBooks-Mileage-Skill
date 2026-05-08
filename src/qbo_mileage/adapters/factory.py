from __future__ import annotations

from qbo_mileage.config import MileageConfig

from .airtable import AirtableAdapter
from .base import CalendarAdapter
from .fixture import FixtureAdapter
from .google_calendar import GoogleCalendarAdapter
from .outlook import OutlookAdapter


def build_adapters(config: MileageConfig) -> list[CalendarAdapter]:
    adapters: list[CalendarAdapter] = []
    for source in config.sources:
        if not source.get("enabled", True):
            continue
        source_type = str(source.get("type", "")).lower()
        name = str(source.get("name") or source_type)
        if source_type == "airtable":
            adapters.append(AirtableAdapter(name, source.get("airtable", {}), config.timezone))
        elif source_type == "google":
            adapters.append(GoogleCalendarAdapter(name, source.get("google", {}), config.timezone))
        elif source_type == "outlook":
            adapters.append(OutlookAdapter(name, source.get("outlook", {}), config.timezone))
        elif source_type == "fixture":
            fixture_settings = dict(source.get("fixture", {}))
            fixture_settings["base_dir"] = str(config.path.parent)
            adapters.append(FixtureAdapter(name, fixture_settings, config.timezone))
        else:
            raise ValueError(f"Unsupported source type: {source_type}")
    return adapters
