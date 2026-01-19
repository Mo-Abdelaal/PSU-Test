"""
Grid Simulator Device Class
Example implementation for AC grid simulator
"""

from device import BaseDevice
from transport_layers import TransportLayer


class GridSim(BaseDevice):
    """Grid Simulator for AC power testing"""
    
    def __init__(self, name: str, transport: TransportLayer):
        super().__init__(name, transport)
        
        # Internal storage
        self._voltage = 0.0
        self._frequency = 60.0
        self._phase = 0.0
    
    def _on_connect(self):
        """Initialize device after connection"""
        print(f"{self.name}: Grid Simulator connected")
    
    def _on_disconnect(self):
        """Cleanup before disconnection"""
        print(f"{self.name}: Grid Simulator disconnecting")
    
    def get_identity(self) -> str:
        """Get device identification"""
        return self.query("*IDN?")
    
    # ===== VOLTAGE CONTROL =====
    @property
    def voltage(self) -> float:
        """Get AC voltage setpoint"""
        response = self.query("VOLT?")
        if response:
            self._voltage = float(response)
        return self._voltage
    
    @voltage.setter
    def voltage(self, value: float):
        """Set AC voltage"""
        self.write(f"VOLT {value}")
        self._voltage = value
    
    # ===== FREQUENCY CONTROL =====
    @property
    def frequency(self) -> float:
        """Get frequency setpoint"""
        response = self.query("FREQ?")
        if response:
            self._frequency = float(response)
        return self._frequency
    
    @frequency.setter
    def frequency(self, value: float):
        """Set frequency"""
        self.write(f"FREQ {value}")
        self._frequency = value
    
    # ===== PHASE CONTROL =====
    @property
    def phase(self) -> float:
        """Get phase angle"""
        response = self.query("PHAS?")
        if response:
            self._phase = float(response)
        return self._phase
    
    @phase.setter
    def phase(self, value: float):
        """Set phase angle"""
        self.write(f"PHAS {value}")
        self._phase = value
    
    # ===== UTILITY METHODS =====
    def set_output_state(self, state: bool):
        """Enable or disable AC output"""
        cmd = "OUTP ON" if state else "OUTP OFF"
        self.write(cmd)
    
    def get_output_state(self) -> bool:
        """Get output state"""
        response = self.query("OUTP?")
        return response == "1" if response else False
    
    def set_waveform(self, waveform: str):
        """
        Set output waveform
        waveform: 'SIN' (sine), 'SQU' (square), 'TRI' (triangle)
        """
        valid_waveforms = ['SIN', 'SQU', 'TRI']
        if waveform.upper() not in valid_waveforms:
            raise ValueError(f"Invalid waveform. Must be one of {valid_waveforms}")
        self.write(f"FUNC {waveform.upper()}")
    
    def measure_voltage(self) -> float:
        """Measure actual output voltage"""
        response = self.query("MEAS:VOLT?")
        return float(response) if response else 0.0
    
    def measure_current(self) -> float:
        """Measure actual output current"""
        response = self.query("MEAS:CURR?")
        return float(response) if response else 0.0
    
    def measure_power(self) -> float:
        """Measure actual output power"""
        response = self.query("MEAS:POW?")
        return float(response) if response else 0.0