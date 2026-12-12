"""Allocate estimated consumption by state, keeping actual purchases separate."""
from common import rows, require

sample = """state,loaded_mi,empty_mi,gallons_bought,fuel_usd,revenue_usd,other_usd
IA,210,35,100,372,650,95
IL,165,10,0,0,400,60
IN,120,0,10,37,300,75"""
hint = "Enter truck efficiency in MPG. Include unpaid miles and allocate each cost only once."
parameter = "6.5"


def run(data, option, **_):
    mpg = float(option)
    require(0 < mpg <= 100, "Enter MPG between 0 and 100, excluding zero")
    states = {}
    for r in rows(data, sample.splitlines()[0], ("state",)):
        state = r.pop("state").upper()
        require(len(state) == 2 and state.isalpha(), "Use two-letter state codes")
        require(min(r.values()) >= 0, "Enter nonnegative amounts")
        miles, bought, net = states.get(state, (0, 0, 0))
        states[state] = (miles + r["loaded_mi"] + r["empty_mi"],
                         bought + r["gallons_bought"],
                         net + r["revenue_usd"] - r["fuel_usd"] - r["other_usd"])
    distance, fuel, balance = map(sum, zip(*states.values()))
    require(distance > 0, "Enter positive total mileage")
    return dict(metrics={"Cash after costs": f"${balance:,.2f}", "Total miles": distance,
                         "Net per mile": f"${balance/distance:.2f}"},
                table=[[s, m, b, round(m/mpg, 2), round(n, 2)]
                       for s, (m, b, n) in states.items()],
                columns=["State", "Miles", "Bought (gal)", "Est. used (gal)", "Cash USD"],
                note="Cash basis using purchases. Excludes unentered costs. For recordkeeping only, no tax calculation.")
