import time
from smbus2 import SMBus

ADDRESS = 0x48
BUS_NUMBER = 1

with SMBus(BUS_NUMBER) as bus:
    print("ADS1115 connected!")

    # Configuration: AIN0, single-shot, +/- 4.096V
    config = 0xC383

    # Write configuration register
    bus.write_i2c_block_data(
        ADDRESS, 0x01,
        [(config >> 8) & 0xFF, config & 0xFF]
    )

    time.sleep(0.1)

    while True:
        # Read conversion register
        data = bus.read_i2c_block_data(ADDRESS, 0x00, 2)

        raw_value = (data[0] << 8) | data[1]

        if raw_value >= 32768:
            raw_value -= 65536

        voltage = raw_value * 4.096 / 32768

        print(f"Raw value: {raw_value}, Voltage: {voltage:.3f} V")

        time.sleep(1)