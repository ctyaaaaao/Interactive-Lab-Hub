
import time
import statistics
import board
import adafruit_tca9548a
import adafruit_vcnl4040
from adafruit_apds9960.apds9960 import APDS9960

# ============================================================
# CONFIGURATION
# ============================================================


CONFIG = {
    0: {
        "name": "Chopsticks",
        "type": "apds9960",
        "pickup": 81,
        "return": 150,
    },
    1: {
        "name": "Knife",
        "type": "apds9960",
        "pickup": 68,
        "return": 126,
    },
    5: {
        "name": "Spatula",
        "type": "apds9960",
        "pickup": 83,
        "return": 155,
    },
    6: {
        "name": "Salt Shaker",
        "type": "apds9960",
        "pickup": 80,
        "return": 160,
    },
    7: {
        "name": "Pepper Grinder",
        "type": "vcnl4040",
        "pickup": 120,
        "return": 300,
    },
}

SAMPLE_INTERVAL = 0.15
DEBOUNCE_COUNT = 3
DEBUG_INTERVAL = 1.0

# ============================================================
# INITIALIZATION
# ============================================================

i2c = board.I2C()
tca = adafruit_tca9548a.TCA9548A(i2c)

sensors = {}
states = {}
candidates = {}
counts = {}

print("\n=== SENSOR CONNECTION STATUS ===")

for ch, config in CONFIG.items():
    try:
        if config["type"] == "vcnl4040":
            sensor = adafruit_vcnl4040.VCNL4040(tca[ch])
        else:
            sensor = APDS9960(tca[ch])
            sensor.enable_proximity = True

        sensors[ch] = sensor
        print(f"CH{ch} | {config['name']}: Connected")

    except Exception as e:
        print(f"CH{ch} | Connection ERROR: {e}")


def read_value(ch):
    return sensors[ch].proximity


def stable_reading(ch, samples=5):
    values = []
    for _ in range(samples):
        values.append(read_value(ch))
        time.sleep(0.05)
    return statistics.median(values)


# ============================================================
# INITIAL STATES
# ============================================================

print("\n=== INITIAL UTENSIL STATES ===")

# Allow sensors to settle
time.sleep(1)

for ch, config in CONFIG.items():
    if ch not in sensors:
        continue

    if config["pickup"] is None:
        print(
            f"CH{ch} | {config['name']}: "
            "Diagnostic mode"
        )
        continue

    try:
        value = stable_reading(ch)

        # Start from measured state, not assumed state
        midpoint = (
            config["pickup"] + config["return"]
        ) / 2

        states[ch] = value >= midpoint
        candidates[ch] = None
        counts[ch] = 0

        status = "Present" if states[ch] else "Removed"

        print(
            f"CH{ch} | {config['name']}: "
            f"{status} (Reading: {value:.0f})"
        )

    except Exception as e:
        print(f"CH{ch} | Initialization ERROR: {e}")


# ============================================================
# DETECTION
# ============================================================

print("\n=== UTENSIL DETECTION STARTED ===")
print("Press Ctrl+C to stop.\n")

last_debug = time.monotonic()

try:
    while True:
        debug_values = {}

        for ch, config in CONFIG.items():
            if ch not in sensors:
                continue

            try:
                value = read_value(ch)

                # Channels without valid thresholds:
                # Monitor raw proximity only
                if config["pickup"] is None:
                    debug_values[ch] = value
                    continue

                if ch not in states:
                    continue

                current_state = states[ch]

                # Hysteresis
                if current_state:
                    observed = (
                        False
                        if value <= config["pickup"]
                        else True
                    )
                else:
                    observed = (
                        True
                        if value >= config["return"]
                        else False
                    )

                # Debounce
                if observed != current_state:
                    if candidates[ch] == observed:
                        counts[ch] += 1
                    else:
                        candidates[ch] = observed
                        counts[ch] = 1

                    if counts[ch] >= DEBOUNCE_COUNT:
                        states[ch] = observed
                        candidates[ch] = None
                        counts[ch] = 0

                        timestamp = time.strftime("%H:%M:%S")

                        event = (
                            "returned"
                            if observed
                            else "picked up"
                        )

                        print(
                            f"[{timestamp}] "
                            f"{config['name']} {event} "
                            f"(CH{ch})",
                            flush=True
                        )
                else:
                    candidates[ch] = None
                    counts[ch] = 0

            except Exception as e:
                print(f"CH{ch} reading ERROR: {e}")

        # Print diagnostic values once per second
        now = time.monotonic()

        if now - last_debug >= DEBUG_INTERVAL:
            if debug_values:
                details = " | ".join(
                    f"CH{ch} {CONFIG[ch]['name']}: {value}"
                    for ch, value in debug_values.items()
                )
                print(f"[DEBUG] {details}", flush=True)

            last_debug = now

        time.sleep(SAMPLE_INTERVAL)

except KeyboardInterrupt:
    print("\nUtensil detection stopped.")

finally:
    print("\n=== FINAL UTENSIL STATES ===")

    for ch, present in states.items():
        status = "Present" if present else "Removed"
        print(f"{CONFIG[ch]['name']}: {status}")
