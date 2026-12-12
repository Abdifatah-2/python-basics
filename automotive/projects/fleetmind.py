"""Aggregate trip telemetry and identify fuel efficiency outliers."""
from common import rows, require

sample = """truck,latitude,longitude,miles,gallons,hours
T01,41.59,-93.62,230,32,4
T02,41.87,-87.62,280,52,5
T01,41.66,-91.53,125,18,2.4
T03,39.77,-86.16,320,49,6"""
parameter = "6"
hint = "Minimum MPG target. List trips oldest first. The last coordinates for each truck are retained."


def run(data, option, **_):
    target = float(option)
    require(0 < target <= 100, "Enter a positive MPG target up to 100")
    fleet = {}
    for row in rows(data, sample.splitlines()[0], ("truck",)):
        truck, lat, lon, mi, gal, hours = row.values()
        require(abs(lat) <= 90 and abs(lon) <= 180 and mi >= 0 and min(gal, hours) > 0,
                "Check GPS coordinates, distance, fuel and hours")
        m, g, h = fleet.get(truck, [0, 0, 0])[:3]
        fleet[truck] = [m+mi, g+gal, h+hours, lat, lon]
    distance, fuel = map(sum, list(zip(*fleet.values()))[:2])
    table = [[key, lat, lon, round(m/g, 2), round(m/h, 1), "Review" if m/g < target else "OK"]
             for key, (m, g, h, lat, lon) in fleet.items()]
    return dict(metrics={"Vehicles": len(fleet), "Fleet MPG": round(distance/fuel, 2),
                         "Below target": sum(r[-1] == "Review" for r in table)},
                columns=["Truck", "Lat", "Lon", "MPG", "Avg mph", "Efficiency"], table=table,
                note="Fleet MPG uses total miles divided by total gallons. Positions are snapshots.")
