import json
import unittest
from pathlib import Path

from qbo_mileage.config import load_config
from qbo_mileage.validate import has_errors, validate_config


def make_temp_dir(name):
    path = Path.cwd() / ".test-tmp" / name
    path.mkdir(parents=True, exist_ok=True)
    return path


class ValidateTest(unittest.TestCase):
    def test_validation_reports_missing_airtable_settings(self):
        root = make_temp_dir("validate")
        config_path = root / "config.json"
        config_path.write_text(
            json.dumps(
                {
                    "home_base": "Home",
                    "vehicle": "Tesla",
                    "irs_rates": {"2026": 0.725},
                    "sources": [{"type": "airtable", "airtable": {"fields": {}}}],
                    "distance": {"engine": "static"},
                }
            ),
            encoding="utf-8",
        )

        issues = validate_config(load_config(config_path))

        self.assertTrue(has_errors(issues))
        self.assertIn("missing_airtable_api_key", {issue.code for issue in issues})
        self.assertIn("missing_airtable_field_location", {issue.code for issue in issues})


if __name__ == "__main__":
    unittest.main()
