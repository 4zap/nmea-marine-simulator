"""Synthetic marine environment model."""

import math


def environment_values(t, config):

    c = config

    return {
        "depth": max(
            0.0,
            c["depth"]
            + c["depth_variation"] * math.sin(t / 40)
        ),

        "water_temperature": (
            c["water_temperature"]
            + c["water_temperature_variation"]
            * math.sin(t / 120)
        ),

        "wind_speed": max(
            0.0,
            c["wind_speed"]
            + c["wind_speed_variation"]
            * math.sin(t / 12)
        ),

        "wind_angle": (
            c["wind_angle"]
            + c["wind_angle_variation"]
            * math.sin(t / 15)
        ) % 360,

        "air_temperature": (
            c["air_temperature"]
            + c["air_temperature_variation"]
            * math.sin(t / 600)
        ),

        "air_pressure": (
            c["air_pressure"]
            + 2 * math.sin(t / 600)
        ),

        "humidity": max(
            0.0,
            min(
                100.0,
                c["humidity"]
                + 5 * math.sin(t / 120)
            )
        )
    }
