"""Measure continuous low eye openness in timestamped observations."""
from common import rows, require

sample = """seconds,eye_ratio,yaw_degrees
0,0.31,0
0.4,0.14,5
0.8,0.13,8
1.2,0.11,14
1.6,0.12,12
2,0.29,38
2.4,0.31,40
2.8,0.3,36
3.2,0.3,33"""
parameter = "1.0"
hint = "Minimum duration in seconds. Eye ratio below 0.20 or absolute head yaw above 30° starts an event."


def run(data, option, **_):
    threshold = float(option)
    require(0 < threshold <= 60, "Choose a duration up to 60 seconds")
    events, active = [], {}
    last = -1
    samples = rows(data, sample.splitlines()[0])
    for r in samples:
        t, eye, yaw = r.values()
        require(t >= 0 and t > last and 0 <= eye <= 1 and abs(yaw) <= 180,
                "Use increasing nonnegative times, eye ratios 0–1 and valid angles")
        for label, flag in [("Low openness", eye < .2), ("Head turned", abs(yaw) > 30)]:
            if label in active and (not flag or t-last > .5):
                start = active.pop(label)
                if last-start >= threshold:
                    events.append([label, start, last, round(last-start, 3)])
            if flag:
                active.setdefault(label, t)
        last = t
    for label, start in active.items():
        if last-start >= threshold:
            events.append([label, start, last, round(last-start, 3)])
    return dict(metrics={"Events": len(events), "Samples": len(samples),
                         "Span (s)": round(last-samples[0]["seconds"], 2)},
                columns=["Signal", "Start", "Last observed", "Seconds"], table=events,
                note="Offline signal replay. Gaps over 0.5 s split events. Never rely on this for driving.")
