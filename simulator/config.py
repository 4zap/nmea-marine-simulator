"""Configuration management for Marine Simulator."""

from .vessel import validate_fleet

import copy
import json
import math
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG = PROJECT_ROOT / "config" / "default.json"


class ConfigError(ValueError):
    """Invalid simulator configuration."""


def read_json(path):
    """Read a JSON configuration file."""
    path = Path(path)

    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except (OSError, ValueError) as exc:
        raise ConfigError(f"{path}: {exc}") from exc

    if not isinstance(data, dict):
        raise ConfigError("Configuration must be a JSON object")

    return data


def merge_config(base, override):
    """Recursively merge configuration dictionaries."""
    result = copy.deepcopy(base)

    for key, value in override.items():
        if (
            key in result
            and isinstance(result[key], dict)
            and isinstance(value, dict)
        ):
            result[key] = merge_config(result[key], value)
        else:
            result[key] = copy.deepcopy(value)

    return result


def validate_number(name, value, minimum, maximum):
    """Validate a finite numeric value."""
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or not minimum <= value <= maximum
    ):
        raise ConfigError(
            f"{name} must be between {minimum} and {maximum}"
        )


def validate_port(name, value):
    """Validate a TCP or UDP port."""
    if type(value) is not int or not 1 <= value <= 65535:
        raise ConfigError(f"Invalid port: {name}")


def validate_config(config):
    """Validate essential simulator settings."""
    sim = config["simulation"]

    if sim["mode"] not in ("harbor", "cruise", "rough"):
        raise ConfigError("Invalid simulation mode")

    validate_number(
        "timescale", sim["timescale"], 0.01, 20.0
    )

    validate_number(
        "interval", sim["interval"], 0.01, 60.0
    )

    can = config["nmea2000"]

    if type(can["source_address"]) is not int:
        raise ConfigError("CAN source address must be an integer")

    if not 0 <= can["source_address"] <= 253:
        raise ConfigError("Invalid CAN source address")

    if type(can["allow_physical_can"]) is not bool:
        raise ConfigError("Invalid physical CAN permission")

    if can["enabled"]:
        if not can["allow_physical_can"]:
            if not can["interface"].startswith("vcan"):
                raise ConfigError(
                    "Physical CAN interfaces are disabled"
                )

    udp = config["nmea0183"]["udp"]

    validate_port("AIS UDP", udp["ais_port"])
    validate_port("Wind UDP", udp["wind_port"])
    validate_port("InfluxDB", config["influxdb"]["port"])
    validate_port("Web", config["web"]["port"])

    route = config["navigation"]["route"]

    if not isinstance(route, list) or len(route) < 3:
        raise ConfigError("Route requires at least three points")

    for point in route:
        if not isinstance(point, list) or len(point) != 2:
            raise ConfigError("Invalid route point")

        validate_number("Latitude", point[0], -90, 90)
        validate_number("Longitude", point[1], -180, 180)

    if len({tuple(point) for point in route}) < 3:
        raise ConfigError("Route requires three distinct points")

    try:
        validate_fleet(config["ais"]["ships"])
    except (ValueError, KeyError, TypeError) as exc:
        raise ConfigError(f"AIS: {exc}") from exc

    return config


def load_config(profile=None):
    """Load defaults and optionally merge a local profile."""
    config = read_json(DEFAULT_CONFIG)

    if profile is not None:
        config = merge_config(config, read_json(profile))

    return validate_config(config)
