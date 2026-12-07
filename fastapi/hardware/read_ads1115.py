
import time
from smbus2 import SMBus, i2c_msg

ADDRESS = 0x48
BUS_NUMBER = 1
CONFIG = 0xC383

# Provisional calibration values
DRY_VOLTAGE = 0.600
WET_VOLTAGE = 0.120


def read_voltage(bus):
    # Start ADS1115 conversion
    config_write = i2c_msg.write(
        ADDRESS,
        [0x01, (CONFIG >> 8) & 0xFF, CONFIG & 0xFF]
    )
    bus.i2c_rdwr(config_write)

    time.sleep(0.02)

    # Read conversion register
    pointer = i2c_msg.write(ADDRESS, [0x00])
    read = i2c_msg.read(ADDRESS, 2)
    bus.i2c_rdwr(pointer, read)

    data = list(read)
    raw_value = (data[0] << 8) | data[1]

    if raw_value >= 32768:
        raw_value -= 65536

    voltage = raw_value * 4.096 / 32768

    return voltage


def calculate_moisture(voltage):
    moisture = (
        (DRY_VOLTAGE - voltage)
        / (DRY_VOLTAGE - WET_VOLTAGE)
    ) * 100

    return max(0, min(100, moisture))


with SMBus(BUS_NUMBER) as bus:
    print("Soil Monitor sensor started!")

    while True:
        voltage = read_voltage(bus)
        moisture = calculate_moisture(voltage)

        print(
            f"Voltage: {voltage:.3f} V | "
            f"Moisture: {moisture:.1f}%"
        )

        time.sleep(5)
