
import time
import board
import adafruit_tca9548a
from adafruit_apds9960.apds9960 import APDS9960

# Raspberry Pi I2C
i2c = board.I2C()

# TCA9548A Multiplexer
tca = adafruit_tca9548a.TCA9548A(i2c)

# Connected channels
CHANNELS = [0, 1, 6, 7]

sensors = {}

# Initialize APDS9960 sensors
for ch in CHANNELS:
    try:
        sensor = APDS9960(tca[ch])
        sensor.enable_proximity = True

        sensors[ch] = sensor
        print(f"Channel {ch}: Connected")

    except Exception as e:
        print(f"Channel {ch}: ERROR - {e}")

print("\nProximity Test Started")
print("Press Ctrl+C to stop.\n")

try:
    while True:
        readings = []

        for ch in CHANNELS:
            if ch in sensors:
                try:
                    value = sensors[ch].proximity
                    readings.append(
                        f"CH{ch}: {value:3d}"
                    )
                except Exception as e:
                    readings.append(
                        f"CH{ch}: ERROR ({e})"
                    )
            else:
                readings.append(f"CH{ch}: NOT CONNECTED")

        print(" | ".join(readings))
        time.sleep(0.5)

except KeyboardInterrupt:
    print("\nTest stopped.")

