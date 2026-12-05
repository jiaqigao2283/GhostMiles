"""Demand provenance, chronological forecasting and split checks."""
import unittest
from pathlib import Path

from ghostmiles.phase3.demand import AdaptiveForecast, Arrival, fit, split_models, synthetic_day
from ghostmiles.simulation.config import load_scenario

BASE = Path(__file__).resolve().parents[1] / "configs/phase3/west-la.json"


class ForecastTests(unittest.TestCase):
    def test_future_events_are_invisible(self):
        base = load_scenario(BASE)
        zones = tuple(base.network.zones)
        model = AdaptiveForecast(fit([synthetic_day(base, 1, weekend=False)], zones, seasonal=True), 1)
        causal = (Arrival(3600, "campus"),)
        prediction = model.predict(5400, 1800, False, causal)
        self.assertEqual(prediction, model.predict(5400, 1800, False, causal + (Arrival(5450,"campus"),)))
        self.assertNotEqual(prediction, model.predict(5400, 1800, False, causal + (Arrival(5300,"campus"),)*20))

    def test_seeded_overlay_preserves_all_base_requests(self):
        base = load_scenario(BASE)
        normal = synthetic_day(base, 7, weekend=False)
        event = synthetic_day(base, 7, weekend=False, event=True)
        self.assertEqual(event, synthetic_day(base, 7, weekend=False, event=True))
        def data(day):
            return {(r.arrival, r.origin, r.destination, r.party) for r in day.requests}
        self.assertTrue(data(normal) < data(event))

    def test_training_tuning_and_test_ranges_do_not_overlap(self):
        _, split = split_models(load_scenario(BASE))
        self.assertLess(split["training_seeds"][1], split["tuning_seeds"][0])
        self.assertLess(split["tuning_seeds"][1], split["test_seeds"][0])
        self.assertEqual(split["test_scores"]["naive"]["zone_blocks"], 16*48*10)
