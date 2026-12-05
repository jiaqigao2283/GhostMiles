"""Regression checks for complete-cohort service and the observation clock."""
import unittest

from ghostmiles.phase3.measurement import measure
from ghostmiles.simulation.config import parse_scenario
from ghostmiles.simulation.engine import Simulation
from ghostmiles.simulation.model import Request
from test_simulation import fixture


class CohortTests(unittest.TestCase):
    def test_expiration_enters_resolution_but_not_served_wait(self):
        result = Simulation(parse_scenario(fixture())).run([
            Request(0, 0, "a", "a", 1, 200), Request(1, 0, "a", "a", 4, 200),
        ])
        summary = measure(result)
        self.assertEqual(summary["served_rate"], 0.5)
        self.assertEqual(summary["wait_p95_served_s"], 70)
        self.assertEqual(summary["resolution_mean_s"], 135)

    def test_arrival_before_close_completes_during_drain(self):
        result = Simulation(parse_scenario(fixture())).run([Request(0, 999, "a", "a", 1, 1210)])
        self.assertEqual(measure(result, 998)["completed_trips"], 1)
        self.assertEqual(measure(result, 998)["drain_seconds"], 139)
        self.assertEqual(measure(result, 998)["total_miles"], 2)

    def test_warmup_support_is_explicit(self):
        result = Simulation(parse_scenario(fixture())).run([Request(0, 0, "a", "a", 1, 200)])
        summary = measure(result, 30)
        self.assertEqual(summary["requests"], 0)
        self.assertEqual(summary["total_miles"], 1)
        self.assertIsNone(summary["served_rate"])
