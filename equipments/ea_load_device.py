"""
EA Electronic Load Device Class
Implements specific functionality for EA-PSI series electronic loads
"""

from device import BaseDevice
from transport_layers import TransportLayer
from typing import Optional


class EA_Load(BaseDevice):
    """EA Electronic Load with setpoints and protection values"""
    
    def __init__(self, name: str, transport: TransportLayer):
        super().__init__(name, transport)
        
        # Internal storage for cached values
        self._voh_dc_ref = 0.0
        self._curr_dc_ref = 0.0
        self._pwr_dc_ref = 0.0
        
        self._voh_dc_actual = 0.0
        self._curr_dc_actual = 0.0
        self._pwr_dc_actual = 0.0
        
        self._over_volt = 0.0
        self._over_curr = 0.0
        self._over_pwr = 0.0
    
    def _on_connect(self):
        """Initialize device after connection"""
        print(f"{self.name}: EA Load connected")
        # You can add initialization commands here
        # self.write("*RST")  # Reset device
        # self.write("*CLS")  # Clear status
    
    def _on_disconnect(self):
        """Cleanup before disconnection"""
        print(f"{self.name}: EA Load disconnecting")
        # You can add cleanup commands here
        # self.set_output_state(False)
    
    def get_identity(self) -> str:
        """Get device identification"""
        return self.query("*IDN?")
    
    # ===== VOLTAGE SETPOINT =====
    @property
    def VOH_DC_REF(self) -> float:
        """Get voltage setpoint reference"""
        response = self.query("VOLT?")
        if response:
            self._voh_dc_ref = float(response)
        return self._voh_dc_ref
    
    @VOH_DC_REF.setter
    def VOH_DC_REF(self, value: float):
        """Set voltage setpoint reference"""
        self.write(f"VOLT {value}")
        self._voh_dc_ref = value
    
    # ===== CURRENT SETPOINT =====
    @property
    def Curr_DC_REF(self) -> float:
        """Get current setpoint reference"""
        response = self.query("CURR?")
        if response:
            self._curr_dc_ref = float(response)
        return self._curr_dc_ref
    
    @Curr_DC_REF.setter
    def Curr_DC_REF(self, value: float):
        """Set current setpoint reference"""
        self.write(f"CURR {value}")
        self._curr_dc_ref = value
    
    # ===== POWER SETPOINT =====
    @property
    def PWR_DC_REF(self) -> float:
        """Get power setpoint reference"""
        response = self.query("POW?")
        if response:
            self._pwr_dc_ref = float(response)
        return self._pwr_dc_ref
    
    @PWR_DC_REF.setter
    def PWR_DC_REF(self, value: float):
        """Set power setpoint reference"""
        self.write(f"POW {value}")
        self._pwr_dc_ref = value
    
    # ===== VOLTAGE ACTUAL READING =====
    @property
    def VOH_DC_ACTUAL(self) -> float:
        """Get actual voltage measurement"""
        response = self.query("MEAS:VOLT?")
        if response:
            self._voh_dc_actual = float(response)
        return self._voh_dc_actual
    
    # ===== CURRENT ACTUAL READING =====
    @property
    def Curr_DC_ACTUAL(self) -> float:
        """Get actual current measurement"""
        response = self.query("MEAS:CURR?")
        if response:
            self._curr_dc_actual = float(response)
        return self._curr_dc_actual
    
    # ===== POWER ACTUAL READING =====
    @property
    def PWR_DC_ACTUAL(self) -> float:
        """Get actual power measurement"""
        response = self.query("MEAS:POW?")
        if response:
            self._pwr_dc_actual = float(response)
        return self._pwr_dc_actual
    
    # ===== OVERVOLTAGE PROTECTION =====
    @property
    def OVER_Volt(self) -> float:
        """Get overvoltage protection level"""
        response = self.query("VOLT:PROT?")
        if response:
            self._over_volt = float(response)
        return self._over_volt
    
    @OVER_Volt.setter
    def OVER_Volt(self, value: float):
        """Set overvoltage protection level"""
        self.write(f"VOLT:PROT {value}")
        self._over_volt = value
    
    # ===== OVERCURRENT PROTECTION =====
    @property
    def OVER_Curr(self) -> float:
        """Get overcurrent protection level"""
        response = self.query("CURR:PROT?")
        if response:
            self._over_curr = float(response)
        return self._over_curr
    
    @OVER_Curr.setter
    def OVER_Curr(self, value: float):
        """Set overcurrent protection level"""
        self.write(f"CURR:PROT {value}")
        self._over_curr = value
    
    # ===== OVERPOWER PROTECTION =====
    @property
    def OVER_Pwr(self) -> float:
        """Get overpower protection level"""
        response = self.query("POW:PROT?")
        if response:
            self._over_pwr = float(response)
        return self._over_pwr
    
    @OVER_Pwr.setter
    def OVER_Pwr(self, value: float):
        """Set overpower protection level"""
        self.write(f"POW:PROT {value}")
        self._over_pwr = value
    
    # ===== ADDITIONAL UTILITY METHODS =====
    def set_output_state(self, state: bool):
        """Enable or disable output"""
        cmd = "OUTP ON" if state else "OUTP OFF"
        self.write(cmd)
    
    def get_output_state(self) -> bool:
        """Get output state"""
        response = self.query("OUTP?")
        return response == "1" if response else False
    
    def set_mode(self, mode: str):
        """
        Set operating mode
        mode: 'CURR' (current), 'VOLT' (voltage), 'POW' (power), 'RES' (resistance)
        """
        valid_modes = ['CURR', 'VOLT', 'POW', 'RES']
        if mode.upper() not in valid_modes:
            raise ValueError(f"Invalid mode. Must be one of {valid_modes}")
        self.write(f"FUNC {mode.upper()}")
    
    def get_mode(self) -> str:
        """Get current operating mode"""
        return self.query("FUNC?")
    
    def clear_protection(self):
        """Clear protection status"""
        self.write("PROT:CLE")
    
    def get_all_measurements(self) -> dict:
        """Get all measurements at once"""
        return {
            'voltage': self.VOH_DC_ACTUAL,
            'current': self.Curr_DC_ACTUAL,
            'power': self.PWR_DC_ACTUAL
        }
    
    def get_all_setpoints(self) -> dict:
        """Get all setpoints"""
        return {
            'voltage': self.VOH_DC_REF,
            'current': self.Curr_DC_REF,
            'power': self.PWR_DC_REF
        }
    
    def get_all_protections(self) -> dict:
        """Get all protection levels"""
        return {
            'overvoltage': self.OVER_Volt,
            'overcurrent': self.OVER_Curr,
            'overpower': self.OVER_Pwr
        }