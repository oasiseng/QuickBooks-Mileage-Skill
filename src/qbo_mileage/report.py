from __future__ import annotations

from pathlib import Path

from .csv_writer import leg_to_row
from .models import CalendarEvent, RunResult


def render_report(result: RunResult) -> str:
    lines: list[str] = []
    lines.append(f"# Mileage Run Report: {result.month}")
    lines.append("")
    lines.append(f"- Events seen: {len(result.events)}")
    lines.append(f"- Legs generated: {len(result.legs)}")
    lines.append(f"- Total miles: {result.total_miles:.1f}")
    lines.append(f"- Total deduction: ${result.total_deduction:.2f}")
    lines.append(f"- Warnings: {len(result.warnings)}")
    lines.append("")

    lines.append("## Generated Legs")
    lines.append("")
    if result.legs:
        lines.append("| Date | Type | Purpose | Vehicle | Start | End | Miles | Deduction |")
        lines.append("|---|---|---|---|---|---|---:|---:|")
        for leg in result.legs:
            row = leg_to_row(leg)
            lines.append(
                "| "
                + " | ".join(
                    [
                        row["Date"],
                        row["Type"],
                        _escape(row["Trip Purpose"]),
                        _escape(row["Vehicle"]),
                        _escape(row["Start Address"]),
                        _escape(row["End Address"]),
                        row["Distance"],
                        row["Deduction"],
                    ]
                )
                + " |"
            )
    else:
        lines.append("No legs generated.")
    lines.append("")

    lines.append("## Warnings")
    lines.append("")
    if result.warnings:
        for warning in result.warnings:
            scope = f" ({warning.source}:{warning.event_id})" if warning.event_id else ""
            lines.append(f"- `{warning.code}`{scope}: {warning.message}")
        if any(warning.code == "distance_failed" for warning in result.warnings):
            lines.append("")
            lines.append("Rows with failed distance calculations were omitted from the generated CSV.")
    else:
        lines.append("No warnings.")
    lines.append("")

    lines.append("## Events Seen")
    lines.append("")
    if result.events:
        for event in result.events:
            lines.append(_event_line(event))
    else:
        lines.append("No source events found.")
    lines.append("")

    lines.append("## QuickBooks Upload")
    lines.append("")
    lines.append("1. Sign in to QuickBooks Online.")
    lines.append("2. Go to Mileage, then choose the import option available in your account.")
    lines.append("3. Upload the generated CSV.")
    lines.append("4. Review the preview and confirm column mappings if prompted.")
    lines.append("5. Import only after the preview matches this report.")
    lines.append("")
    return "\n".join(lines)


def write_report(path: str | Path, result: RunResult) -> Path:
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(render_report(result), encoding="utf-8")
    return output_path


def _event_line(event: CalendarEvent) -> str:
    location = event.location or "NO LOCATION"
    return f"- {event.start.isoformat()} `{event.source}:{event.id}` {event.title} - {location}"


def _escape(value: str) -> str:
    return value.replace("|", "\\|").replace("\n", " ")
