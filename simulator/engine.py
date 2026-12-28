"""Central marine simulation engine."""

import logging
import time
import threading

from .navigation import Route
from .navigation import create_ships, update_ships
from .own_vessel import OwnVessel
from .environment import environment_values
from .systems import board_values
from .ais import encode_position, encode_static
from .telemetry import telemetry_lines

from .outputs.nmea2000 import NMEA2000Output
from .outputs.nmea0183 import NMEA0183Output
from .outputs.influxdb import InfluxDBOutput


logger = logging.getLogger(__name__)


class SimulationEngine:

    def __init__(self, config):

        self.config = config

        simulation = config["simulation"]

        self.mode = simulation["mode"]
        self.timescale = simulation["timescale"]
        self.interval = simulation["interval"]

        self.route = Route(
            config["navigation"]["route"]
        )

        self.vessel = OwnVessel(
            self.route,
            config["own_vessel"]
        )

        self.ships = (
            create_ships(
                self.route,
                config["ais"]["ships"]
            )
            if config["ais"]["enabled"]
            else []
        )

        self.can = NMEA2000Output(
            config["nmea2000"]
        )

        self.udp = NMEA0183Output(
            config["nmea0183"]
        )

        self.influx = InfluxDBOutput(
            config["influxdb"]
        )

        self.stop_event = threading.Event()

        self.sid = 0
        self.sequence = 0
        self.elapsed = 0.0

        self.last = {}

    def stop(self):

        self.stop_event.set()

    def due(self, name, now, interval):

        previous = self.last.get(
            name, float("-inf")
        )

        if now - previous >= interval:

            self.last[name] = now
            return True

        return False

    def send_nmea2000(self, nav, env):

        if not self.config["nmea2000"]["enabled"]:
            return

        sid = self.sid

        self.can.send_position(
            nav["lat"], nav["lon"]
        )

        self.can.send_cog_sog(
            sid, nav["cog"], nav["sog"]
        )

        self.can.send_heading(
            sid, nav["heading"]
        )

        self.can.send_attitude(
            sid,
            nav["roll"],
            nav["pitch"],
            nav["heading"]
        )

        self.can.send_depth(
            sid, env["depth"]
        )

        self.can.send_water_speed(
            sid, nav["stw"]
        )

        self.can.send_water_temperature(
            sid, env["water_temperature"]
        )

        self.can.send_rudder(
            nav["rudder"]
        )

        self.can.send_rate_of_turn(
            sid, nav["rot"]
        )

    def send_nmea0183(self, now, env):

        if not self.udp.enabled:
            return

        if self.due("wind", now, 1.0):

            self.udp.send_wind(
                env["wind_angle"],
                env["wind_speed"]
            )

        ais = self.config["ais"]

        if not ais["enabled"]:
            return

        if self.due(
            "ais_position",
            now,
            ais["position_interval"]
        ):

            for ship in self.ships:

                self.udp.send_ais(
                    encode_position(ship)
                )

        if self.due(
            "ais_static",
            now,
            ais["static_interval"]
        ):

            for ship in self.ships:

                for sentence in encode_static(
                    ship, self.sequence
                ):

                    self.udp.send_ais(sentence)

                self.sequence = (
                    self.sequence + 1
                ) % 10

    def run(self):

        logger.info(
            "Simulation mode: %s", self.mode
        )

        logger.info(
            "Timescale: %.2f", self.timescale
        )

        logger.info(
            "Route length: %.1f m",
            self.route.total
        )

        logger.info(
            "AIS vessels: %d", len(self.ships)
        )

        try:

            self.can.open()
            self.udp.open()
            self.influx.open()

            previous = time.monotonic()

            while not self.stop_event.is_set():

                now = time.monotonic()

                dt = (
                    now - previous
                ) * self.timescale

                previous = now

                self.elapsed += dt

                self.sid = (
                    self.sid + 1
                ) % 253

                nav = self.vessel.update(
                    dt, self.mode
                )

                update_ships(
                    self.ships, dt
                )

                env = environment_values(
                    self.elapsed,
                    self.config["environment"]
                )

                systems = board_values(
                    self.elapsed,
                    self.mode,
                    nav["roll"],
                    nav["pitch"],
                    self.config
                )

                self.send_nmea2000(nav, env)

                self.send_nmea0183(now, env)

                if (
                    self.influx.enabled
                    and self.due("influx", now, 1.0)
                ):

                    lines = telemetry_lines(
                        nav,
                        env,
                        systems,
                        self.ships,
                        self.config
                    )

                    self.influx.submit(lines)

                if self.due("status", now, 5.0):

                    logger.info(
                        "LAT %.6f LON %.6f | "
                        "HDG %.1f | SOG %.2f kn | "
                        "ROLL %+.1f | PITCH %+.1f | "
                        "DEPTH %.1f m",
                        nav["lat"],
                        nav["lon"],
                        nav["heading"],
                        nav["sog"],
                        nav["roll"],
                        nav["pitch"],
                        env["depth"]
                    )

                processing = (
                    time.monotonic() - now
                )

                self.stop_event.wait(
                    max(
                        0.0,
                        self.interval - processing
                    )
                )

        finally:

            self.influx.close()
            self.udp.close()
            self.can.close()

            logger.info("Simulation stopped")
