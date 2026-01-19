"""
Device Manager
Handles device configuration, creation, and lifecycle management
"""

import json
from typing import Dict, List, Optional, Type
from pathlib import Path

from device import BaseDevice
from transport_layers import TransportFactory, TransportLayer
from EA_Load import EA_Load
from GridSim import GridSim


class DeviceManager:
    """Manages multiple devices with different transport layers"""
    
    # Registry of available device types
    DEVICE_REGISTRY: Dict[str, Type[BaseDevice]] = {
        'EA_Load': EA_Load,
        'GridSim': GridSim,
        # Add more device types here as you create them
        # 'PowerSupply': PowerSupply,
        # 'Multimeter': Multimeter,
    }
    
    def __init__(self, config_path: str = "config.json"):
        self.config_path = config_path
        self.devices: Dict[str, BaseDevice] = {}
        self.config: Dict = {}
    
    def load_config(self) -> bool:
        """Load device configuration from JSON file"""
        try:
            with open(self.config_path, 'r') as f:
                self.config = json.load(f)
            print(f"Configuration loaded from {self.config_path}")
            return True
        except FileNotFoundError:
            print(f"Error: Configuration file '{self.config_path}' not found")
            return False
        except json.JSONDecodeError as e:
            print(f"Error: Invalid JSON in configuration file: {e}")
            return False
    
    def save_config(self) -> bool:
        """Save current configuration to JSON file"""
        try:
            with open(self.config_path, 'w') as f:
                json.dump(self.config, f, indent=2)
            print(f"Configuration saved to {self.config_path}")
            return True
        except Exception as e:
            print(f"Error saving configuration: {e}")
            return False
    
    def create_device(self, device_key: str) -> Optional[BaseDevice]:
        """Create a single device from configuration"""
        if device_key not in self.config.get('devices', {}):
            print(f"Error: Device '{device_key}' not found in configuration")
            return None
        
        device_config = self.config['devices'][device_key]
        
        # Check if device is enabled
        if not device_config.get('enabled', True):
            print(f"Device '{device_key}' is disabled in configuration")
            return None
        
        # Get device type
        device_type = device_config.get('type')
        if device_type not in self.DEVICE_REGISTRY:
            print(f"Error: Unknown device type '{device_type}'")
            print(f"Available types: {list(self.DEVICE_REGISTRY.keys())}")
            return None
        
        # Create transport layer
        transport_type = device_config.get('transport')
        connection_params = device_config.get('connection_params', {})
        
        try:
            transport = TransportFactory.create_transport(
                transport_type,
                **connection_params
            )
        except Exception as e:
            print(f"Error creating transport for '{device_key}': {e}")
            return None
        
        # Create device instance
        device_class = self.DEVICE_REGISTRY[device_type]
        device = device_class(name=device_key, transport=transport)
        
        return device
    
    def connect_device(self, device_key: str) -> bool:
        """Create and connect to a specific device"""
        # Check if already connected
        if device_key in self.devices:
            print(f"Device '{device_key}' already exists")
            return self.devices[device_key].is_connected
        
        # Create device
        device = self.create_device(device_key)
        if not device:
            return False
        
        # Connect to device
        if device.connect():
            self.devices[device_key] = device
            print(f"Successfully connected to '{device_key}'")
            return True
        else:
            print(f"Failed to connect to '{device_key}'")
            return False
    
    def connect_devices(self, device_keys: List[str]) -> Dict[str, bool]:
        """Connect to multiple devices"""
        results = {}
        for key in device_keys:
            results[key] = self.connect_device(key)
        return results
    
    def connect_all_enabled(self) -> Dict[str, bool]:
        """Connect to all enabled devices in configuration"""
        enabled_devices = [
            key for key, config in self.config.get('devices', {}).items()
            if config.get('enabled', True)
        ]
        return self.connect_devices(enabled_devices)
    
    def disconnect_device(self, device_key: str) -> bool:
        """Disconnect a specific device"""
        if device_key not in self.devices:
            print(f"Device '{device_key}' not found")
            return False
        
        device = self.devices[device_key]
        if device.disconnect():
            del self.devices[device_key]
            print(f"Disconnected from '{device_key}'")
            return True
        return False
    
    def disconnect_all(self) -> Dict[str, bool]:
        """Disconnect all devices"""
        results = {}
        device_keys = list(self.devices.keys())
        for key in device_keys:
            results[key] = self.disconnect_device(key)
        return results
    
    def get_device(self, device_key: str) -> Optional[BaseDevice]:
        """Get a device instance by key"""
        return self.devices.get(device_key)
    
    def list_devices(self) -> List[str]:
        """List all connected devices"""
        return list(self.devices.keys())
    
    def list_configured_devices(self) -> List[str]:
        """List all devices in configuration"""
        return list(self.config.get('devices', {}).keys())
    
    def get_device_info(self, device_key: str) -> Optional[Dict]:
        """Get information about a device"""
        if device_key not in self.config.get('devices', {}):
            return None
        
        config_info = self.config['devices'][device_key].copy()
        
        if device_key in self.devices:
            device = self.devices[device_key]
            config_info['connected'] = device.is_connected
            config_info['instance'] = str(device)
        else:
            config_info['connected'] = False
        
        return config_info
    
    def __enter__(self):
        """Context manager entry"""
        self.load_config()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - disconnect all devices"""
        self.disconnect_all()
    
    @classmethod
    def register_device_type(cls, device_type_name: str, device_class: Type[BaseDevice]):
        """Register a new device type"""
        cls.DEVICE_REGISTRY[device_type_name] = device_class
        print(f"Registered device type: {device_type_name}")