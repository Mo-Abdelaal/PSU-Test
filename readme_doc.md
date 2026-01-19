# Multi-Device Communication Framework

A Python framework for communicating with multiple test and measurement devices using different transport layers (Serial, Ethernet, USB, PyVISA).

## Project Structure

```
project/
│
├── config.json              # Device configuration file
├── transport_layers.py      # Transport layer implementations
├── device.py                # Base device class
├── EA_Load.py              # EA Electronic Load device class
├── GridSim.py              # Grid Simulator device class
├── device_manager.py        # Device manager for handling multiple devices
├── main.py                 # Example usage and tests
└── README.md               # This file
```

## Features

- **Multiple Transport Layers**: Serial, Ethernet, USB, PyVISA
- **Flexible Configuration**: JSON-based device configuration
- **Pythonic Properties**: Getter/setter methods for device parameters
- **Device Manager**: Easy management of multiple devices
- **Extensible**: Easy to add new device types
- **Context Managers**: Automatic connection/disconnection

## Installation

Install required dependencies:

```bash
pip install pyserial pyvisa pyvisa-py pyusb
```

## Configuration

Edit `config.json` to configure your devices:

```json
{
  "devices": {
    "ea_load_1": {
      "type": "EA_Load",
      "transport": "pyvisa",
      "connection_params": {
        "resource_name": "TCPIP0::192.168.1.100::inst0::INSTR",
        "timeout": 5000
      },
      "enabled": true
    }
  }
}
```

### Configuration Parameters

- **type**: Device class name (EA_Load, GridSim, etc.)
- **transport**: Transport layer (serial, ethernet, usb, pyvisa)
- **connection_params**: Transport-specific parameters
- **enabled**: Whether to connect to this device

### Transport Parameters

**Serial:**
```json
"connection_params": {
  "port": "COM3",
  "baudrate": 9600,
  "timeout": 2
}
```

**Ethernet:**
```json
"connection_params": {
  "host": "192.168.1.100",
  "port": 5025
}
```

**USB:**
```json
"connection_params": {
  "vendor_id": "0x1234",
  "product_id": "0x5678"
}
```

**PyVISA:**
```json
"connection_params": {
  "resource_name": "TCPIP0::192.168.1.100::inst0::INSTR",
  "timeout": 5000
}
```

## Usage Examples

### Basic Device Usage

```python
from device_manager import DeviceManager

# Create device manager
with DeviceManager("config.json") as manager:
    # Connect to a specific device
    manager.connect_device('ea_load_1')
    
    # Get device instance
    ea_load = manager.get_device('ea_load_1')
    
    # Use pythonic properties
    ea_load.VOH_DC_REF = 12.0  # Set voltage
    ea_load.Curr_DC_REF = 5.0   # Set current
    
    # Read measurements
    voltage = ea_load.VOH_DC_ACTUAL
    current = ea_load.Curr_DC_ACTUAL
    
    # Set protections
    ea_load.OVER_Volt = 15.0
    ea_load.OVER_Curr = 10.0
```

### Multiple Devices

```python
with DeviceManager("config.json") as manager:
    # Connect to multiple devices
    manager.connect_devices(['ea_load_1', 'grid_sim_1'])
    
    # Access devices
    ea_load = manager.get_device('ea_load_1')
    grid_sim = manager.get_device('grid_sim_1')
    
    # Use devices
    ea_load.set_output_state(True)
    grid_sim.voltage = 230.0
```

### Connect All Enabled Devices

```python
with DeviceManager("config.json") as manager:
    # Connect to all enabled devices in config
    results = manager.connect_all_enabled()
    
    # Check connection status
    for device_key, connected in results.items():
        print(f"{device_key}: {'Connected' if connected else 'Failed'}")
```

## EA_Load Device Properties

### Setpoint Properties (Read/Write)

- `VOH_DC_REF`: Voltage setpoint
- `Curr_DC_REF`: Current setpoint
- `PWR_DC_REF`: Power setpoint

### Actual Measurement Properties (Read Only)

- `VOH_DC_ACTUAL`: Actual voltage measurement
- `Curr_DC_ACTUAL`: Actual current measurement
- `PWR_DC_ACTUAL`: Actual power measurement

### Protection Properties (Read/Write)

- `OVER_Volt`: Overvoltage protection level
- `OVER_Curr`: Overcurrent protection level
- `OVER_Pwr`: Overpower protection level

### Methods

- `set_output_state(state)`: Enable/disable output
- `get_output_state()`: Get output state
- `set_mode(mode)`: Set operating mode ('CURR', 'VOLT', 'POW', 'RES')
- `get_mode()`: Get current mode
- `clear_protection()`: Clear protection status
- `get_all_measurements()`: Get all measurements as dict
- `get_all_setpoints()`: Get all setpoints as dict
- `get_all_protections()`: Get all protection levels as dict

## GridSim Device Properties

### AC Control Properties (Read/Write)

- `voltage`: AC voltage setpoint
- `frequency`: Frequency setpoint
- `phase`: Phase angle

### Methods

- `set_output_state(state)`: Enable/disable output
- `get_output_state()`: Get output state
- `set_waveform(waveform)`: Set waveform ('SIN', 'SQU', 'TRI')
- `measure_voltage()`: Measure actual voltage
- `measure_current()`: Measure actual current
- `measure_power()`: Measure actual power

## Adding New Device Types

1. Create a new device class inheriting from `BaseDevice`
2. Implement required methods: `_on_connect()`, `_on_disconnect()`, `get_identity()`
3. Add properties for device-specific parameters
4. Register the device in `device_manager.py`:

```python
from MyNewDevice import MyNewDevice

DeviceManager.DEVICE_REGISTRY['MyNewDevice'] = MyNewDevice
```

Or in code:

```python
DeviceManager.register_device_type('MyNewDevice', MyNewDevice)
```

## Adding New Transport Layers

1. Create a class inheriting from `TransportLayer` in `transport_layers.py`
2. Implement: `connect()`, `disconnect()`, `write()`, `read()`, `query()`
3. Add to `TransportFactory.create_transport()` method

## Error Handling

All transport operations include error handling. Check return values:

```python
if ea_load.connect():
    print("Connected successfully")
else:
    print("Connection failed")
```

## Thread Safety

This framework is not thread-safe by default. For multi-threaded applications, add appropriate locking mechanisms.

## License

MIT License - feel free to use and modify as needed.

## Contributing

When adding new device types:
1. Follow the existing pattern
2. Use pythonic properties with getters/setters
3. Implement all abstract methods from BaseDevice
4. Add comprehensive docstrings
5. Update configuration example in config.json