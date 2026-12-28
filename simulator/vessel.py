"""AIS vessel configuration and validation."""

import math


def validate_vessel(ship):
    """Validate a configured AIS vessel."""

    def integer(key, minimum, maximum):

        value = ship[key]

        if (
            type(value) is not int
            or not minimum <= value <= maximum
        ):
            raise ValueError(
                f"Invalid vessel parameter: {key}"
            )

    def number(key, minimum, maximum):

        value = ship[key]

        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
            or not minimum <= value <= maximum
        ):
            raise ValueError(
                f"Invalid vessel parameter: {key}"
            )

    def string(key, maximum):

        value = ship[key]

        if (
            not isinstance(value, str)
            or len(value) > maximum
        ):
            raise ValueError(
                f"Invalid vessel parameter: {key}"
            )

    if type(ship["enabled"]) is not bool:
        raise ValueError("Invalid enabled flag")

    integer("mmsi", 100000000, 999999999)
    integer("imo", 0, 9999999)
    integer("type", 0, 99)
    integer("navigation_status", 0, 15)

    string("name", 20)
    string("callsign", 7)
    string("destination", 20)

    if not ship["name"].strip():
        raise ValueError("Vessel name is empty")

    integer("length", 1, 1022)
    integer("width", 1, 126)

    integer(
        "gps_offset_stern",
        0,
        min(511, ship["length"])
    )

    integer(
        "gps_offset_port",
        0,
        min(63, ship["width"])
    )

    number("draught", 0, 25.5)
    number("speed", 0, 102.2)

    if (
        type(ship["route_direction"]) is not int
        or ship["route_direction"] not in (-1, 1)
    ):
        raise ValueError("Invalid route direction")

    if ship["ais_class"] != "A":
        raise ValueError(
            "Only AIS Class A is currently supported"
        )

    dimensions(ship)

    eta = ship["eta"]

    if eta is not None:

        if not isinstance(eta, dict):
            raise ValueError("Invalid ETA")

        for key, low, high in (
            ("month", 1, 12),
            ("day", 1, 31),
            ("hour", 0, 23),
            ("minute", 0, 59)
        ):

            value = eta.get(key)

            if (
                type(value) is not int
                or not low <= value <= high
            ):
                raise ValueError(
                    f"Invalid ETA: {key}"
                )

    return ship


def dimensions(ship):
    """Return AIS antenna reference dimensions."""

    a = ship["length"] - ship["gps_offset_stern"]
    b = ship["gps_offset_stern"]

    c = ship["gps_offset_port"]
    d = ship["width"] - c

    if not (
        0 <= a <= 511
        and 0 <= b <= 511
        and 0 <= c <= 63
        and 0 <= d <= 63
    ):
        raise ValueError("Invalid AIS dimensions")

    return a, b, c, d


def validate_fleet(ships):
    """Validate all vessels and unique MMSIs."""

    if not isinstance(ships, list):
        raise ValueError("AIS ships must be a list")

    seen = set()

    for ship in ships:

        validate_vessel(ship)

        mmsi = ship["mmsi"]

        if mmsi in seen:
            raise ValueError(
                f"Duplicate MMSI: {mmsi}"
            )

        seen.add(mmsi)

    return ships
