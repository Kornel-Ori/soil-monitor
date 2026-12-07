import time
from smbus2 import SMBus

ADDRESS = 0x48
BUS_NUMBER = 1

# AIN0, +/- 4.096V, single-shot, 128 samples/second
CONFIG = 0xC383

with SMBus(BUS_NUMBER) as bus:
    print("ADS1115 connected!")

    while True:
        # Start a fresh conversion
        bus.write_i2c_block_data(
            ADDRESS,
            0x01,
            [(CONFIG >> 8) & 0xFF, CONFIG & 0xFF]
        )

        # Allow conversion to complete
        time.sleep(0.02)

        # Read conversion register
        data = bus.read_i2c_block_data(ADDRESS, 0x00, 2)

        raw_value = (data[0] << 8) | data[1]

        if raw_value >= 32768:
            raw_value -= 65536

        voltage = raw_value * 4.096 / 32768

        print(
            f"Raw value: {raw_value}, "
            f"Voltage: {voltage:.3f} V"
        )

        time.sleep(1)
