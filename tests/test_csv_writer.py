import io
import csv
import unittest
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from qbo_mileage.csv_writer import QBO_COLUMNS, write_qbo_csv
from qbo_mileage.models import TripLeg


def make_temp_dir(name):
    path = Path.cwd() / ".test-tmp" / name
    path.mkdir(parents=True, exist_ok=True)
    return path


class CsvWriterTest(unittest.TestCase):
    def test_writes_qbo_schema_and_formats_values(self):
        leg = TripLeg(
            date=datetime(2026, 5, 4, 9, 0, tzinfo=ZoneInfo("America/New_York")),
            trip_type="BUSINESS",
            purpose="Inspection",
            vehicle="Tesla M3",
            start_address="Home",
            end_address="Site",
            source_event_id="1",
            source="test",
            distance_miles=8.44,
            deduction=6.119,
        )
        path = make_temp_dir("csv") / "mileage.csv"
        write_qbo_csv(path, [leg])
        text = path.read_text(encoding="utf-8")

        reader = csv.DictReader(io.StringIO(text))
        rows = list(reader)
        self.assertEqual(QBO_COLUMNS, reader.fieldnames)
        self.assertEqual("5/4/2026", rows[0]["Date"])
        self.assertEqual("8.4", rows[0]["Distance"])
        self.assertEqual("6.12", rows[0]["Deduction"])
        self.assertEqual("Manual", rows[0]["Logging Method"])

    def test_unresolved_distance_is_blank_not_zero(self):
        leg = TripLeg(
            date=datetime(2026, 5, 4, 9, 0, tzinfo=ZoneInfo("America/New_York")),
            trip_type="BUSINESS",
            purpose="Inspection",
            vehicle="Tesla M3",
            start_address="Home",
            end_address="Site",
            source_event_id="1",
            source="test",
        )
        row_path = make_temp_dir("csv") / "unresolved.csv"
        write_qbo_csv(row_path, [leg])
        rows = list(csv.DictReader(io.StringIO(row_path.read_text(encoding="utf-8"))))

        self.assertEqual("", rows[0]["Distance"])
        self.assertEqual("", rows[0]["Deduction"])


if __name__ == "__main__":
    unittest.main()
