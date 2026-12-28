"""NMEA 2000 output adapter using Linux SocketCAN."""

import math
import socket
import struct
from pathlib import Path


KNOT = 0.514444
CAN_EFF_FLAG = 0x80000000


def angle_unsigned(degrees):
    """Encode an unsigned angle in 0.0001 radians."""
    return round(math.radians(degrees % 360) / 0.0001)


def angle_signed(degrees):
    """Encode a signed angle in 0.0001 radians."""
    return round(math.radians(degrees) / 0.0001)


class NMEA2000Output:
    """SocketCAN output for simulated NMEA 2000 messages."""

    def __init__(self, config):
        self.enabled = config["enabled"]
        self.interface = config["interface"]
        self.source = config["source_address"]
        self.allow_physical_can = config["allow_physical_can"]
        self.sock = None

    def open(self):
        """Open the configured CAN interface."""

        if not self.enabled or self.sock is not None:
            return

        if not self.allow_physical_can:
            interface_path = Path(
                "/sys/devices/virtual/net"
            ) / self.interface

            if (
                not self.interface.startswith("vcan")
                or not interface_path.is_dir()
            ):
                raise RuntimeError(
                    "Physical CAN interfaces are disabled"
                )

        sock = socket.socket(
            socket.AF_CAN,
            socket.SOCK_RAW,
            socket.CAN_RAW
        )

        try:
            sock.bind((self.interface,))
        except Exception:
            sock.close()
            raise

        self.sock = sock

        print(
            f"NMEA2000 connected: {self.interface}, "
            f"source={self.source}",
            flush=True
        )

    def close(self):
        """Close the CAN socket."""

        if self.sock is not None:
            self.sock.close()
            self.sock = None

    def send_pgn(self, pgn, data, priority=3):
        """Transmit a single-frame NMEA 2000 PGN."""

        if not self.enabled:
            return

        if self.sock is None:
            raise RuntimeError("CAN interface is not open")

        if len(data) > 8:
            raise ValueError("CAN payload too long")

        can_id = (
            (priority << 26)
            | (pgn << 8)
            | self.source
            | CAN_EFF_FLAG
        )

        frame = struct.pack(
            "=IB3x8s",
            can_id,
            len(data),
            data.ljust(8, b"\xff")
        )

        self.sock.send(frame)

    # ========================================================
    # NAVIGATION
    # ========================================================

    def send_position(self, lat, lon):
        """PGN 129025 - Position Rapid Update."""

        data = struct.pack(
            "<ii",
            round(lat * 10000000),
            round(lon * 10000000)
        )

        self.send_pgn(129025, data, priority=2)

    def send_cog_sog(self, sid, cog, sog):
        """PGN 129026 - COG and SOG Rapid Update."""

        data = struct.pack(
            "<BBHHH",
            sid,
            0xFC,
            angle_unsigned(cog),
            round(sog * KNOT / 0.01),
            0xFFFF
        )

        self.send_pgn(129026, data, priority=2)

    def send_heading(self, sid, heading):
        """PGN 127250 - Vessel Heading."""

        data = struct.pack(
            "<BHhhB",
            sid,
            angle_unsigned(heading),
            0x7FFF,
            0x7FFF,
            0xFC
        )

        self.send_pgn(127250, data, priority=2)

    def send_attitude(self, sid, roll, pitch, yaw):
        """PGN 127257 - Attitude."""

        yaw = (yaw + 180) % 360 - 180

        data = struct.pack(
            "<BhhhB",
            sid,
            angle_signed(yaw),
            angle_signed(pitch),
            angle_signed(roll),
            0xFF
        )

        self.send_pgn(127257, data)

    def send_depth(self, sid, depth):
        """PGN 128267 - Water Depth."""

        data = struct.pack(
            "<BIhB",
            sid,
            round(depth / 0.01),
            0x7FFF,
            0xFF
        )

        self.send_pgn(128267, data)

    def send_water_speed(self, sid, speed):
        """PGN 128259 - Speed Through Water."""

        data = struct.pack(
            "<BHHBH",
            sid,
            round(speed * KNOT / 0.01),
            0xFFFF,
            0xF0,
            0xFFFF
        )

        self.send_pgn(128259, data, priority=2)

    def send_water_temperature(self, sid, temperature):
        """PGN 130312 - Temperature."""

        kelvin = temperature + 273.15

        data = struct.pack(
            "<BBBHHB",
            sid,
            0,
            0,
            round(kelvin / 0.01),
            0xFFFF,
            0xFF
        )

        self.send_pgn(130312, data)

    def send_rudder(self, angle):
        """PGN 127245 - Rudder."""

        data = struct.pack(
            "<BBhhH",
            0,
            0xF8,
            0x7FFF,
            angle_signed(angle),
            0xFFFF
        )

        self.send_pgn(127245, data, priority=2)

    def send_rate_of_turn(self, sid, rate):
        """PGN 127251 - Rate of Turn."""

        raw = round(
            max(
                -2147483646,
                min(
                    2147483646,
                    math.radians(rate) / 3.125e-8
                )
            )
        )

        data = struct.pack("<Bi", sid, raw)

        self.send_pgn(
            127251,
            data.ljust(8, b"\xff"),
            priority=2
        )
