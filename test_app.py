# Cyberstorm007 | github.com/Cyberstorm007
import unittest
from cycleledger import analyze


class Cycles(unittest.TestCase):
    def setUp(self):
        with open("example.csv") as f:
            self.rows = f.readlines()

    def test_summary(self):
        a = analyze(self.rows, 30)["A"]
        self.assertEqual((a["median_s"], a["p95_s"], a["excess_s"]), (30, 40, 10))

    def test_open(self):
        self.assertTrue(analyze(self.rows, 30)["B"]["open_cycle"])
        self.assertEqual(analyze(self.rows, 30)["B"]["over_target"], 0)

    def test_only_start(self):
        self.assertIsNone(analyze(self.rows[:2], 30)["A"]["p95_s"])

    def test_bad_sequence(self):
        for rows in [self.rows[:2]+self.rows[1:2], [self.rows[0], self.rows[3]], self.rows[:1]]:
            with self.assertRaises(ValueError):
                analyze(rows, 30)

    def test_target(self):
        with self.assertRaises(ValueError):
            analyze(self.rows, 0)


class AdditionalCoverage(unittest.TestCase):
    def test_override(self):
        with open("example.csv") as f:
            report = analyze(f, 30, {"A":45, "B":20})
        self.assertEqual([v["excess_s"] for v in report.values()], [0,10])

    def test_unknown(self):
        with open("example.csv") as f, self.assertRaises(ValueError):
            analyze(f, 30, {"C":20})
