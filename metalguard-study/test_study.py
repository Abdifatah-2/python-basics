import unittest
import numpy as np
from study import simulate, features, fit, inspect, metrics, calibrate, SPLITS, batch


class StudyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.params = fit()

    def test_seed_replay(self):
        np.testing.assert_array_equal(simulate(31, 4)[0], simulate(31, 4)[0])

    def test_independent_seeds(self):
        self.assertEqual(len(set(s for s, n in SPLITS.values())), 3)

    def test_balance(self):
        for split in SPLITS:
            _, truth = batch(split)
            self.assertEqual(sum(truth)*2, len(truth))

    def test_exposure(self):
        self.assertEqual(features(np.full((160,160), 180), np.full((160,160), 150))[0][0], 0)

    def test_localization(self):
        frame = np.full((160,160), 150)
        frame[75:82, 120:126] = 45
        x, box = features(frame, np.full_like(frame, 150))
        self.assertEqual(x[0], 42)
        self.assertTrue(box[0] < 120 and box[2] > 125)

    def test_blank_review(self):
        result, _ = inspect(np.zeros((160,160)), *self.params)
        self.assertEqual(result["status"], "REVIEW")

    def test_calibration(self):
        self.assertEqual(calibrate(np.array([1.,2.,3.,5.]), np.array([0,0,1,1], bool)), 3)

    def test_metrics(self):
        data = [dict(kind=k, rule=v) for k,v in [("pit",1),("scratch",0),("clean",1)]]
        self.assertEqual(metrics(data,"rule")["recall"], 50)
        self.assertEqual(metrics(data,"rule")["false_reject"], 100)

    def test_disagreement(self):
        result, _ = inspect(simulate(89,157)[0], *self.params)
        self.assertEqual(result["status"], "REVIEW")

    def test_missed_pit_regression(self):
        result, _ = inspect(simulate(89,27)[0], *self.params)
        self.assertEqual(result["status"], "CLEAR")
        self.assertEqual(result["area"], 0)
