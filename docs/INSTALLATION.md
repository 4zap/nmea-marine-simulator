# Installation Guide

## 1. System Requirements

Supported target platforms:

- Raspberry Pi OS
- Debian Linux
- Ubuntu Linux

Initial development and testing were performed
on a Raspberry Pi 3 running Linux ARM64.

Requirements:

- Python 3.11 or later recommended
- Linux SocketCAN support
- Virtual CAN kernel module
- Network connectivity for optional remote outputs

No external Python packages are required.
No Python virtual environment is necessary.
Docker is not required.

## 2. Install System Packages

    sudo apt update
    sudo apt install -y python3 git can-utils iproute2

Check the Python version:

    python3 --version

## 3. Download the Simulator

    git clone https://github.com/4zap/nmea-marine-simulator.git

    cd nmea-marine-simulator

The repository URL is provisional until the
public repository has been created.

## 4. Configure Virtual CAN

Load the virtual CAN kernel module:

    sudo modprobe vcan

Create a virtual CAN interface:

    sudo ip link add dev vcan0 type vcan

Activate the interface:

    sudo ip link set up vcan0

Verify the interface:

    ip -details link show vcan0

If vcan0 already exists, do not create it again.

Use a separate virtual CAN interface when running
alongside existing marine simulation software.

Virtual CAN interfaces created manually do not
normally survive a system reboot.

## 5. Start the Simulator

From the project directory:

    python3 -m simulator

The simulator displays navigation information
in the terminal.

Press Ctrl+C to stop the simulator.

Root privileges are not required for normal
simulation using an existing virtual CAN interface.

## 6. Verify NMEA 2000 Output

Open a second terminal:

    candump vcan0

CAN frames should appear continuously.

The default simulation generates nine PGNs
at approximately 18 CAN frames per second.

## 7. Verify NMEA 0183 Output

Default UDP destinations:

- AIS: 127.0.0.1 port 10110
- Wind: 127.0.0.1 port 10111

The following Python example listens for AIS data:

    python3 - <<'PY'
    import socket

    sock = socket.socket(
        socket.AF_INET,
        socket.SOCK_DGRAM
    )

    sock.bind(("127.0.0.1", 10110))

    try:
        while True:
            data, address = sock.recvfrom(4096)
            print(data.decode("ascii").strip())
    except KeyboardInterrupt:
        pass
    finally:
        sock.close()
    PY

Use port 10111 to monitor wind messages.

Ensure that the selected port is not already
occupied by another receiving application.

## 8. Local Configuration

Create a local configuration profile:

    cp config/default.json config/local.json

Edit the configuration:

    nano config/local.json

Start with the local profile:

    python3 -m simulator --config config/local.json

The configuration controls:

- Simulation mode
- Simulation speed
- Update interval
- CAN interface
- CAN source address
- UDP destination address
- UDP destination ports
- AIS vessels
- Navigation route
- Environmental parameters
- Onboard systems
- InfluxDB output

The local.json file is excluded from Git.

## 9. Simulation Modes

Harbor mode:

    python3 -m simulator --mode harbor

Cruise mode:

    python3 -m simulator --mode cruise

Rough sea mode:

    python3 -m simulator --mode rough

Accelerated simulation:

    python3 -m simulator --timescale 10

Simulation acceleration changes the simulated
movement and model time. Output scheduling
continues to use real elapsed time.

## 10. Optional InfluxDB Integration

InfluxDB output is disabled by default.

The current implementation supports the
InfluxDB 1.x HTTP write API without authentication.

An existing InfluxDB database is required.
The simulator does not create databases.

Example database configuration:

    "influxdb": {
        "enabled": true,
        "host": "127.0.0.1",
        "port": 8086,
        "database": "marine_simulator",
        "timeout": 3,
        "retry_interval": 5
    }

Use a dedicated simulation database.

All generated measurements include the tag:

    simulation=true

Database communication runs in a separate thread.
Temporary database failures do not normally
interrupt navigation simulation.

To explicitly disable database output:

    python3 -m simulator --no-influx

Authenticated database connections and TLS
support are not currently implemented.

## 11. Automated Tests

Run all available tests:

    python3 -m unittest discover -s tests -v

The current development version contains
12 automated tests.

The tests do not require a physical CAN interface
or a running InfluxDB server.

## 12. Automatic Startup

The simulator supports graceful termination
using SIGINT and SIGTERM.

A systemd service template and persistent virtual
CAN configuration are planned.

Automatic startup is not yet included in this
development version.

## 13. Updating

Stop the simulator before updating.

From the project directory:

    git pull --ff-only

Run the automated tests:

    python3 -m unittest discover -s tests -v

Review the changelog for configuration changes.

Back up your local configuration before updating.

## 14. Troubleshooting

### CAN interface not found

Check available interfaces:

    ip -br link

Verify that the virtual CAN interface exists
and is active.

### Virtual CAN module unavailable

Check the kernel module:

    sudo modprobe vcan

    lsmod | grep vcan

Some Linux kernels may include virtual CAN
support directly rather than as a module.

### UDP messages not received

Verify the destination address and port in
the configuration.

Check listening UDP sockets:

    ss -lunp

### InfluxDB connection unavailable

Verify the configured host, port and database.

Check server availability:

    curl -i http://127.0.0.1:8086/ping

Install curl if required.

### Invalid configuration

Verify JSON syntax:

    python3 -m json.tool config/local.json

### Debug logging

    python3 -m simulator --debug

## 15. Uninstallation

Stop the simulator.

Back up any configuration files you wish to keep.

Remove the project directory using your preferred
file manager or command-line tools.

If the virtual CAN interface was created exclusively
for this simulator, it can be removed:

    sudo ip link delete vcan0

Do not remove interfaces used by other applications.

## 16. Safety

This simulator generates synthetic marine data.

Never connect simulated navigation data to
operational navigation or safety-critical systems.

Use isolated virtual CAN interfaces, dedicated
UDP ports and separate simulation databases.
