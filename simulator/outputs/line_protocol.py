"""InfluxDB line protocol encoder."""

import math


def escape_key(value):

    return (
        str(value)
        .replace("\\", "\\\\")
        .replace(" ", "\\ ")
        .replace(",", "\\,")
        .replace("=", "\\=")
    )


def encode_field(value):

    if isinstance(value, bool):
        return "true" if value else "false"

    if isinstance(value, int):
        return f"{value}i"

    if isinstance(value, float):

        if not math.isfinite(value):
            raise ValueError("Non-finite field value")

        return repr(value)

    if isinstance(value, str):

        value = (
            value
            .replace("\\", "\\\\")
            .replace('"', '\\"')
        )

        return f'"{value}"'

    raise ValueError("Unsupported field type")


def measurement(name, fields, tags=None):

    tags = dict(tags or {})
    tags["simulation"] = "true"

    name = escape_key(name)

    tag_string = ",".join(
        f"{escape_key(key)}={escape_key(value)}"
        for key, value in sorted(tags.items())
    )

    field_string = ",".join(
        f"{escape_key(key)}={encode_field(value)}"
        for key, value in fields.items()
        if value is not None
    )

    if not field_string:
        raise ValueError("Measurement has no fields")

    line = f"{name},{tag_string} {field_string}"

    if "\n" in line or "\r" in line:
        raise ValueError("Invalid line break")

    return line
