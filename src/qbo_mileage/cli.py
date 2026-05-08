from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

from .config import ConfigError, load_config
from .pipeline import GenerateOptions, generate
from .validate import has_errors, validate_config


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "generate":
            return _generate(args)
        if args.command == "validate":
            return _validate(args)
        if args.command == "init":
            return _init(args)
        parser.print_help()
        return 2
    except (ConfigError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="qbo-mileage")
    subparsers = parser.add_subparsers(dest="command")

    generate_parser = subparsers.add_parser("generate", help="Generate QBO mileage CSV for a month")
    generate_parser.add_argument("--config", required=True, help="Path to config.json")
    generate_parser.add_argument("--env-file", default=None, help="Optional .env path")
    generate_parser.add_argument("--month", required=True, help="Month in YYYY-MM format")
    generate_parser.add_argument("--dry-run", action="store_true", help="Do not write files or send email")
    generate_parser.add_argument("--skip-distance", action="store_true", help="Do not call distance engine")
    generate_parser.add_argument("--skip-email", action="store_true", help="Do not send email")
    generate_parser.add_argument("--json", action="store_true", help="Print machine-readable summary")

    validate_parser = subparsers.add_parser("validate", help="Validate config without fetching data")
    validate_parser.add_argument("--config", required=True, help="Path to config.json")
    validate_parser.add_argument("--env-file", default=None, help="Optional .env path")
    validate_parser.add_argument("--json", action="store_true", help="Print machine-readable validation result")

    init_parser = subparsers.add_parser("init", help="Write a starter config file")
    init_parser.add_argument("--target", default="config.json", help="Config path to create")
    init_parser.add_argument("--force", action="store_true", help="Overwrite target if it exists")
    return parser


def _generate(args: argparse.Namespace) -> int:
    config = load_config(args.config, args.env_file)
    result = generate(
        config,
        GenerateOptions(
            month=args.month,
            dry_run=args.dry_run,
            skip_distance=args.skip_distance,
            skip_email=args.skip_email,
        ),
    )
    if args.json:
        print(
            json.dumps(
                {
                    "month": result.month,
                    "events": len(result.events),
                    "legs": len(result.legs),
                    "warnings": [asdict(warning) for warning in result.warnings],
                    "total_miles": result.total_miles,
                    "total_deduction": result.total_deduction,
                    "csv_path": result.csv_path,
                    "report_path": result.report_path,
                },
                indent=2,
            )
        )
    else:
        print(f"Month: {result.month}")
        print(f"Events: {len(result.events)}")
        print(f"Legs: {len(result.legs)}")
        print(f"Total miles: {result.total_miles:.1f}")
        print(f"Total deduction: ${result.total_deduction:.2f}")
        print(f"Warnings: {len(result.warnings)}")
        if result.csv_path:
            print(f"CSV: {result.csv_path}")
        if result.report_path:
            print(f"Report: {result.report_path}")
        for warning in result.warnings:
            print(f"warning[{warning.code}]: {warning.message}", file=sys.stderr)
    return 0 if not any(w.code.endswith("failed") for w in result.warnings) else 1


def _validate(args: argparse.Namespace) -> int:
    config = load_config(args.config, args.env_file)
    issues = validate_config(config)
    if args.json:
        print(json.dumps({"issues": [asdict(issue) for issue in issues]}, indent=2))
    else:
        if not issues:
            print("Config OK")
        for issue in issues:
            print(f"{issue.severity}[{issue.code}]: {issue.message}")
    return 1 if has_errors(issues) else 0


def _init(args: argparse.Namespace) -> int:
    target = Path(args.target)
    if target.exists() and not args.force:
        raise ConfigError(f"{target} already exists; pass --force to overwrite")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(_starter_config(), indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {target}")
    return 0


def _starter_config() -> dict:
    return {
        "home_base": "123 Home St, Your City, ST 12345",
        "vehicle": "Tesla M3",
        "timezone": "America/New_York",
        "irs_rates": {"2026": 0.725},
        "chain_threshold_hours": 3,
        "assume_round_trip_if_alone": True,
        "reset_chain_on_day_boundary": True,
        "sources": [
            {
                "type": "airtable",
                "enabled": True,
                "name": "Inspections",
                "airtable": {
                    "api_key": "${AIRTABLE_PAT}",
                    "base_id": "${AIRTABLE_BASE_ID}",
                    "table_name": "${AIRTABLE_TABLE_NAME}",
                    "fields": {
                        "date": "Date",
                        "title": "Inspection",
                        "location": "Address",
                        "description": "Notes",
                        "vehicle": "Vehicle",
                        "type": "Type",
                        "start_address": "",
                        "end_address": "",
                    },
                },
            }
        ],
        "distance": {
            "engine": "google_routes",
            "google_maps_api_key": "${GOOGLE_MAPS_API_KEY}",
            "cache_path": "~/.qbo-mileage/distance-cache.json",
        },
        "output": {"directory": "quickbooks_mileage", "write_csv": True, "write_report": True},
        "email": {"enabled": False, "method": "smtp", "to": "", "from": "", "smtp": {}},
    }
