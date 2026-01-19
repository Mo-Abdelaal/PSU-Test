"""
Generic Base Device Class
All specific devices inherit from this class
"""

from abc import ABC, abstractmethod
from typing import Optional
from transport_layers import TransportLayer


class BaseDevice(ABC):
    """Base class for all devices"""
    
    def __init__(self, name: str, transport: TransportLayer):
        self._name = name
        self._transport = transport
        self._connected = False
    
    @property
    def name(self) -> str:
        """Get device name"""
        return self._name
    
    @property
    def is_connected(self) -> bool:
        """Check if device is connected"""
        return self._connected and self._transport.is_connected
    
    def connect(self) -> bool:
        """Connect to the device"""
        if self._transport.connect():
            self._connected = True
            self._on_connect()
            return True
        return False
    
    def disconnect(self) -> bool:
        """Disconnect from the device"""
        self._on_disconnect()
        self._connected = False
        return self._transport.disconnect()
    
    def write(self, command: str) -> bool:
        """Write command to device"""
        if not self.is_connected:
            print(f"{self.name}: Not connected")
            return False
        return self._transport.write(command)
    
    def read(self) -> str:
        """Read response from device"""
        if not self.is_connected:
            print(f"{self.name}: Not connected")
            return ""
        return self._transport.read()
    
    def query(self, command: str) -> str:
        """Send query and get response"""
        if not self.is_connected:
            print(f"{self.name}: Not connected")
            return ""
        return self._transport.query(command)
    
    @abstractmethod
    def _on_connect(self):
        """Called after successful connection - override for device initialization"""
        pass
    
    @abstractmethod
    def _on_disconnect(self):
        """Called before disconnection - override for cleanup"""
        pass
    
    @abstractmethod
    def get_identity(self) -> str:
        """Get device identification - must be implemented by child classes"""
        pass
    
    def __enter__(self):
        """Context manager entry"""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.disconnect()
    
    def __repr__(self):
        status = "connected" if self.is_connected else "disconnected"
        return f"{self.__class__.__name__}(name='{self.name}', status='{status}')"