import json
import unittest
from pathlib import Path

from qbo_mileage.config import load_config
from qbo_mileage.pipeline import GenerateOptions, generate


def make_temp_dir(name):
    path = Path.cwd() / ".test-tmp" / name
    path.mkdir(parents=True, exist_ok=True)
    return path


class PipelineFixtureTest(unittest.TestCase):
    def test_fixture_to_files_with_static_distance(self):
        root = make_temp_dir("pipeline")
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
                        "engine": "static",
                        "static_miles": 10,
                        "cache_path": str(root / "cache.json"),
                    },
                    "output": {"directory": str(root / "out")},
                }
            ),
            encoding="utf-8",
        )

        result = generate(load_config(config_path), GenerateOptions(month="2026-05"))

        self.assertEqual(1, len(result.events))
        self.assertEqual(2, len(result.legs))
        self.assertEqual(20.0, result.total_miles)
        self.assertEqual(14.5, result.total_deduction)
        self.assertTrue(Path(result.csv_path).exists())
        self.assertTrue(Path(result.report_path).exists())


if __name__ == "__main__":
    unittest.main()
