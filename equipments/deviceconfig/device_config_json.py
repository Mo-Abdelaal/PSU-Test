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
    },
    "ea_load_2": {
      "type": "EA_Load",
      "transport": "ethernet",
      "connection_params": {
        "host": "192.168.1.101",
        "port": 5025
      },
      "enabled": true
    },
    "grid_sim_1": {
      "type": "GridSim",
      "transport": "ethernet",
      "connection_params": {
        "host": "192.168.1.200",
        "port": 9221
      },
      "enabled": true
    },
    "power_supply_1": {
      "type": "PowerSupply",
      "transport": "serial",
      "connection_params": {
        "port": "COM3",
        "baudrate": 9600,
        "timeout": 2
      },
      "enabled": false
    },
    "multimeter_1": {
      "type": "Multimeter",
      "transport": "usb",
      "connection_params": {
        "vendor_id": "0x1234",
        "product_id": "0x5678"
      },
      "enabled": true
    }
  }
}