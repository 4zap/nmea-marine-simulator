"""Synthetic onboard technical systems."""

import math


def board_values(t, mode, roll, pitch, config):

    engine = config["engine"]
    electrical = config["electrical"]

    initial = engine["initial_temperature"]

    target = (
        initial
        if mode == "harbor"
        else engine["operating_temperature"]
    )

    motor_temperature = (
        target
        + (initial - target)
        * math.exp(
            -t / engine["warmup_time_constant"]
        )
    )

    temperatures = [
        14.875 + 1.5 * math.sin(t / 600),
        motor_temperature,
        5.625 + 12 * (1 - math.exp(-t / 3600)),
        5.25 + 15 * (1 - math.exp(-t / 3600)),
        12.625 + 8 * (1 - math.exp(-t / 1800))
    ]

    r = math.radians(roll)
    p = math.radians(pitch)

    acceleration = (
        -9.81 * math.sin(p),
        9.81 * math.sin(r) * math.cos(p),
        9.81 * math.cos(r) * math.cos(p)
    )

    c = t % 3600

    maximum_current = electrical["charger_current"]

    if c < 600:

        state = "BULK"
        number = 1

        start = electrical["initial_voltage"]
        target = electrical["bulk_voltage"]

        voltage = start + (target - start) * c / 600
        current = maximum_current

    elif c < 1800:

        state = "ABSORPTION"
        number = 2

        voltage = electrical["bulk_voltage"]

        current = maximum_current * (
            0.1
            + 0.9 * math.exp(-(c - 600) / 350)
        )

    elif c < 2400:

        state = "FLOAT"
        number = 3

        voltage = electrical["float_voltage"]

        current = maximum_current / 15 * (
            2.0 + 0.3 * math.sin(t / 20)
        )

    else:

        state = "STORAGE"
        number = 4

        voltage = (
            electrical["storage_voltage"]
            + 0.03 * math.sin(t / 30)
        )

        current = maximum_current / 15 * (
            1.2 + 0.5 * math.sin(t / 15)
        )

    batteries = [
        voltage - 0.02,
        voltage - 0.05,
        electrical["reserve_battery_voltage"]
        + 0.02 * math.sin(t / 300)
    ]

    return {
        "temperatures": temperatures,
        "acceleration": acceleration,
        "batteries": batteries,
        "charger": {
            "state": state,
            "state_value": number,
            "voltage": voltage,
            "current": current,
            "power": voltage * current
        }
    }
