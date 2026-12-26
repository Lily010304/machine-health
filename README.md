# machine-health

Early warning for industrial machines that **says why** it is worried and how long is left.
A plain alarm ("sensor 3 high") is ignored by plant staff; an alert that names the sensor and the
trend gets acted on.

```bash
python -m machhealth                       # healthy machine vs one with a fault starting at hour 350
python -m unittest discover -s tests       # 8 tests, no dependencies
```

Example output:
`ALERT at hour 388: vibration_mm_s is 3.6x its normal spread above normal. At this trend the failure level is reached in about 70.9 hours.`
(The fault started at hour 350, so it was caught 38 hours in.)

## How it works (`machhealth/detect.py`)
1. The first 200 hours define "normal" for each sensor using the median and MAD, so a spike during
   training does not poison the baseline.
2. Each reading becomes a z-score, clipped at +-6 so one wild reading cannot dominate, then smoothed (EWMA).
3. An alert needs the smoothed score above 3 for 6 hours in a row. Single spikes are ignored (tested).
4. The alert names the two sensors that moved most and the direction.
5. A straight-line fit over the last 48 hours of the health index estimates the hours until the failure level.

## Data
`sim.py` generates **simulated** readings (temperature, vibration, pressure, rpm) with an optional fault, so the
repo runs with nothing to download. To use real data, pass any list of dicts with an `hour` field and one
key per sensor to `analyse()`.

Tests cover: 20 clean runs with no false alarm, 10 faulty runs all caught after the fault starts, the right
sensors named, spike immunity in both the training window and live data.
