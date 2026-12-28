# Software Architecture

## Overview

NMEA Marine Simulator is a modular marine simulation
and testing framework for Linux-based systems.

The architecture separates configuration, simulation
models, protocol encoding and output adapters.

The implementation uses the Python standard library
without external Python dependencies.

## Design Principles

- Separation of concerns
- Low resource consumption
- Hardware independence
- Configuration-driven operation
- Modular protocol support
- Headless operation
- Testability
- Safe and isolated simulation environments

## Component Architecture

    CLI / JSON Configuration
               |
        Simulation Engine
               |
        Simulation Models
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

## Software Components

| Module | Responsibility |
| --- | --- |
| __main__.py | Command-line interface |
| config.py | Configuration loading and validation |
| engine.py | Simulation lifecycle and scheduling |
| navigation.py | Routes and vessel movement |
| own_vessel.py | Own vessel simulation |
| vessel.py | AIS vessel configuration and validation |
| ais.py | AIS message encoding |
| environment.py | Environmental simulation |
| systems.py | Onboard system simulation |
| telemetry.py | Telemetry measurement generation |
| outputs/nmea2000.py | SocketCAN transmission |
| outputs/nmea0183.py | NMEA sentence encoding and UDP |
| outputs/influxdb.py | Asynchronous database output |
| outputs/line_protocol.py | InfluxDB line protocol encoding |

## Configuration Layer

Configuration is stored in JSON format.

The configuration layer loads default settings,
merges optional local profiles and validates
supported configuration parameters.

Complete validation of all model parameters
is still under development.

## Simulation Engine

The central simulation engine coordinates all
simulation models and output adapters.

Responsibilities:

- Simulation lifecycle
- Monotonic time measurement
- Simulation time scaling
- Model updates
- Message scheduling
- Output coordination
- Status logging
- Graceful shutdown

The default simulation interval is 500 milliseconds.

Simulation model time and real output scheduling
are handled separately.

## Navigation Model

The navigation model provides:

- Closed-loop routes
- Route smoothing
- Distance-based interpolation
- Geographic position calculation
- Course calculation
- Turn estimation
- AIS vessel movement

The current implementation uses local geographic
distance approximations and is intended for
limited-area simulation scenarios.

## Own Vessel Model

The own vessel model generates:

- Geographic position
- Heading
- Course over ground
- Speed over ground
- Speed through water
- Roll and pitch
- Rudder angle
- Rate of turn

Supported operating modes:

- Harbor
- Cruise
- Rough sea

The model is synthetic and does not implement
full vessel hydrodynamics.

## AIS Subsystem

The AIS subsystem separates vessel configuration,
movement simulation and protocol encoding.

Current capabilities:

- AIS Class A simulation
- Dynamic position reports
- Static and voyage-related data
- Multipart AIS messages
- Configurable vessel dimensions
- Configurable vessel identity
- Configurable navigation status
- Configurable destination and ETA

AIS vessels currently use derived tracks based
on the configured navigation route.

Independent vessel routes are planned.

## Environment Model

The environment model generates:

- Water depth
- Water temperature
- Wind speed
- Relative wind angle
- Air temperature
- Atmospheric pressure
- Relative humidity

Environmental values are generated as functions
of simulation time.

## Onboard Systems

The onboard systems model generates:

- Engine temperature
- Temperature sensor values
- Acceleration
- Battery voltages
- Battery charger state
- Charging current
- Charging power

These synthetic models are intended for software
testing rather than physical engineering analysis.

## NMEA 2000 Output

The NMEA 2000 adapter uses Linux SocketCAN.

Current capabilities:

- Extended CAN identifiers
- Configurable source address
- Single-frame PGNs
- Virtual CAN interfaces by default

Fast packet support, address claiming and
virtual device management are planned.

## NMEA 0183 Output

The NMEA 0183 adapter provides:

- NMEA sentence formatting
- Checksum generation
- UDP transmission
- Separate AIS and wind destinations

TCP and serial interfaces are planned.

## InfluxDB Output

The InfluxDB adapter uses a separate worker thread.

Responsibilities:

- HTTP write requests
- Asynchronous database communication
- Connection error handling
- Automatic connection recovery
- Bounded pending data storage

Only the latest pending telemetry batch is retained.

This prevents an unavailable database from
creating an unlimited memory backlog.

Historical data delivery is not guaranteed.

InfluxDB output is disabled by default.

## Telemetry Layer

The telemetry layer converts simulation state
into structured measurements.

Responsibilities:

- Measurement generation
- Sensor and vessel identification
- Line protocol encoding
- Escaping measurement and field values
- Rejection of non-finite numeric values

All generated measurements include the tag:

    simulation=true

The telemetry schema is independent of
any specific vessel installation.

## Threading Model

    Main Thread
        |
        +-- Simulation Engine
        +-- Simulation Models
        +-- CAN Output
        +-- UDP Output
        |
        +-- Optional InfluxDB Worker Thread
                |
                +-- HTTP Communication
                +-- Connection Recovery

CAN and UDP transmission currently execute
within the main simulation thread.

Database communication operates independently
of the simulation update loop.

## Testing

The project uses the Python unittest framework.

Current automated test areas:

- Vessel movement
- Simulation modes
- Environmental values
- Engine temperature
- Acceleration
- Battery and charger models
- InfluxDB HTTP communication
- Database error recovery

Manual integration tests have been performed
using virtual CAN and isolated UDP ports.

Independent protocol decoding and extended
integration testing are planned.

## Planned User Interface

The future browser-based configuration interface
will be separated from the simulation engine.

    Browser Interface
           |
        REST API
           |
    Simulation Controller
           |
    Simulation Engine
           |
    Output Adapters

The planned interface will support:

- Configuration editing
- Configuration validation
- Simulation lifecycle control
- Live simulation status
- Vessel and fleet management
- Route editing
- Virtual device management
- Scenario management
- Configuration profiles
- Configuration import and export

The graphical interface will remain optional.

Headless operation will continue to be supported.

The REST API and simulation controller are
planned components and are not implemented yet.

## Future Extensibility

The architecture is intended to support:

- Additional simulation models
- Additional marine protocols
- Virtual devices
- Fault injection
- Scenario execution
- Recording and replay
- Hardware-in-the-loop testing
- Distributed simulation environments

## Safety and Limitations

The simulator generates synthetic marine data.

Virtual interfaces and isolated test environments
must be preferred.

The current implementation is not certified
for navigation or safety-critical applications.

Protocol validation and long-term stability
testing remain ongoing development tasks.
