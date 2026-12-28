"""AIS message encoder for marine simulation."""

import time

from .vessel import dimensions


AIS_CHARSET = (
    "@ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    "[\\]^_ !\"#$%&'()*+,-./"
    "0123456789:;<=>?"
)


def bits(value, length):
    """Encode an integer as a fixed-width bit string."""

    value = int(value)
    value &= (1 << length) - 1

    return format(value, f"0{length}b")


def ais_text(text, length):
    """Encode text using the AIS six-bit character set."""

    text = text.upper()
    text = text[:length].ljust(length, "@")

    result = ""

    for char in text:

        index = AIS_CHARSET.find(char)

        if index < 0:
            index = 32

        result += bits(index, 6)

    return result


def ais_payload(bitstring):
    """Convert binary AIS data into an armored payload."""

    fill = (-len(bitstring)) % 6

    bitstring += "0" * fill

    payload = ""

    for i in range(0, len(bitstring), 6):

        value = int(bitstring[i:i + 6], 2)

        if value < 40:
            payload += chr(value + 48)
        else:
            payload += chr(value + 56)

    return payload, fill


def encode_position(ship, timestamp=None):
    """Encode AIS message type 1: Class A Position Report."""

    if timestamp is None:
        timestamp = int(time.time()) % 60

    data = ""

    data += bits(1, 6)
    data += bits(0, 2)
    data += bits(ship["mmsi"], 30)

    # Navigation status.
    data += bits(ship["navigation_status"], 4)

    # Rate of turn unavailable.
    data += bits(-128, 8)

    # Speed over ground.
    data += bits(round(ship["speed"] * 10), 10)

    # Position accuracy.
    data += bits(1, 1)

    data += bits(
        round(ship["lon"] * 600000), 28
    )

    data += bits(
        round(ship["lat"] * 600000), 27
    )

    # Course over ground.
    data += bits(
        round(ship["course"] * 10) % 3600,
        12
    )

    # True heading.
    data += bits(
        round(ship["course"]) % 360,
        9
    )

    data += bits(timestamp, 6)

    data += bits(0, 2)
    data += bits(0, 3)
    data += bits(0, 1)
    data += bits(0, 19)

    if len(data) != 168:
        raise ValueError("Invalid AIS type 1 message length")

    payload, fill = ais_payload(data)

    return f"!AIVDM,1,1,,A,{payload},{fill}"


def encode_static(ship, sequence=0):
    """Encode AIS message type 5: Static and Voyage Data."""

    data = ""

    data += bits(5, 6)
    data += bits(0, 2)
    data += bits(ship["mmsi"], 30)

    # AIS version and IMO number.
    data += bits(0, 2)
    data += bits(ship["imo"], 30)

    # Call sign and vessel name.
    data += ais_text(ship["callsign"], 7)
    data += ais_text(ship["name"], 20)

    data += bits(ship["type"], 8)

    # Vessel dimensions.
    a, b, c, d = dimensions(ship)

    data += bits(a, 9)
    data += bits(b, 9)
    data += bits(c, 6)
    data += bits(d, 6)

    # Position fixing device: GPS.
    data += bits(1, 4)

    # ETA unavailable.
    eta = ship["eta"] or {
        "month": 0,
        "day": 0,
        "hour": 24,
        "minute": 60
    }

    data += bits(eta["month"], 4)
    data += bits(eta["day"], 5)
    data += bits(eta["hour"], 5)
    data += bits(eta["minute"], 6)

    # Draught: 1.0 m.
    data += bits(round(ship["draught"] * 10), 8)

    data += ais_text(ship["destination"], 20)

    data += bits(1, 1)
    data += bits(0, 1)

    if len(data) != 424:
        raise ValueError("Invalid AIS type 5 message length")

    payload, fill = ais_payload(data)

    first = payload[:60]
    second = payload[60:]

    sequence = int(sequence) % 10

    return (
        f"!AIVDM,2,1,{sequence},A,{first},0",
        f"!AIVDM,2,2,{sequence},A,{second},{fill}"
    )
