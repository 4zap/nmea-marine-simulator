# NMEA Marine Simulator

A lightweight, configurable marine simulation and testing
framework for Linux and Raspberry Pi.

The project provides synthetic marine navigation data,
virtual vessels, environmental conditions and onboard
system telemetry for development, integration testing
and laboratory environments.

## Project Status

Early development - Version 0.1.0-dev

The core simulation engine is operational.
Protocol validation and additional features are under
development.

## Features

- Modular Python architecture
- No external Python dependencies
- Headless operation
- JSON-based configuration
- Linux SocketCAN support
- NMEA 2000 simulation
- NMEA 0183 over UDP
- AIS Class A vessel simulation
- Configurable vessel parameters
- Closed-loop route simulation
- Harbor, cruise and rough sea modes
- Adjustable simulation speed
- Environmental simulation
- Synthetic onboard system telemetry
- Optional asynchronous InfluxDB 1.x output
- Automatic database connection recovery
- Graceful shutdown
- Automated unit tests

## Supported NMEA 2000 PGNs

| PGN | Description |
| --- | --- |
| 127245 | Rudder |
| 127250 | Vessel Heading |
| 127251 | Rate of Turn |
| 127257 | Attitude |
| 128259 | Speed, Water Referenced |
| 128267 | Water Depth |
| 129025 | Position, Rapid Update |
| 129026 | COG and SOG, Rapid Update |
| 130312 | Temperature |

These PGNs are implemented and have been tested
for CAN frame transmission.

Independent protocol validation is ongoing.

## Supported NMEA 0183 Messages

| Message | Description |
| --- | --- |
| MWV | Relative wind speed and angle |
| AIVDM Type 1 | AIS Class A position report |
| AIVDM Type 5 | AIS static and voyage data |

AIS vessels can be configured individually, including:

- Vessel name
- MMSI
- IMO number
- Callsign
- Vessel type
- Length and width
- Draught
- GNSS antenna position
- Speed
- Navigation status
- Destination
- ETA
- Route direction

## Simulated Onboard Systems

- Engine temperature
- Battery voltages
- Battery charger states
- Charging current and power
- Temperature sensors
- Roll, pitch and acceleration
- Water depth
- Water temperature
- Air temperature
- Atmospheric pressure
- Humidity
- Wind speed and direction
- Flood sensor status

These are synthetic models intended for software
and integration testing, not engineering-grade
physical simulations.

## Requirements

- Linux
- Python 3.11 or later recommended
- SocketCAN and virtual CAN support
- can-utils for optional CAN monitoring

No additional Python packages are required.

## Quick Start

For detailed installation instructions, see the [Installation Guide](docs/INSTALLATION.md).

Install CAN utilities:

    sudo apt update
    sudo apt install can-utils

Create a virtual CAN interface:

    sudo modprobe vcan
    sudo ip link add dev vcan0 type vcan
    sudo ip link set up vcan0

Start the simulator:

    python3 -m simulator

Monitor NMEA 2000 traffic:

    candump vcan0

Stop the simulator with Ctrl+C.

Use an unused virtual CAN interface and unused UDP
ports when running alongside existing marine software.

## Configuration

The default configuration is located in:

    config/default.json

Create a local configuration profile:

    cp config/default.json config/local.json

Edit the profile and start the simulator:

    python3 -m simulator --config config/local.json

Local configuration files are excluded from Git.

## Command-Line Options

    python3 -m simulator --help

Examples:

    python3 -m simulator --mode harbor

    python3 -m simulator --mode cruise

    python3 -m simulator --mode rough

    python3 -m simulator --timescale 10

    python3 -m simulator --no-influx

    python3 -m simulator --debug

## Default Output Interfaces

| Protocol | Interface |
| --- | --- |
| NMEA 2000 | vcan0 |
| NMEA 0183 AIS | UDP 127.0.0.1:10110 |
| NMEA 0183 Wind | UDP 127.0.0.1:10111 |
| InfluxDB | Disabled by default |

## Architecture

See the [Software Architecture](docs/ARCHITECTURE.md) for detailed component documentation.

The simulation engine separates simulation models
from protocol encoding and output adapters.

    Configuration
         |
    Simulation Engine
         |
         +-- Navigation
         +-- Own Vessel
         +-- AIS Fleet
         +-- Environment
         +-- Onboard Systems
         |
    Output Adapters
         |
         +-- NMEA 2000 / SocketCAN
         +-- NMEA 0183 / UDP
         +-- InfluxDB / HTTP

This architecture allows additional protocols,
simulation models and user interfaces to be
implemented independently.

## Resource Consumption

Initial benchmark on a Raspberry Pi 3:

| Metric | Observed value |
| --- | --- |
| Average process CPU usage | Approximately 0.25% |
| Maximum sampled CPU usage | 0.4% |
| Resident memory | Approximately 19.3 MiB |
| Worker threads | 1 total process thread |
| NMEA 2000 traffic | 18 frames per second |
| Simulated AIS vessels | 3 |

Test conditions:

- Python 3.11
- Linux ARM64
- 40-second sampling period
- 500 ms simulation update interval
- Virtual CAN interface
- NMEA 0183 UDP enabled
- InfluxDB disabled
- No graphical user interface

These are preliminary measurements, not guaranteed
performance figures.

## Automated Tests

Run the test suite:

    python3 -m unittest discover -s tests -v

Current test coverage includes:

- Vessel movement
- Simulation modes
- Environmental value ranges
- Engine temperature
- Acceleration
- Battery voltage
- Charger cycles
- InfluxDB HTTP communication
- Database error recovery

## Planned Development

See the [Development Roadmap](ROADMAP.md) for planned features and release milestones.

- Browser-based configuration interface
- REST API
- Additional NMEA 2000 PGNs
- Additional NMEA 0183 sentences
- AIS Class B support
- Virtual NMEA 2000 devices
- Configurable sensor instances
- Fault injection
- Reproducible test scenarios
- GPX route import
- Data recording and replay
- Serial and TCP output adapters
- Extended protocol validation

## Safety Notice

This software generates synthetic marine data.

It is intended exclusively for development,
laboratory testing, education and simulation.

It must not be used as a source of real navigation
data or connected to operational navigation and
safety-critical systems.

Virtual CAN interfaces are used by default.
Physical CAN output requires explicit configuration.

## License

This project is licensed under the Apache License 2.0.

See the [LICENSE](LICENSE) file for details.

## Project Documentation

- [Installation Guide](docs/INSTALLATION.md)
- [Software Architecture](docs/ARCHITECTURE.md)
- [Development Roadmap](ROADMAP.md)
- [Changelog](CHANGELOG.md)
