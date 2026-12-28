# Development Roadmap

## Project Vision

Develop an open-source, hardware-independent marine
simulation and testing framework for developers,
system integrators, research institutions and
marine electronics manufacturers.

The project aims to provide a configurable virtual
marine environment without requiring physical
navigation instruments or onboard sensors.

Key design principles:

- Low resource consumption
- Modular architecture
- Hardware independence
- Open interfaces
- Reproducible simulation scenarios
- Minimal software dependencies
- Headless operation
- Safe and isolated testing environments

## Version 0.1.0 - Core Simulation Framework

Status: In development

- [x] Modular Python architecture
- [x] JSON configuration
- [x] Central simulation engine
- [x] SocketCAN output
- [x] Initial NMEA 2000 PGNs
- [x] NMEA 0183 UDP output
- [x] AIS Class A simulation
- [x] Configurable AIS vessel parameters
- [x] Navigation and route simulation
- [x] Environmental simulation
- [x] Synthetic onboard systems
- [x] Asynchronous InfluxDB output
- [x] Database connection recovery
- [x] Graceful shutdown
- [x] Initial automated tests
- [x] Raspberry Pi performance testing
- [x] Installation documentation
- [ ] Complete configuration validation
- [ ] Independent protocol validation
- [ ] Long-term stability testing
- [ ] Architecture documentation
- [ ] Continuous integration
- [ ] Initial public release

## Version 0.2.0 - Protocol Expansion

- [ ] NMEA 2000 fast packet support
- [ ] ISO address claim
- [ ] Product information
- [ ] Device heartbeat
- [ ] Virtual NMEA 2000 devices
- [ ] Configurable source addresses
- [ ] Configurable PGN transmission intervals
- [ ] GNSS position data
- [ ] Engine parameters
- [ ] Battery status
- [ ] Fluid levels
- [ ] Wind data
- [ ] Environmental parameters
- [ ] Additional NMEA 0183 sentences
- [ ] AIS Class B support
- [ ] NMEA 2000 AIS messages
- [ ] TCP output
- [ ] Serial output

## Version 0.3.0 - Configuration Interface

- [ ] REST API
- [ ] Browser-based configuration interface
- [ ] Simulation start and stop controls
- [ ] Live simulation status
- [ ] Own vessel configuration
- [ ] AIS fleet management
- [ ] Individual vessel routes
- [ ] Interactive route editor
- [ ] Environmental configuration
- [ ] Virtual device management
- [ ] Sensor configuration
- [ ] Protocol configuration
- [ ] Output interface configuration
- [ ] Configuration validation
- [ ] Profile management
- [ ] Configuration import and export

The graphical interface will remain optional.
Headless operation will continue to be supported.

## Version 0.4.0 - Fault Injection and Testing

- [ ] Sensor failures
- [ ] Missing sensor data
- [ ] Invalid sensor values
- [ ] Frozen sensor values
- [ ] Configurable measurement noise
- [ ] Communication interruptions
- [ ] Delayed messages
- [ ] Dropped messages
- [ ] GNSS signal loss
- [ ] Engine overheating
- [ ] Low battery voltage
- [ ] Charging system failure
- [ ] Flood sensor activation
- [ ] Scheduled fault events
- [ ] Reproducible test scenarios
- [ ] Automated scenario execution
- [ ] Test result reporting

## Version 0.5.0 - Advanced Simulation

- [ ] GPX route import
- [ ] Independent vessel routes
- [ ] Configurable vessel speed profiles
- [ ] Traffic encounter scenarios
- [ ] Weather profiles
- [ ] Stateful engine models
- [ ] Extended electrical system models
- [ ] Configurable sensor instances
- [ ] Data recording
- [ ] Data replay
- [ ] Simulation event logging
- [ ] Persistent configuration profiles

## Version 1.0.0 - Stable Release

- [ ] Documented and stable API
- [ ] Extended protocol validation
- [ ] Comprehensive automated tests
- [ ] Long-term stability testing
- [ ] Performance benchmarks
- [ ] Installation automation
- [ ] systemd integration
- [ ] Persistent virtual CAN configuration
- [ ] Complete user documentation
- [ ] Complete developer documentation
- [ ] Versioned releases

## Future Research and Development

Potential areas of further development include:

- Digital twins of marine systems
- Hardware-in-the-loop testing
- Distributed simulation environments
- Multi-vessel simulation
- Maritime IoT integration
- Signal K integration
- Automated interoperability testing
- AI-assisted scenario generation
- AI-assisted anomaly detection
- Maritime education and training environments

## Development Policy

This roadmap describes planned development.

Features, priorities and release milestones may
change depending on technical requirements,
community feedback, available resources and
funding.

No fixed release dates are currently defined.
