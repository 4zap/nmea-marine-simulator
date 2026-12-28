"""NMEA 0183 output adapter using UDP."""

import socket


def checksum(sentence):
    """Calculate the NMEA 0183 XOR checksum."""

    if not sentence.startswith(("$", "!")):
        raise ValueError("Invalid NMEA sentence prefix")

    result = 0

    for char in sentence[1:]:
        result ^= ord(char)

    return result


def format_sentence(sentence):
    """Add checksum and CR/LF termination."""

    if "*" in sentence or "\r" in sentence or "\n" in sentence:
        raise ValueError("Invalid unformatted NMEA sentence")

    sentence.encode("ascii")

    return f"{sentence}*{checksum(sentence):02X}\r\n"


class NMEA0183Output:
    """UDP output for NMEA 0183 and AIS messages."""

    def __init__(self, config):

        udp = config["udp"]

        self.enabled = config["enabled"] and udp["enabled"]
        self.host = udp["host"]
        self.ais_port = udp["ais_port"]
        self.wind_port = udp["wind_port"]

        self.sock = None

    def open(self):
        """Open UDP output socket."""

        if not self.enabled or self.sock is not None:
            return

        self.sock = socket.socket(
            socket.AF_INET,
            socket.SOCK_DGRAM
        )

        print(
            f"NMEA0183 UDP enabled: {self.host}",
            flush=True
        )

        print(
            f"AIS port: {self.ais_port}",
            flush=True
        )

        print(
            f"Wind port: {self.wind_port}",
            flush=True
        )

    def close(self):
        """Close UDP output socket."""

        if self.sock is not None:
            self.sock.close()
            self.sock = None

    def send_sentence(self, sentence, port):
        """Format and transmit an NMEA 0183 sentence."""

        if not self.enabled:
            return

        if self.sock is None:
            raise RuntimeError("UDP output is not open")

        message = format_sentence(sentence)

        self.sock.sendto(
            message.encode("ascii"),
            (self.host, port)
        )

    def send_wind(self, angle, speed):
        """Transmit relative wind angle and speed."""

        sentence = (
            f"$WIMWV,"
            f"{angle % 360:.1f},"
            f"R,"
            f"{speed:.1f},"
            f"N,A"
        )

        self.send_sentence(
            sentence,
            self.wind_port
        )

    def send_ais(self, sentence):
        """Transmit an encoded AIS sentence."""

        self.send_sentence(
            sentence,
            self.ais_port
        )
