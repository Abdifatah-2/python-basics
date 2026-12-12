"""Estimate vibration drift and compare historical forecasts against a flat baseline."""
import numpy as np
from common import rows, require

sample = """hours,vibration_mm_s
0,1.1
50,1.2
100,1.6
150,1.7
200,2.1
250,2.2
300,2.6"""
parameter = "3.2"
hint = "Enter a vibration limit in mm/s and four or more ordered readings from one machine."


def run(data, option, **_):
    limit = float(option)
    x, y = np.array([list(r.values()) for r in rows(data, sample.splitlines()[0])]).T
    require(len(x) >= 4 and np.all(np.diff(x) > 0) and min(x) >= 0 and min(y) >= 0
            and 0 < limit < 1e6, "Check threshold and chronological readings")
    # Online centered sums avoid subtracting two large raw moments.
    predictions = [None]*3
    mx = my = xx = xy = 0.
    for i, (hour, value) in enumerate(zip(x,y)):
        if i >= 3:
            predictions.append(float(my + xy/xx*(hour-mx)))
        dx = hour-mx
        mx += dx/(i+1)
        my += (value-my)/(i+1)
        xx += dx*(hour-mx)
        xy += dx*(value-my)
    slope = xy/xx
    fit = my + slope*(x-mx)
    errors = abs(y[3:]-predictions[3:])
    naive = abs(y[3:]-y[2:-1])
    crossing = "No rising trend"
    if y[-1] >= limit:
        crossing = "Already reached"
    elif slope > 1e-10:
        remaining = (limit-fit[-1])/slope
        crossing = f"{remaining:.1f} h" if remaining > 0 else "Fit above limit"
    return dict(metrics={"Time to limit":crossing, "Trend MAE":round(float(errors.mean()),4),
                         "Flat MAE":round(float(naive.mean()),4)},
                columns=["Hours","Observed","Fit","Prior forecast"],
                table=[[float(h),float(v),round(float(f),4),round(p,4) if p is not None else "—"]
                       for h,v,f,p in zip(x,y,fit,predictions)],
                chart=dict(x=x.tolist(), series={"Measured":y.tolist(),"Trend":fit.tolist()},
                           label="Vibration (mm/s) by operating hour"),
                note=f"Mean absolute error in mm/s over {len(errors)} forward predictions. Flat uses the previous reading. The crossing is a projection, not a failure date.")
