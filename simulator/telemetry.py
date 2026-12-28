"""Generic marine telemetry measurements."""

from .outputs.line_protocol import measurement


def telemetry_lines(nav, env, systems, ships, config):

    lines = []
    sensors = config["sensors"]

    if sensors["gps"] or sensors["heading"]:

        fields = {}

        if sensors["gps"]:

            fields.update({
                "latitude": nav["lat"],
                "longitude": nav["lon"],
                "cog_deg": nav["cog"],
                "sog_kn": nav["sog"],
                "stw_kn": nav["stw"]
            })

        if sensors["heading"]:
            fields["heading_deg"] = nav["heading"]

        lines.append(
            measurement("navigation", fields)
        )

    if sensors["mpu6050"]:

        x, y, z = systems["acceleration"]

        lines.append(measurement("attitude", {
            "roll_deg": nav["roll"],
            "pitch_deg": nav["pitch"],
            "yaw_deg": nav["heading"],
            "accel_x_m_s2": x,
            "accel_y_m_s2": y,
            "accel_z_m_s2": z
        }))

    lines.append(measurement("steering", {
        "rudder_deg": nav["rudder"],
        "rate_of_turn_deg_s": nav["rot"]
    }))

    environment = {
        "depth_m": env["depth"],
        "water_temperature_c": env["water_temperature"],
        "wind_speed_kn": env["wind_speed"],
        "wind_angle_deg": env["wind_angle"]
    }

    if sensors["weather"]:
        environment["air_temperature_c"] = (
            env["air_temperature"]
        )

    if sensors["bme680"]:

        environment.update({
            "pressure_hpa": env["air_pressure"],
            "humidity_pct": env["humidity"]
        })

    lines.append(
        measurement("environment", environment)
    )

    if sensors["temperature"]:

        names = [
            "cockpit",
            "engine",
            "starter_battery",
            "service_battery",
            "cabin"
        ]

        for name, temperature in zip(
            names, systems["temperatures"]
        ):

            lines.append(measurement(
                "temperature",
                {"value_c": temperature},
                {"sensor": name}
            ))

        lines.append(measurement("engine", {
            "temperature_c": systems["temperatures"][1]
        }))

    if sensors["battery"]:

        names = [
            "service",
            "starter",
            "reserve"
        ]

        for index, (name, voltage) in enumerate(
            zip(names, systems["batteries"])
        ):

            lines.append(measurement(
                "battery",
                {"voltage_v": voltage},
                {
                    "instance": index,
                    "role": name
                }
            ))

    if sensors["charger"]:

        charger = systems["charger"]

        lines.append(measurement("charger", {
            "state": charger["state"],
            "state_value": charger["state_value"],
            "voltage_v": charger["voltage"],
            "current_a": charger["current"],
            "power_w": charger["power"]
        }))

    if sensors["ais"] and config["ais"]["enabled"]:

        for ship in ships:

            lines.append(measurement(
                "ais_vessel",
                {
                    "name": ship["name"],
                    "callsign": ship["callsign"],
                    "imo": ship["imo"],
                    "ship_type": ship["type"],
                    "latitude": ship["lat"],
                    "longitude": ship["lon"],
                    "cog_deg": ship["course"],
                    "sog_kn": ship["speed"],
                    "length_m": ship["length"],
                    "width_m": ship["width"],
                    "draught_m": ship["draught"],
                    "navigation_status": ship[
                        "navigation_status"
                    ],
                    "destination": ship["destination"]
                },
                {"mmsi": ship["mmsi"]}
            ))

    if sensors["flood"]:

        for instance in range(2):

            lines.append(measurement(
                "flood",
                {"detected": False},
                {"instance": instance}
            ))

    return lines
