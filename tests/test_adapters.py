import unittest
from datetime import datetime
from unittest.mock import call, patch
from zoneinfo import ZoneInfo

from qbo_mileage.adapters.airtable import AirtableAdapter
from qbo_mileage.adapters.google_calendar import GoogleCalendarAdapter
from qbo_mileage.adapters.outlook import OutlookAdapter


TZ = ZoneInfo("America/New_York")
START = datetime(2026, 5, 1, tzinfo=TZ)
END = datetime(2026, 6, 1, tzinfo=TZ)


class AdapterTest(unittest.TestCase):
    @patch("qbo_mileage.adapters.airtable.request_json")
    def test_airtable_maps_configured_fields(self, request_json):
        request_json.return_value = {
            "records": [
                {
                    "id": "rec123",
                    "fields": {
                        "Date": "2026-05-04",
                        "Inspection": "Inspection: Main",
                        "Address": "123 Main St",
                        "Notes": "Gate code in notes",
                        "Vehicle": "Truck",
                        "Type": "Personal",
                        "Start Address": "Office",
                        "End Address": "Job Site",
                    },
                }
            ]
        }
        adapter = AirtableAdapter(
            "airtable",
            {
                "api_key": "pat_test",
                "base_id": "app_test",
                "table_name": "Inspections",
                "fields": {
                    "date": "Date",
                    "title": "Inspection",
                    "location": "Address",
                    "description": "Notes",
                    "vehicle": "Vehicle",
                    "type": "Type",
                    "start_address": "Start Address",
                    "end_address": "End Address",
                },
            },
            "America/New_York",
        )

        events = adapter.fetch_events(START, END)

        self.assertEqual(1, len(events))
        self.assertEqual("rec123", events[0].id)
        self.assertEqual("Inspection: Main", events[0].title)
        self.assertEqual("123 Main St", events[0].location)
        self.assertEqual("Gate code in notes", events[0].description)
        self.assertEqual("Truck", events[0].vehicle)
        self.assertEqual("Personal", events[0].trip_type)
        self.assertEqual("Office", events[0].metadata["start_address"])
        self.assertEqual("Job Site", events[0].metadata["end_address"])

    @patch("qbo_mileage.adapters.google_calendar.request_json")
    def test_google_calendar_paginates_and_skips_cancelled_events(self, request_json):
        request_json.side_effect = [
            {
                "items": [
                    {
                        "id": "evt1",
                        "summary": "Inspection",
                        "location": "123 Main St",
                        "description": "Notes",
                        "htmlLink": "https://calendar.test/evt1",
                        "start": {"dateTime": "2026-05-04T09:00:00-04:00"},
                        "end": {"dateTime": "2026-05-04T10:00:00-04:00"},
                    },
                    {
                        "id": "cancelled",
                        "status": "cancelled",
                        "start": {"dateTime": "2026-05-04T11:00:00-04:00"},
                    },
                ],
                "nextPageToken": "next",
            },
            {
                "items": [
                    {
                        "id": "evt2",
                        "summary": "Second inspection",
                        "location": "456 Oak Ave",
                        "start": {"date": "2026-05-05"},
                        "end": {"date": "2026-05-06"},
                    }
                ]
            },
        ]
        adapter = GoogleCalendarAdapter(
            "google",
            {"access_token": "token", "calendar_id": "mileage/log"},
            "America/New_York",
        )

        events = adapter.fetch_events(START, END)

        self.assertEqual(["evt1", "evt2"], [event.id for event in events])
        self.assertEqual("mileage/log", events[0].metadata["calendar_id"])
        self.assertEqual("123 Main St", events[0].location)
        first_url = request_json.call_args_list[0].args[1]
        self.assertIn("mileage%2Flog", first_url)
        self.assertEqual("next", request_json.call_args_list[1].kwargs["params"]["pageToken"])

    @patch("qbo_mileage.adapters.outlook.request_json")
    def test_outlook_resolves_calendar_name_and_maps_event(self, request_json):
        request_json.side_effect = [
            {"value": [{"id": "cal123", "name": "Mileage Log"}]},
            {
                "value": [
                    {
                        "id": "evt1",
                        "subject": "Inspection",
                        "start": {
                            "dateTime": "2026-05-04T09:00:00",
                            "timeZone": "Eastern Standard Time",
                        },
                        "end": {
                            "dateTime": "2026-05-04T10:00:00",
                            "timeZone": "Eastern Standard Time",
                        },
                        "location": {"displayName": "123 Main St"},
                        "bodyPreview": "Notes",
                        "categories": ["Personal"],
                        "webLink": "https://outlook.test/evt1",
                    },
                    {"id": "cancelled", "isCancelled": True},
                ]
            },
        ]
        adapter = OutlookAdapter(
            "outlook",
            {"access_token": "token", "calendar_name": "Mileage Log"},
            "America/New_York",
        )

        events = adapter.fetch_events(START, END)

        self.assertEqual(1, len(events))
        self.assertEqual("evt1", events[0].id)
        self.assertEqual("Inspection", events[0].title)
        self.assertEqual("123 Main St", events[0].location)
        self.assertEqual("Notes", events[0].description)
        self.assertEqual("PERSONAL", events[0].trip_type)
        self.assertEqual("America/New_York", events[0].start.tzinfo.key)
        request_json.assert_has_calls(
            [
                call(
                    "GET",
                    "https://graph.microsoft.com/v1.0/me/calendars",
                    headers={"Authorization": "Bearer token"},
                ),
                call(
                    "GET",
                    "https://graph.microsoft.com/v1.0/me/calendars/cal123/calendarView",
                    headers={
                        "Authorization": "Bearer token",
                        "Prefer": 'outlook.timezone="Eastern Standard Time"',
                    },
                    params={
                        "startDateTime": START.isoformat(),
                        "endDateTime": END.isoformat(),
                        "$top": 100,
                    },
                ),
            ]
        )


if __name__ == "__main__":
    unittest.main()
