import unittest
from app import MODULES, analyze, describe


def run(name, **changes):
    module = MODULES[name]
    args = dict(name=name, option=module.parameter, data=getattr(module, "sample", ""))
    return analyze({**args, **changes})


class LabTests(unittest.TestCase):
    def test_metal(self):
        self.assertEqual(run("MetalGuard")["metrics"]["Candidates"], 2)

    def test_clean_upload(self):
        ref = describe("MetalGuard")["images"][0]
        self.assertEqual(run("MetalGuard", images=[ref, ref])["table"], [])

    def test_factory(self):
        self.assertEqual([r[0] for r in run("FactoryVision")["table"] if r[-1] == "Review"], [2, 6])

    def test_parking(self):
        self.assertEqual(run("ParkVision")["metrics"]["Free"], 3)

    def test_road(self):
        self.assertEqual(run("RoadSense")["metrics"]["Candidates"], 2)

    def test_trip(self):
        data = run("TruckPilot")
        self.assertEqual(data["metrics"]["Cash after costs"], "$711.00")
        self.assertEqual(data["metrics"]["Total miles"], 540)

    def test_bad_mpg(self):
        with self.assertRaises(ValueError):
            run("TruckPilot", option="0")

    def test_gap(self):
        self.assertEqual(run("DriveGuard", data="seconds,eye_ratio,yaw_degrees\n0,0.1,0\n2,0.1,0")["table"], [])

    def test_events(self):
        self.assertEqual(run("DriveGuard")["metrics"]["Events"], 2)

    def test_fleet(self):
        self.assertEqual(run("FleetMind")["metrics"]["Fleet MPG"], 6.32)

    def test_invalid_coordinates(self):
        with self.assertRaises(ValueError):
            run("FleetMind", data="truck,latitude,longitude,miles,gallons,hours\nT,92,0,10,1,1")

    def test_energy(self):
        data = run("BatteryIQ", data="seconds,current_a,voltage_v\n0,10,100\n3600,10,100")
        self.assertEqual(data["metrics"]["Energy kWh"], 1)

    def test_reversed_time(self):
        with self.assertRaises(ValueError):
            run("BatteryIQ", data="seconds,current_a,voltage_v\n2,1,1\n1,1,1")

    def test_search(self):
        self.assertIn("Records", run("AutoDoc")["table"][0][2])

    def test_no_hits(self):
        self.assertEqual(run("AutoDoc", option="unobtainium")["table"], [])

    def test_linear(self):
        result = run("AutoPredict", data="hours,vibration_mm_s\n0,1\n1,2\n2,3\n3,4", option="6")
        self.assertEqual(result["metrics"]["Time to limit"], "2.0 h")

    def test_bad_number(self):
        with self.assertRaises(ValueError):
            run("BatteryIQ", data="seconds,current_a,voltage_v\n0,nan,1\n1,1,1")
