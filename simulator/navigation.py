"""Route geometry and vessel movement."""

import math
import bisect


EARTH_RADIUS = 6371000.0
KNOT = 0.514444


class Route:
    """Closed route with smoothed corners."""

    def __init__(self, points, smoothing=5):

        self.original_points = [
            tuple(point) for point in points
        ]

        points = list(self.original_points)

        if len(set(points)) < 3:
            raise ValueError(
                "Route requires three distinct points"
            )

        # Chaikin corner smoothing.
        for _ in range(smoothing):

            rounded = []

            for a, b in zip(
                points,
                points[1:] + points[:1]
            ):
                for factor in (0.25, 0.75):

                    rounded.append(
                        tuple(
                            x + (y - x) * factor
                            for x, y in zip(a, b)
                        )
                    )

            points = rounded

        self.points = points
        self.lengths = [0.0]

        for a, b in zip(
            points,
            points[1:] + points[:1]
        ):

            north = (
                math.radians(b[0] - a[0])
                * EARTH_RADIUS
            )

            east = (
                math.radians(b[1] - a[1])
                * EARTH_RADIUS
                * math.cos(math.radians(a[0]))
            )

            length = math.hypot(north, east)

            self.lengths.append(
                self.lengths[-1] + length
            )

        self.total = self.lengths[-1]

        if self.total <= 0:
            raise ValueError("Invalid route length")

    def position(self, distance):
        """Return latitude and longitude at distance in meters."""

        distance %= self.total

        index = (
            bisect.bisect_right(
                self.lengths, distance
            ) - 1
        )

        a = self.points[index]

        b = self.points[
            (index + 1) % len(self.points)
        ]

        segment = (
            self.lengths[index + 1]
            - self.lengths[index]
        )

        factor = (
            distance - self.lengths[index]
        ) / segment

        return tuple(
            x + (y - x) * factor
            for x, y in zip(a, b)
        )

    def course(self, distance, direction=1):
        """Return course in degrees."""

        a = self.position(
            distance - 3 * direction
        )

        b = self.position(
            distance + 3 * direction
        )

        east = (
            (b[1] - a[1])
            * math.cos(math.radians(a[0]))
        )

        north = b[0] - a[0]

        return math.degrees(
            math.atan2(east, north)
        ) % 360

    def turn(self, distance, direction=1):
        """Estimate upcoming course change."""

        a = self.course(
            distance - 8 * direction,
            direction
        )

        b = self.course(
            distance + 8 * direction,
            direction
        )

        return (b - a + 180) % 360 - 180


def create_ships(route, definitions):
    """Create AIS vessels from configuration."""

    definitions = [
        ship for ship in definitions
        if ship["enabled"]
    ]

    ships = []
    points = route.original_points

    center = tuple(
        sum(point[j] for point in points)
        / len(points)
        for j in (0, 1)
    )

    for index, definition in enumerate(definitions):

        # Separate, slightly smaller circular tracks.
        factor = max(
            0.20,
            0.95 - index * 0.06
        )

        track = Route([
            tuple(
                c + (v - c) * factor
                for c, v in zip(center, point)
            )
            for point in points
        ])

        distance = (
            track.total
            * (index + 1)
            / (len(definitions) + 1)
        )

        direction = definition["route_direction"]

        lat, lon = track.position(distance)

        ship = dict(definition)

        ship.update({
            "lat": lat,
            "lon": lon,
            "course": track.course(
                distance, direction
            ),
            "track": track,
            "distance": distance,
            "direction": direction
        })

        ships.append(ship)

    return ships


def update_ships(ships, dt):
    """Advance AIS vessels by simulated seconds."""

    for ship in ships:

        track = ship["track"]
        direction = ship["direction"]

        ship["distance"] = (
            ship["distance"]
            + direction
            * ship["speed"]
            * KNOT
            * dt
        ) % track.total

        ship["lat"], ship["lon"] = (
            track.position(ship["distance"])
        )

        ship["course"] = track.course(
            ship["distance"],
            direction
        )
