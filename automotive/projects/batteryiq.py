"""Integrate discharge energy and flag intervals with unusually sparse readings."""
from common import rows, require
from statistics import median

sample = """seconds,current_a,voltage_v
0,48,400
900,51,385
1800,50,370
2700,49,355
3600,48,330"""
parameter = "55"
hint = "Rated capacity in Ah. Supply one full discharge with positive current and increasing timestamps."


def run(data, option, **_):
    rated = float(option)
    trace = rows(data, sample.splitlines()[0])
    require(0 < rated < 1e7 and len(trace)>=2, "Need rated Ah and two or more samples")
    steps = [b["seconds"]-a["seconds"] for a,b in zip(trace,trace[1:])]
    require(min(steps)>0, "Time must increase")
    gap_limit = median(steps)*3
    ah = wh = 0
    table = []
    for i,row in enumerate(trace):
        time, amps, volts = row.values()
        require(time>=0 and amps>=0 and volts>0, "Check time, current and voltage")
        gap = i and steps[i-1]>gap_limit
        if i:
            dt = steps[i-1]/3600
            ah += (amps+prev_i)*dt/2
            wh += (amps*volts+prev_i*prev_v)*dt/2
        table.append([time,volts,round(amps*volts/1000,3),round(ah,3),round(wh/1000,4),
                      "Wide gap" if gap else "—"])
        prev_i,prev_v = amps,volts
    gaps = sum(s>gap_limit for s in steps)
    return dict(metrics={"Capacity ratio":f"{100*ah/rated:.1f}%", "Delivered Ah":round(ah,3),
                         "Energy kWh":round(wh/1000,3),"Wide gaps":gaps},
                chart=dict(x=[r[0] for r in table],series={"Voltage":[r[1] for r in table]},
                           label="Pack voltage (V) by elapsed second"),
                columns=["Seconds","Volts","kW","Ah","kWh","Sampling"],table=table,
                note="Gaps over three times the median interval are integrated by interpolation. Partial traces understate capacity. This is not a battery safety assessment.")
