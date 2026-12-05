"""Validate paired-day analysis and negative or tied Pareto conclusions."""
import unittest

from ghostmiles.phase3.evaluate import TARGETS, compare, pareto


def row(name, seed, rate, miles, demand=None):
    return dict(dict.fromkeys(TARGETS, 30), scenario="test", policy=name, seed=seed,
                demand_sha256=demand or str(seed), served_rate=rate, empty_miles=miles,
                estimated_cost=500)


class EvaluationTests(unittest.TestCase):
    def test_paired_bootstrap_counts_independent_days(self):
        rows = [row("stay", 1, .8, 30), row("stay", 2, .6, 50),
                row("flow", 1, .8, 28), row("flow", 2, .6, 48)]
        values = next(e for e in compare(rows) if e["metric"] == "empty_miles")
        self.assertEqual((values["n"], values["mean"], values["ci95_low"], values["ci95_high"]), (2, -2, -2, -2))
        self.assertEqual(compare(rows), compare(rows))

    def test_pairing_rejects_altered_requests(self):
        rows = [row("stay", 1, .8, 30), row("flow", 1, .8, 30, demand="changed")]
        with self.assertRaisesRegex(RuntimeError, "complete demand cohort"):
            compare(rows)

    def test_frontier_preserves_distinct_tradeoffs_and_rejects_dominance(self):
        rows = [row("stay", 1, .8, 30), row("flow", 1, .85, 40), row("cruise", 1, .7, 40)]
        self.assertEqual({x["policy"]: x["pareto_service_empty"] for x in pareto(rows)},
                         {"stay": True, "flow": True, "cruise": False})
