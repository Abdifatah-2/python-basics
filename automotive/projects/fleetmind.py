"""Rank vehicles by fuel used above a configurable MPG target."""
from common import rows, require

sample = """truck,latitude,longitude,miles,gallons,hours
T01,41.59,-93.62,230,32,4
T02,41.87,-87.62,280,52,5
T01,41.66,-91.53,125,18,2.4
T03,39.77,-86.16,320,49,6"""
parameter = "6"
hint = "Target miles per US gallon. Order trips oldest first. Use gallons consumed for each trip."


def run(data, option, **_):
    target = float(option)
    require(.01 <= target <= 100, "Use a target from 0.01 to 100 MPG")
    fleet = {}
    for row in rows(data, sample.splitlines()[0], ("truck",)):
        truck, lat, lon, mi, gal, hours = row.values()
        require(abs(lat)<=90 and abs(lon)<=180 and mi>=0 and min(gal,hours)>=.0001,
                "Check GPS coordinates, distance, fuel and hours")
        m,g,h,n = fleet.get(truck,[0]*4)[:4]
        fleet[truck]=[m+mi,g+gal,h+hours,n+1,lat,lon]
    distance,fuel = map(sum,list(zip(*fleet.values()))[:2])
    table=[]
    total=0
    for truck,(mi,gal,h,n,lat,lon) in fleet.items():
        excess=max(0,gal-mi/target)
        total+=excess
        table.append([truck,n,round(mi/gal,2),round(excess,3),round(mi/h,2),
                      lat,lon,"Review" if mi/gal<target else "OK"])
    table.sort(key=lambda r:-r[3])
    return dict(metrics={"Vehicles":len(fleet),"Fleet MPG":round(distance/fuel,2),
                         "Below target":sum(r[-1]=="Review" for r in table),
                         "Excess gal":round(total,2)},
                columns=["Truck","Trips","MPG","Excess gal","mph","Lat","Lon","Status"],
                table=table,note="Excess is the sum of positive vehicle-level gaps against target, not guaranteed savings. Last GPS fix only. Fleet MPG uses total miles and gallons.")
