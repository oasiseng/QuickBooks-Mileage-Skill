from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


_ENV_PATTERN = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}")


@dataclass(frozen=True)
class OutputConfig:
    directory: str = "quickbooks_mileage"
    write_csv: bool = True
    write_report: bool = True


@dataclass(frozen=True)
class DistanceConfig:
    engine: str = "google_routes"
    google_maps_api_key: str = ""
    cache_path: str = "~/.qbo-mileage/distance-cache.json"
    round_distance_digits: int = 1
    static_miles: float = 1.0


@dataclass(frozen=True)
class EmailConfig:
    enabled: bool = False
    method: str = "smtp"
    to: str = ""
    from_address: str = ""
    smtp: dict[str, Any] = field(default_factory=dict)
    graph: dict[str, Any] = field(default_factory=dict)
    gmail: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class MileageConfig:
    path: Path
    home_base: str
    vehicle: str
    timezone: str = "America/New_York"
    irs_rates: dict[str, float] = field(default_factory=dict)
    chain_threshold_hours: float = 3
    assume_round_trip_if_alone: bool = True
    reset_chain_on_day_boundary: bool = True
    sources: list[dict[str, Any]] = field(default_factory=list)
    output: OutputConfig = field(default_factory=OutputConfig)
    distance: DistanceConfig = field(default_factory=DistanceConfig)
    email: EmailConfig = field(default_factory=EmailConfig)

    def rate_for_year(self, year: int) -> float:
        key = str(year)
        if key not in self.irs_rates:
            raise ConfigError(f"Missing IRS mileage rate for {key}")
        return float(self.irs_rates[key])


class ConfigError(ValueError):
    pass


def load_dotenv(path: str | Path) -> None:
    env_path = Path(path)
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


def _expand_env(value: Any) -> Any:
    if isinstance(value, str):
        def replace(match: re.Match[str]) -> str:
            return os.environ.get(match.group(1), "")

        return _ENV_PATTERN.sub(replace, value)
    if isinstance(value, list):
        return [_expand_env(item) for item in value]
    if isinstance(value, dict):
        return {key: _expand_env(item) for key, item in value.items()}
    return value


def load_config(path: str | Path, env_file: str | Path | None = None) -> MileageConfig:
    config_path = Path(path)
    if env_file:
        load_dotenv(env_file)
    else:
        load_dotenv(config_path.with_name(".env"))

    if not config_path.exists():
        raise ConfigError(f"Config file not found: {config_path}")

    data = _expand_env(json.loads(config_path.read_text(encoding="utf-8")))

    try:
        home_base = data["home_base"].strip()
        vehicle = data["vehicle"].strip()
    except KeyError as exc:
        raise ConfigError(f"Missing required config key: {exc.args[0]}") from exc

    if not home_base:
        raise ConfigError("home_base cannot be empty")
    if not vehicle:
        raise ConfigError("vehicle cannot be empty")

    output_data = data.get("output", {})
    distance_data = data.get("distance", {})
    email_data = data.get("email", {})

    return MileageConfig(
        path=config_path,
        home_base=home_base,
        vehicle=vehicle,
        timezone=data.get("timezone", "America/New_York"),
        irs_rates={str(k): float(v) for k, v in data.get("irs_rates", {}).items()},
        chain_threshold_hours=float(data.get("chain_threshold_hours", 3)),
        assume_round_trip_if_alone=bool(data.get("assume_round_trip_if_alone", True)),
        reset_chain_on_day_boundary=bool(data.get("reset_chain_on_day_boundary", True)),
        sources=list(data.get("sources", [])),
        output=OutputConfig(
            directory=output_data.get("directory", "quickbooks_mileage"),
            write_csv=bool(output_data.get("write_csv", True)),
            write_report=bool(output_data.get("write_report", True)),
        ),
        distance=DistanceConfig(
            engine=distance_data.get("engine", "google_routes"),
            google_maps_api_key=distance_data.get("google_maps_api_key", ""),
            cache_path=distance_data.get("cache_path", "~/.qbo-mileage/distance-cache.json"),
            round_distance_digits=int(distance_data.get("round_distance_digits", 1)),
            static_miles=float(distance_data.get("static_miles", 1.0)),
        ),
        email=EmailConfig(
            enabled=bool(email_data.get("enabled", False)),
            method=email_data.get("method", "smtp"),
            to=email_data.get("to", ""),
            from_address=email_data.get("from", email_data.get("from_address", "")),
            smtp=dict(email_data.get("smtp", {})),
            graph=dict(email_data.get("graph", {})),
            gmail=dict(email_data.get("gmail", {})),
        ),
    )
