import json
import unittest
from pathlib import Path

from qbo_mileage.config import load_config
from qbo_mileage.pipeline import GenerateOptions, generate


def make_temp_dir(name):
    path = Path.cwd() / ".test-tmp" / name
    path.mkdir(parents=True, exist_ok=True)
    return path


class PipelineDistanceFailuresTest(unittest.TestCase):
    def test_failed_distance_legs_are_omitted_from_export(self):
        root = make_temp_dir("distance-failure")
        fixture_path = root / "events.json"
        fixture_path.write_text(
            json.dumps(
                [
                    {
                        "id": "a",
                        "start": "2026-05-04T09:00:00",
                        "end": "2026-05-04T10:00:00",
                        "title": "Inspection",
                        "location": "123 Main St",
                    }
                ]
            ),
            encoding="utf-8",
        )
        config_path = root / "config.json"
        config_path.write_text(
            json.dumps(
                {
                    "home_base": "Home",
                    "vehicle": "Tesla M3",
                    "timezone": "America/New_York",
                    "irs_rates": {"2026": 0.725},
                    "sources": [
                        {
                            "type": "fixture",
                            "enabled": True,
                            "name": "fixture",
                            "fixture": {"path": str(fixture_path)},
                        }
                    ],
                    "distance": {
                        "engine": "google_routes",
                        "google_maps_api_key": "",
                        "cache_path": str(root / "cache.json"),
                    },
                    "output": {"directory": str(root / "out")},
                }
            ),
            encoding="utf-8",
        )

        result = generate(load_config(config_path), GenerateOptions(month="2026-05"))

        self.assertEqual([], result.legs)
        self.assertEqual({"distance_failed"}, {warning.code for warning in result.warnings})
        csv_text = Path(result.csv_path).read_text(encoding="utf-8")
        self.assertEqual(1, len(csv_text.strip().splitlines()))
        self.assertIn("Rows with failed distance calculations were omitted", Path(result.report_path).read_text())


if __name__ == "__main__":
    unittest.main()
