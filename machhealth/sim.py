"""Synthetic sensor data for one machine (clearly simulated). A fault makes vibration and temperature drift upward."""
import random
SENSORS = {"temperature_c": (72.0, 1.2), "vibration_mm_s": (2.1, 0.15), "pressure_bar": (6.0, 0.08), "rpm": (1480.0, 9.0)}
def make_run(hours=600, fault_at=None, seed=1):
    rnd = random.Random(seed)
    rows = []
    for h in range(hours):
        row = {"hour": h}
        for name, (mu, sd) in SENSORS.items():
            v = rnd.gauss(mu, sd)
            if fault_at is not None and h >= fault_at:
                k = (h - fault_at) / 100          # grows over time
                if name == "vibration_mm_s": v += 1.8 * k
                if name == "temperature_c": v += 4.0 * k
            row[name] = v
        rows.append(row)
    return rows
