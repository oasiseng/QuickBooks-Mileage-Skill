from __future__ import annotations

import math
import re
from dataclasses import dataclass
from typing import Protocol

from .cache import DistanceCache
from .config import DistanceConfig
from .http import request_json

METERS_PER_MILE = 1609.344
_LAT_LNG = re.compile(r"^\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*$")


class DistanceEngine(Protocol):
    name: str

    def miles(self, start_address: str, end_address: str) -> float:
        ...


@dataclass
class StaticDistanceEngine:
    static_miles: float = 1.0
    name: str = "static"

    def miles(self, start_address: str, end_address: str) -> float:
        return float(self.static_miles)


@dataclass
class GoogleRoutesDistanceEngine:
    api_key: str
    name: str = "google_routes"

    def miles(self, start_address: str, end_address: str) -> float:
        if not self.api_key:
            raise ValueError("Google Maps API key is required for google_routes distance engine")

        payload = request_json(
            "POST",
            "https://routes.googleapis.com/directions/v2:computeRoutes",
            headers={
                "X-Goog-Api-Key": self.api_key,
                "X-Goog-FieldMask": "routes.distanceMeters",
            },
            body={
                "origin": {"address": start_address},
                "destination": {"address": end_address},
                "travelMode": "DRIVE",
                "routingPreference": "TRAFFIC_UNAWARE",
                "computeAlternativeRoutes": False,
                "units": "IMPERIAL",
            },
            timeout=60,
        )
        routes = payload.get("routes", [])
        if not routes:
            raise ValueError(f"No route returned for {start_address!r} -> {end_address!r}")
        meters = routes[0].get("distanceMeters")
        if meters is None:
            raise ValueError(f"Route response did not include distanceMeters for {start_address!r}")
        return float(meters) / METERS_PER_MILE


@dataclass
class OsrmDistanceEngine:
    base_url: str = "https://router.project-osrm.org"
    name: str = "osrm"

    def miles(self, start_address: str, end_address: str) -> float:
        start = self._parse_lat_lng(start_address)
        end = self._parse_lat_lng(end_address)
        if not start or not end:
            raise ValueError("OSRM fallback requires coordinates formatted as 'lat,lng'")
        start_lon_lat = f"{start[1]},{start[0]}"
        end_lon_lat = f"{end[1]},{end[0]}"
        payload = request_json(
            "GET",
            f"{self.base_url.rstrip('/')}/route/v1/driving/{start_lon_lat};{end_lon_lat}",
            params={"overview": "false"},
            timeout=60,
        )
        routes = payload.get("routes", [])
        if not routes:
            raise ValueError("OSRM returned no route")
        return float(routes[0]["distance"]) / METERS_PER_MILE

    @staticmethod
    def _parse_lat_lng(value: str) -> tuple[float, float] | None:
        match = _LAT_LNG.match(value or "")
        if not match:
            return None
        lat = float(match.group(1))
        lng = float(match.group(2))
        if not (math.isfinite(lat) and math.isfinite(lng)):
            return None
        return lat, lng


class CachedDistanceEngine:
    def __init__(self, engine: DistanceEngine, cache: DistanceCache, round_digits: int = 1) -> None:
        self.engine = engine
        self.cache = cache
        self.round_digits = round_digits
        self.name = engine.name

    def miles(self, start_address: str, end_address: str) -> float:
        cached = self.cache.get(self.engine.name, start_address, end_address)
        if cached is not None:
            return round(cached, self.round_digits)
        miles = self.engine.miles(start_address, end_address)
        self.cache.set(self.engine.name, start_address, end_address, miles)
        return round(miles, self.round_digits)


def build_distance_engine(config: DistanceConfig) -> tuple[CachedDistanceEngine, DistanceCache]:
    engine_name = config.engine.lower().strip()
    if engine_name == "google_routes":
        engine: DistanceEngine = GoogleRoutesDistanceEngine(config.google_maps_api_key)
    elif engine_name == "osrm":
        engine = OsrmDistanceEngine()
    elif engine_name == "static":
        engine = StaticDistanceEngine(config.static_miles)
    else:
        raise ValueError(f"Unsupported distance engine: {config.engine}")

    cache = DistanceCache(config.cache_path)
    return CachedDistanceEngine(engine, cache, config.round_distance_digits), cache
