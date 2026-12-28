# Changelog

All notable changes to this project will be
documented in this file.

The project intends to follow Semantic Versioning.

## [Unreleased]

### Added

- Modular Python simulation architecture.
- JSON-based configuration profiles.
- Central simulation engine.
- Command-line interface.
- NMEA 2000 SocketCAN output.
- Initial support for nine NMEA 2000 PGNs.
- NMEA 0183 UDP output.
- AIS Class A Type 1 and Type 5 messages.
- Configurable AIS vessel identities and dimensions.
- Closed-loop navigation and route smoothing.
- Harbor, cruise and rough sea simulation modes.
- Adjustable simulation timescale.
- Environmental simulation models.
- Synthetic engine and electrical system telemetry.
- Asynchronous InfluxDB 1.x output.
- Automatic database connection recovery.
- InfluxDB line protocol encoder.
- Graceful shutdown using SIGINT and SIGTERM.
- Virtual CAN safety restrictions.
- Initial configuration validation.
- Twelve automated unit tests.
- README and installation documentation.
- Software architecture documentation.
- Development roadmap.

### Tested

- Raspberry Pi 3 with Python 3.11.
- Virtual CAN frame transmission.
- AIS and wind UDP transmission.
- Multipart AIS message transmission.
- Parallel operation with existing simulation software.
- InfluxDB HTTP communication and error recovery.
- Initial CPU and memory consumption.

### Known Limitations

- Independent protocol validation is incomplete.
- Configuration validation is not yet comprehensive.
- NMEA 2000 fast packet support is not implemented.
- AIS Class B is not implemented.
- Physical simulation models are simplified.
- InfluxDB authentication and TLS are not supported.
- Browser-based configuration is not implemented.
- REST API is not implemented.
- Persistent virtual CAN configuration is not included.
- Long-term stability testing is pending.
