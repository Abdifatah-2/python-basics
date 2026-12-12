"""Estimate delivered capacity from a discharge trace via trapezoidal integration."""
from common import rows, require

sample = """seconds,current_a,voltage_v
0,48,400
900,51,385
1800,50,370
2700,49,355
3600,48,330"""
parameter = "55"
hint = "Rated capacity in Ah. Supply one full discharge at comparable test conditions, with positive current."


def run(data, option, **_):
    rated = float(option)
    trace = rows(data, sample.splitlines()[0])
    require(0 < rated < 1e7 and len(trace) >= 2, "Need rated Ah and at least two samples")
    ah = wh = 0
    table = []
    for index, row in enumerate(trace):
        time, amps, volts = row.values()
        require(time >= 0 and amps >= 0 and volts > 0, "Check time, current and voltage")
        if index:
            dt = (time-prev_time)/3600
            require(dt > 0, "Time must increase")
            ah += (amps+prev_i)*dt/2
            wh += (amps*volts+prev_i*prev_v)*dt/2
        table.append([time, volts, round(ah, 3), round(wh/1000, 3)])
        prev_time, prev_i, prev_v = time, amps, volts
    return dict(metrics={"Capacity ratio": f"{100*ah/rated:.1f}%", "Delivered Ah": round(ah, 2),
                         "Energy kWh": round(wh/1000, 2)},
                columns=["Seconds", "Volts", "Ah", "kWh"], table=table,
                note="A partial discharge understates capacity. This measure alone cannot establish battery health or safety.")
