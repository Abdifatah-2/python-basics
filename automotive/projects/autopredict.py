"""Fit sensor drift over operating hours and evaluate the final observation."""
from common import rows, require
from sklearn.linear_model import LinearRegression
import numpy as np

sample = """hours,vibration_mm_s
0,1.1
50,1.2
100,1.6
150,1.7
200,2.1
250,2.2
300,2.6"""
parameter = "3.2"
hint = "Enter an experimental vibration threshold in mm/s. Use at least four readings from one machine."


def run(data, option, **_):
    limit = float(option)
    series = rows(data, sample.splitlines()[0])
    x, y = np.array([list(r.values()) for r in series]).T
    require(len(x) >= 4 and np.all(np.diff(x) > 0) and min(x) >= 0 and min(y) >= 0
            and 0 < limit < 1e6, "Check threshold and chronological readings")
    x = x[:, None]
    model = LinearRegression().fit(x[:-1], y[:-1])
    error = abs(model.predict(x[-1:])[0] - y[-1])
    model.fit(x, y)
    slope = model.coef_[0]
    crossing = "No rising trend"
    if y[-1] >= limit:
        crossing = "Already reached"
    elif slope > 1e-10:
        remaining = (limit-model.intercept_)/slope - x[-1, 0]
        crossing = f"{remaining:.1f} h" if remaining > 0 else "Fit above limit"
    return dict(metrics={"Time to limit": crossing, "Last error (mm/s)": round(float(error), 3),
                         "Drift per 100 h": round(float(slope)*100, 4)},
                columns=["Hours", "Observed", "Fitted"],
                table=np.column_stack([x, y, model.predict(x)]).round(4).tolist(),
                note="Last error uses a chronological holdout. The refitted linear trend extrapolates vibration, not failure time.")
