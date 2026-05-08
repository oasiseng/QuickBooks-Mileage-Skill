import unittest

from qbo_mileage.dates import parse_datetime, windows_timezone_for


class DatesTest(unittest.TestCase):
    def test_windows_timezone_names_parse(self):
        parsed = parse_datetime("2026-05-04T09:00:00", "Eastern Standard Time")
        self.assertEqual("America/New_York", parsed.tzinfo.key)

    def test_iana_to_windows_for_graph_prefer_header(self):
        self.assertEqual("Eastern Standard Time", windows_timezone_for("America/New_York"))


if __name__ == "__main__":
    unittest.main()
