"""Drift detection with explanations.

1. The first `baseline_hours` readings define normal for each sensor (median and MAD, which ignore spikes).
2. Each reading becomes a z-score (clipped at +-6); an EWMA smooths it so one bad reading does not raise an alarm.
3. An alert needs the smoothed score above `alert_z` for `persist` hours in a row.
4. The alert names the sensors that moved most, in plain words, and estimates the hours left by
   extending the health-index trend to a failure level.
"""
import statistics
from dataclasses import dataclass

@dataclass
class Config:
    baseline_hours: int = 200
    alpha: float = 0.1       # EWMA weight of the newest reading
    alert_z: float = 3.0
    persist: int = 6
    failure_index: float = 8.0
    trend_window: int = 48
    clip_z: float = 6.0

def _baseline(values):
    med = statistics.median(values)
    mad = statistics.median(abs(v - med) for v in values) * 1.4826 or 1e-9
    return med, mad

def analyse(rows, sensors=None, cfg=Config()):
    sensors = sensors or [k for k in rows[0] if k != "hour"]
    base = {s: _baseline([r[s] for r in rows[:cfg.baseline_hours]]) for s in sensors}
    ewma = {s: 0.0 for s in sensors}
    health, streak, alert = [], 0, None
    for r in rows:
        for s in sensors:
            z = max(-cfg.clip_z, min(cfg.clip_z, (r[s] - base[s][0]) / base[s][1]))   # one wild reading cannot dominate
            ewma[s] = (1 - cfg.alpha) * ewma[s] + cfg.alpha * z
        idx = max(abs(v) for v in ewma.values())
        health.append(idx)
        if r["hour"] >= cfg.baseline_hours:
            streak = streak + 1 if idx > cfg.alert_z else 0
            if streak >= cfg.persist and alert is None:
                top = sorted(sensors, key=lambda s: -abs(ewma[s]))[:2]
                alert = {"hour": r["hour"], "index": round(idx, 2),
                         "drivers": [{"sensor": s, "sigma": round(ewma[s], 1), "direction": "above" if ewma[s] > 0 else "below"} for s in top if abs(ewma[s]) > 1]}
    upto = alert["hour"] + 1 if alert else len(health)   # estimate as of the alert, not the end of the data
    return {"health_index": health, "alert": alert, "hours_left": _hours_left(health[:upto], cfg), "baseline": base}

def _hours_left(health, cfg):
    w = health[-cfg.trend_window:]
    n = len(w)
    if n < cfg.trend_window: return None
    xm, ym = (n - 1) / 2, sum(w) / n
    slope = sum((i - xm) * (y - ym) for i, y in enumerate(w)) / sum((i - xm) ** 2 for i in range(n))
    if slope <= 0.005: return None
    return max(0.0, round((cfg.failure_index - w[-1]) / slope, 1))

def explain(res):
    a = res["alert"]
    if not a: return "No drift: every sensor is within its normal range."
    parts = [f"{d['sensor']} is {abs(d['sigma'])}x its normal spread {d['direction']} normal" for d in a["drivers"]]
    s = f"ALERT at hour {a['hour']} (health index {a['index']}): " + "; ".join(parts) + "."
    if res["hours_left"] is not None: s += f" At this trend the failure level is reached in about {res['hours_left']} hours."
    return s
