"""Own vessel movement simulation."""

import math

from .navigation import KNOT


class OwnVessel:

    def __init__(self, route, config):

        self.route = route
        self.config = dict(config)

        self.distance = 0.0
        self.elapsed = 0.0

        self.lat, self.lon = route.position(0)

        self.heading = route.course(0)
        self.cog = self.heading

        self.sog = 0.0
        self.stw = 0.0

        self.roll = 0.0
        self.pitch = 0.0
        self.rudder = 0.0
        self.rot = 0.0

    def update(self, dt, mode):

        if not math.isfinite(dt) or dt < 0:
            raise ValueError("Invalid simulation timestep")

        if mode not in ("harbor", "cruise", "rough"):
            raise ValueError("Invalid simulation mode")

        self.elapsed += dt

        t = self.elapsed
        cfg = self.config

        previous_heading = self.heading

        if mode == "harbor":

            self.sog = 0.0
            self.stw = 0.0

            self.roll = 0.5 * math.sin(t / 2)
            self.pitch = 0.2 * math.sin(t / 3)

            self.rudder = 0.0
            self.rot = 0.0

        else:

            turn = self.route.turn(self.distance)

            cruise = cfg["cruise_speed"]
            minimum = cfg["minimum_turn_speed"]

            self.sog = (
                cruise
                - (cruise - minimum)
                * min(1.0, abs(turn) / 15)
            )

            self.distance = (
                self.distance
                + self.sog * KNOT * dt
            ) % self.route.total

            self.lat, self.lon = (
                self.route.position(self.distance)
            )

            self.heading = self.route.course(
                self.distance
            )

            self.cog = self.heading

            self.rot = (
                (self.heading - previous_heading + 180)
                % 360 - 180
            ) / max(dt, 0.001)

            self.stw = max(
                0.0,
                self.sog + 0.2 * math.sin(t / 15)
            )

            factor = (
                cfg["rough_sea_factor"]
                if mode == "rough"
                else 1.0
            )

            limit = cfg["maximum_rudder_angle"]

            self.rudder = max(
                -limit,
                min(limit, self.rot * 5)
            )

            self.roll = (
                factor
                * cfg["roll_amplitude"]
                * math.sin(t / 2.5)
                + max(-3, min(3, -self.rot))
            )

            self.pitch = (
                factor
                * cfg["pitch_amplitude"]
                * math.sin(t / 1.8)
            )

        return self.snapshot()

    def snapshot(self):

        return {
            "name": self.config["name"],
            "length": self.config["length"],
            "width": self.config["width"],
            "draught": self.config["draught"],
            "lat": self.lat,
            "lon": self.lon,
            "heading": self.heading,
            "cog": self.cog,
            "sog": self.sog,
            "stw": self.stw,
            "roll": self.roll,
            "pitch": self.pitch,
            "rudder": self.rudder,
            "rot": self.rot
        }
