"""
Transport Layer Implementations
Supports: Serial, USB, Ethernet, PyVISA
"""

import socket
import serial
from abc import ABC, abstractmethod
from typing import Optional, Any


class TransportLayer(ABC):
    """Base class for all transport layers"""
    
    def __init__(self, **kwargs):
        self.connection = None
        self.is_connected = False
    
    @abstractmethod
    def connect(self) -> bool:
        """Establish connection"""
        pass
    
    @abstractmethod
    def disconnect(self) -> bool:
        """Close connection"""
        pass
    
    @abstractmethod
    def write(self, data: str) -> bool:
        """Write data to device"""
        pass
    
    @abstractmethod
    def read(self, size: Optional[int] = None) -> str:
        """Read data from device"""
        pass
    
    @abstractmethod
    def query(self, command: str) -> str:
        """Write and read in one operation"""
        pass


class SerialTransport(TransportLayer):
    """Serial port communication"""
    
    def __init__(self, port: str, baudrate: int = 9600, timeout: float = 1.0, **kwargs):
        super().__init__()
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.bytesize = kwargs.get('bytesize', serial.EIGHTBITS)
        self.parity = kwargs.get('parity', serial.PARITY_NONE)
        self.stopbits = kwargs.get('stopbits', serial.STOPBITS_ONE)
    
    def connect(self) -> bool:
        try:
            self.connection = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                timeout=self.timeout,
                bytesize=self.bytesize,
                parity=self.parity,
                stopbits=self.stopbits
            )
            self.is_connected = True
            return True
        except Exception as e:
            print(f"Serial connection error: {e}")
            return False
    
    def disconnect(self) -> bool:
        if self.connection:
            self.connection.close()
            self.is_connected = False
        return True
    
    def write(self, data: str) -> bool:
        try:
            if not data.endswith('\n'):
                data += '\n'
            self.connection.write(data.encode())
            return True
        except Exception as e:
            print(f"Serial write error: {e}")
            return False
    
    def read(self, size: Optional[int] = None) -> str:
        try:
            if size:
                response = self.connection.read(size)
            else:
                response = self.connection.readline()
            return response.decode().strip()
        except Exception as e:
            print(f"Serial read error: {e}")
            return ""
    
    def query(self, command: str) -> str:
        self.write(command)
        return self.read()


class EthernetTransport(TransportLayer):
    """TCP/IP Ethernet communication"""
    
    def __init__(self, host: str, port: int, timeout: float = 5.0, **kwargs):
        super().__init__()
        self.host = host
        self.port = port
        self.timeout = timeout
        self.buffer_size = kwargs.get('buffer_size', 4096)
    
    def connect(self) -> bool:
        try:
            self.connection = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.connection.settimeout(self.timeout)
            self.connection.connect((self.host, self.port))
            self.is_connected = True
            return True
        except Exception as e:
            print(f"Ethernet connection error: {e}")
            return False
    
    def disconnect(self) -> bool:
        if self.connection:
            self.connection.close()
            self.is_connected = False
        return True
    
    def write(self, data: str) -> bool:
        try:
            if not data.endswith('\n'):
                data += '\n'
            self.connection.sendall(data.encode())
            return True
        except Exception as e:
            print(f"Ethernet write error: {e}")
            return False
    
    def read(self, size: Optional[int] = None) -> str:
        try:
            recv_size = size if size else self.buffer_size
            response = self.connection.recv(recv_size)
            return response.decode().strip()
        except Exception as e:
            print(f"Ethernet read error: {e}")
            return ""
    
    def query(self, command: str) -> str:
        self.write(command)
        return self.read()


class USBTransport(TransportLayer):
    """USB communication using PyUSB"""
    
    def __init__(self, vendor_id: str, product_id: str, **kwargs):
        super().__init__()
        self.vendor_id = int(vendor_id, 16) if isinstance(vendor_id, str) else vendor_id
        self.product_id = int(product_id, 16) if isinstance(product_id, str) else product_id
        self.endpoint_in = kwargs.get('endpoint_in', 0x81)
        self.endpoint_out = kwargs.get('endpoint_out', 0x01)
    
    def connect(self) -> bool:
        try:
            import usb.core
            import usb.util
            
            self.connection = usb.core.find(
                idVendor=self.vendor_id,
                idProduct=self.product_id
            )
            
            if self.connection is None:
                raise ValueError("USB device not found")
            
            # Detach kernel driver if necessary
            if self.connection.is_kernel_driver_active(0):
                self.connection.detach_kernel_driver(0)
            
            self.connection.set_configuration()
            self.is_connected = True
            return True
        except Exception as e:
            print(f"USB connection error: {e}")
            return False
    
    def disconnect(self) -> bool:
        if self.connection:
            import usb.util
            usb.util.dispose_resources(self.connection)
            self.is_connected = False
        return True
    
    def write(self, data: str) -> bool:
        try:
            self.connection.write(self.endpoint_out, data.encode())
            return True
        except Exception as e:
            print(f"USB write error: {e}")
            return False
    
    def read(self, size: Optional[int] = None) -> str:
        try:
            read_size = size if size else 64
            response = self.connection.read(self.endpoint_in, read_size)
            return response.tobytes().decode().strip()
        except Exception as e:
            print(f"USB read error: {e}")
            return ""
    
    def query(self, command: str) -> str:
        self.write(command)
        return self.read()


class PyVISATransport(TransportLayer):
    """PyVISA communication (supports GPIB, USB, Ethernet via VISA)"""
    
    def __init__(self, resource_name: str, timeout: int = 5000, **kwargs):
        super().__init__()
        self.resource_name = resource_name
        self.timeout = timeout
        self.rm = None
    
    def connect(self) -> bool:
        try:
            import pyvisa
            self.rm = pyvisa.ResourceManager()
            self.connection = self.rm.open_resource(self.resource_name)
            self.connection.timeout = self.timeout
            self.is_connected = True
            return True
        except Exception as e:
            print(f"PyVISA connection error: {e}")
            return False
    
    def disconnect(self) -> bool:
        if self.connection:
            self.connection.close()
        if self.rm:
            self.rm.close()
        self.is_connected = False
        return True
    
    def write(self, data: str) -> bool:
        try:
            self.connection.write(data)
            return True
        except Exception as e:
            print(f"PyVISA write error: {e}")
            return False
    
    def read(self, size: Optional[int] = None) -> str:
        try:
            return self.connection.read().strip()
        except Exception as e:
            print(f"PyVISA read error: {e}")
            return ""
    
    def query(self, command: str) -> str:
        try:
            return self.connection.query(command).strip()
        except Exception as e:
            print(f"PyVISA query error: {e}")
            return ""


# Factory for creating transport layers
class TransportFactory:
    """Factory to create appropriate transport layer"""
    
    @staticmethod
    def create_transport(transport_type: str, **kwargs) -> TransportLayer:
        transport_map = {
            'serial': SerialTransport,
            'ethernet': EthernetTransport,
            'usb': USBTransport,
            'pyvisa': PyVISATransport
        }
        
        transport_class = transport_map.get(transport_type.lower())
        if not transport_class:
            raise ValueError(f"Unknown transport type: {transport_type}")
        
        return transport_class(**kwargs)