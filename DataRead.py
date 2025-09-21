import struct
from pymodbus.client.sync import ModbusTcpClient

IP_ADDRESS = '192.168.7.198'
PORT = 502
UNIT_ID = 1 

REGISTER_MAP = {
    0x01: "Voltage_A_N",
    0x03: "Voltage_B_N",
    0x05: "Voltage_C_N",
    0x07: "Voltage_A_B",
    0x09: "Voltage_B_C",
    0x0B: "Voltage_C_A",
    0x0D: "Current_A",
    0x0F: "Current_B",
    0x11: "Current_C",
    0x13: "Apparent_Power_A",
    0x15: "Apparent_Power_B",
    0x17: "Apparent_Power_C",
    0x19: "Active_Power_A",
    0x1B: "Active_Power_B",
    0x1D: "Active_Power_C",
    0x37: "Frequency",
    0x3F: "Total_Apparent_Power",
    0x41: "Total_Active_Power",
    0x43: "Total_Reactive_Power",

    0x45: "Total_Power_Factor",      # 32-bit float
    0xCD: "Active_Energy_OnPeak",    # 64-bit integer (Wh)
    0xCF: "Active_Energy_OffPeak"    # 64-bit integer (Wh)
}

def read_measurements():
    client = ModbusTcpClient(IP_ADDRESS, port=PORT)
    data = {}
    if client.connect():
        for reg, name in REGISTER_MAP.items():
            try:
                # 👉 Energy registers need 4 words (64-bit)
                if "Energy" in name:
                    response = client.read_holding_registers(reg, 4, unit=UNIT_ID)
                    if response.isError() or not hasattr(response, 'registers') or len(response.registers) < 4:
                        data[name] = None
                        continue
                    raw = response.registers
                    # Combine 4 registers into 64-bit
                    val = (raw[0] << 48) | (raw[1] << 32) | (raw[2] << 16) | raw[3]
                    # Convert Wh → kWh
                    data[name] = val / 1000.0
                else:
                    # Default: 32-bit float (2 registers)
                    response = client.read_holding_registers(reg, 2, unit=UNIT_ID)
                    if response.isError() or not hasattr(response, 'registers') or len(response.registers) < 2:
                        data[name] = None
                        continue
                    raw_hi, raw_lo = response.registers
                    raw_bytes = struct.pack('>HH', raw_hi, raw_lo)
                    val = struct.unpack('>f', raw_bytes)[0]
                    data[name] = val
            except Exception:
                data[name] = None
        client.close()
    else:
        for name in REGISTER_MAP.values():
            data[name] = None
    return data
