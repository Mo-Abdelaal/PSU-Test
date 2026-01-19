"""
Main Test File - Example Usage
Demonstrates how to use the device manager and devices
"""

from device_manager import DeviceManager
import time


def test_ea_load():
    """Test EA Load device"""
    print("\n" + "="*60)
    print("Testing EA Load")
    print("="*60)
    
    with DeviceManager("config.json") as manager:
        # Connect only to specific EA Load device
        if manager.connect_device('ea_load_1'):
            ea_load = manager.get_device('ea_load_1')
            
            # Get device identity
            print(f"\nDevice ID: {ea_load.get_identity()}")
            
            # Set voltage, current, and power setpoints
            print("\nSetting setpoints...")
            ea_load.VOH_DC_REF = 12.0
            ea_load.Curr_DC_REF = 5.0
            ea_load.PWR_DC_REF = 60.0
            
            # Read back setpoints
            print(f"Voltage Setpoint: {ea_load.VOH_DC_REF} V")
            print(f"Current Setpoint: {ea_load.Curr_DC_REF} A")
            print(f"Power Setpoint: {ea_load.PWR_DC_REF} W")
            
            # Set protection levels
            print("\nSetting protection levels...")
            ea_load.OVER_Volt = 15.0
            ea_load.OVER_Curr = 10.0
            ea_load.OVER_Pwr = 100.0
            
            # Read protection levels
            print(f"Overvoltage Protection: {ea_load.OVER_Volt} V")
            print(f"Overcurrent Protection: {ea_load.OVER_Curr} A")
            print(f"Overpower Protection: {ea_load.OVER_Pwr} W")
            
            # Set operating mode
            ea_load.set_mode('CURR')
            print(f"\nOperating Mode: {ea_load.get_mode()}")
            
            # Enable output
            ea_load.set_output_state(True)
            print(f"Output State: {'ON' if ea_load.get_output_state() else 'OFF'}")
            
            # Read actual measurements
            time.sleep(0.5)  # Wait for measurements to stabilize
            print("\nActual Measurements:")
            print(f"Voltage: {ea_load.VOH_DC_ACTUAL} V")
            print(f"Current: {ea_load.Curr_DC_ACTUAL} A")
            print(f"Power: {ea_load.PWR_DC_ACTUAL} W")
            
            # Get all measurements at once
            measurements = ea_load.get_all_measurements()
            print(f"\nAll Measurements: {measurements}")
            
            # Disable output
            ea_load.set_output_state(False)
            print(f"\nOutput disabled")


def test_grid_sim():
    """Test Grid Simulator device"""
    print("\n" + "="*60)
    print("Testing Grid Simulator")
    print("="*60)
    
    with DeviceManager("config.json") as manager:
        # Connect to grid simulator
        if manager.connect_device('grid_sim_1'):
            grid_sim = manager.get_device('grid_sim_1')
            
            # Get device identity
            print(f"\nDevice ID: {grid_sim.get_identity()}")
            
            # Configure AC parameters
            print("\nConfiguring AC output...")
            grid_sim.voltage = 230.0
            grid_sim.frequency = 50.0
            grid_sim.phase = 0.0
            
            # Read back settings
            print(f"Voltage: {grid_sim.voltage} V")
            print(f"Frequency: {grid_sim.frequency} Hz")
            print(f"Phase: {grid_sim.phase}°")
            
            # Set waveform
            grid_sim.set_waveform('SIN')
            
            # Enable output
            grid_sim.set_output_state(True)
            print(f"Output State: {'ON' if grid_sim.get_output_state() else 'OFF'}")
            
            # Measure output
            time.sleep(0.5)
            print("\nMeasurements:")
            print(f"Voltage: {grid_sim.measure_voltage()} V")
            print(f"Current: {grid_sim.measure_current()} A")
            print(f"Power: {grid_sim.measure_power()} W")
            
            # Disable output
            grid_sim.set_output_state(False)


def test_multiple_devices():
    """Test multiple devices simultaneously"""
    print("\n" + "="*60)
    print("Testing Multiple Devices")
    print("="*60)
    
    with DeviceManager("config.json") as manager:
        # Connect to specific devices
        devices_to_connect = ['ea_load_1', 'ea_load_2', 'grid_sim_1']
        results = manager.connect_devices(devices_to_connect)
        
        print("\nConnection Results:")
        for device_key, connected in results.items():
            status = "SUCCESS" if connected else "FAILED"
            print(f"  {device_key}: {status}")
        
        # Work with connected devices
        print("\nConnected Devices:")
        for device_key in manager.list_devices():
            device = manager.get_device(device_key)
            print(f"  - {device}")
            
            # Get device info
            info = manager.get_device_info(device_key)
            print(f"    Type: {info['type']}, Transport: {info['transport']}")


def test_all_enabled_devices():
    """Connect to all enabled devices from config"""
    print("\n" + "="*60)
    print("Testing All Enabled Devices")
    print("="*60)
    
    with DeviceManager("config.json") as manager:
        # Connect to all enabled devices
        results = manager.connect_all_enabled()
        
        print("\nConnection Results:")
        for device_key, connected in results.items():
            status = "SUCCESS" if connected else "FAILED"
            print(f"  {device_key}: {status}")
        
        # List all connected devices
        print(f"\nTotal Connected: {len(manager.list_devices())}")
        print("Devices:", manager.list_devices())


def test_context_manager():
    """Test using devices with context manager"""
    print("\n" + "="*60)
    print("Testing Context Manager")
    print("="*60)
    
    manager = DeviceManager("config.json")
    manager.load_config()
    manager.connect_device('ea_load_1')
    
    # Use device with context manager
    ea_load = manager.get_device('ea_load_1')
    
    if ea_load:
        with ea_load:  # Auto connects and disconnects
            print(f"Device: {ea_load}")
            print(f"Connected: {ea_load.is_connected}")
            # Do work with device here
        
        print(f"After context: Connected={ea_load.is_connected}")


def main():
    """Main test function"""
    print("\n" + "="*60)
    print("Device Communication Test Suite")
    print("="*60)
    
    # Run individual tests
    # Uncomment the tests you want to run
    
    test_ea_load()
    # test_grid_sim()
    # test_multiple_devices()
    # test_all_enabled_devices()
    # test_context_manager()
    
    print("\n" + "="*60)
    print("Tests Completed")
    print("="*60)


if __name__ == "__main__":
    main()