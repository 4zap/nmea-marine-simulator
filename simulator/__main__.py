"""Marine simulator command-line entry point."""

import argparse
import logging
import signal
import math

from .config import load_config, ConfigError
from .engine import SimulationEngine


def main():

    parser = argparse.ArgumentParser(
        description="NMEA Marine Simulator"
    )

    parser.add_argument(
        "--config",
        help="Path to JSON configuration profile"
    )

    parser.add_argument(
        "--mode",
        choices=["harbor", "cruise", "rough"],
        help="Override simulation mode"
    )

    parser.add_argument(
        "--timescale",
        type=float,
        help="Override simulation speed"
    )

    parser.add_argument(
        "--no-influx",
        action="store_true",
        help="Disable InfluxDB output"
    )

    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug logging"
    )

    args = parser.parse_args()

    logging.basicConfig(
        level=(
            logging.DEBUG
            if args.debug
            else logging.INFO
        ),
        format=(
            "%(asctime)s "
            "%(levelname)s "
            "%(message)s"
        ),
        datefmt="%H:%M:%S"
    )

    try:

        config = load_config(args.config)

    except (ConfigError, OSError, ValueError) as exc:

        parser.error(str(exc))

    if args.mode:

        config["simulation"]["mode"] = args.mode

    if args.timescale is not None:

        if (
            not math.isfinite(args.timescale)
            or not 0.01 <= args.timescale <= 20
        ):

            parser.error(
                "Timescale must be between 0.01 and 20"
            )

        config["simulation"]["timescale"] = (
            args.timescale
        )

    if args.no_influx:

        config["influxdb"]["enabled"] = False

    engine = SimulationEngine(config)

    def shutdown(signum, frame):

        engine.stop()

    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)

    print("=" * 60, flush=True)
    print("NMEA MARINE SIMULATOR 0.1.0-dev", flush=True)
    print("=" * 60, flush=True)

    engine.run()


if __name__ == "__main__":
    main()
