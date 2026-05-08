from __future__ import annotations

from dataclasses import dataclass

from .config import MileageConfig


@dataclass(frozen=True)
class ValidationIssue:
    severity: str
    code: str
    message: str


def validate_config(config: MileageConfig) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []

    if not config.sources or not any(source.get("enabled", True) for source in config.sources):
        issues.append(ValidationIssue("error", "no_sources", "At least one enabled source is required."))

    if not config.irs_rates:
        issues.append(ValidationIssue("error", "missing_irs_rates", "At least one IRS mileage rate is required."))

    engine = config.distance.engine.lower().strip()
    if engine == "google_routes" and not config.distance.google_maps_api_key:
        issues.append(
            ValidationIssue(
                "error",
                "missing_google_maps_key",
                "distance.google_maps_api_key is required for the google_routes engine.",
            )
        )
    elif engine == "osrm":
        issues.append(
            ValidationIssue(
                "warning",
                "osrm_requires_coordinates",
                "OSRM mode requires start and end addresses formatted as 'lat,lng'.",
            )
        )
    elif engine not in {"google_routes", "osrm", "static"}:
        issues.append(ValidationIssue("error", "bad_distance_engine", f"Unsupported distance engine: {engine}"))

    for index, source in enumerate(config.sources):
        if not source.get("enabled", True):
            continue
        source_type = str(source.get("type", "")).lower().strip()
        prefix = f"sources[{index}]"
        if source_type == "airtable":
            issues.extend(_validate_airtable(prefix, source.get("airtable", {})))
        elif source_type == "google":
            issues.extend(_validate_google(prefix, source.get("google", {})))
        elif source_type == "outlook":
            issues.extend(_validate_outlook(prefix, source.get("outlook", {})))
        elif source_type == "fixture":
            if not source.get("fixture", {}).get("path"):
                issues.append(ValidationIssue("error", "missing_fixture_path", f"{prefix}.fixture.path is required."))
        else:
            issues.append(ValidationIssue("error", "bad_source_type", f"{prefix}.type is unsupported: {source_type}"))

    if config.email.enabled:
        if not config.email.to:
            issues.append(ValidationIssue("error", "missing_email_to", "email.to is required when email is enabled."))
        if config.email.method == "smtp" and not config.email.smtp.get("host"):
            issues.append(ValidationIssue("error", "missing_smtp_host", "email.smtp.host is required."))

    return issues


def has_errors(issues: list[ValidationIssue]) -> bool:
    return any(issue.severity == "error" for issue in issues)


def _validate_airtable(prefix: str, settings: dict) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    for key in ("api_key", "base_id", "table_name"):
        if not settings.get(key):
            issues.append(ValidationIssue("error", f"missing_airtable_{key}", f"{prefix}.airtable.{key} is required."))
    fields = settings.get("fields", {})
    for key in ("date", "title", "location"):
        if not fields.get(key):
            issues.append(
                ValidationIssue("error", f"missing_airtable_field_{key}", f"{prefix}.airtable.fields.{key} is required.")
            )
    return issues


def _validate_google(prefix: str, settings: dict) -> list[ValidationIssue]:
    if settings.get("access_token"):
        return []
    missing = [key for key in ("client_id", "client_secret", "refresh_token") if not settings.get(key)]
    if not missing:
        return []
    return [
        ValidationIssue(
            "error",
            "missing_google_oauth",
            f"{prefix}.google needs access_token or client_id, client_secret, and refresh_token.",
        )
    ]


def _validate_outlook(prefix: str, settings: dict) -> list[ValidationIssue]:
    if settings.get("access_token"):
        return []
    missing = [key for key in ("client_id", "refresh_token") if not settings.get(key)]
    if not missing:
        return []
    return [
        ValidationIssue(
            "error",
            "missing_outlook_oauth",
            f"{prefix}.outlook needs access_token or client_id and refresh_token.",
        )
    ]
