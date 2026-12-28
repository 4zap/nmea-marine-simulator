"""Tests for marine simulation models."""

import math
import unittest

from simulator.config import load_config
from simulator.navigation import Route
from simulator.own_vessel import OwnVessel
from simulator.environment import environment_values
from simulator.systems import board_values


class SimulationModelTests(unittest.TestCase):

    def setUp(self):

        self.config = load_config()

        self.route = Route(
            self.config["navigation"]["route"]
        )

    def test_harbor(self):

        vessel = OwnVessel(
            self.route,
            self.config["own_vessel"]
        )

        start = vessel.snapshot()

        for _ in range(1200):
            nav = vessel.update(0.5, "harbor")

        self.assertEqual(nav["sog"], 0)
        self.assertEqual(nav["lat"], start["lat"])
        self.assertEqual(nav["lon"], start["lon"])
        self.assertEqual(nav["rudder"], 0)

    def test_cruise(self):

        vessel = OwnVessel(
            self.route,
            self.config["own_vessel"]
        )

        start = vessel.snapshot()

        for _ in range(1200):
            nav = vessel.update(0.5, "cruise")

        self.assertGreater(nav["sog"], 0)

        self.assertNotEqual(
            (nav["lat"], nav["lon"]),
            (start["lat"], start["lon"])
        )

        self.assertTrue(
            0 <= nav["heading"] < 360
        )

    def test_rough(self):

        cruise = OwnVessel(
            self.route,
            self.config["own_vessel"]
        )

        rough = OwnVessel(
            self.route,
            self.config["own_vessel"]
        )

        normal = cruise.update(2, "cruise")
        heavy = rough.update(2, "rough")

        self.assertGreater(
            abs(heavy["pitch"]),
            abs(normal["pitch"])
        )

    def test_environment(self):

        for t in range(0, 3600, 10):

            env = environment_values(
                t,
                self.config["environment"]
            )

            self.assertGreaterEqual(env["depth"], 0)
            self.assertGreaterEqual(env["wind_speed"], 0)

            self.assertTrue(
                0 <= env["humidity"] <= 100
            )

            self.assertTrue(
                0 <= env["wind_angle"] < 360
            )

    def test_engine_temperature(self):

        initial = board_values(
            0, "cruise", 0, 0, self.config
        )

        warm = board_values(
            3600, "cruise", 0, 0, self.config
        )

        self.assertGreater(
            warm["temperatures"][1],
            initial["temperatures"][1]
        )

    def test_acceleration(self):

        systems = board_values(
            0, "harbor", 0, 0, self.config
        )

        x, y, z = systems["acceleration"]

        self.assertAlmostEqual(
            math.sqrt(x*x + y*y + z*z),
            9.81
        )

    def test_charger_cycle(self):

        phases = [
            (0, "BULK"),
            (600, "ABSORPTION"),
            (1800, "FLOAT"),
            (2400, "STORAGE"),
            (3600, "BULK")
        ]

        for t, expected in phases:

            systems = board_values(
                t, "cruise", 0, 0, self.config
            )

            self.assertEqual(
                systems["charger"]["state"],
                expected
            )

    def test_batteries(self):

        systems = board_values(
            600, "cruise", 0, 0, self.config
        )

        self.assertEqual(
            len(systems["batteries"]), 3
        )

        for voltage in systems["batteries"]:
            self.assertGreater(voltage, 0)


if __name__ == "__main__":
    unittest.main()
