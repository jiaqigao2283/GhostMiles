"""Exact solver optimality, fallback, safety and replay tests."""
from itertools import combinations
from random import Random
import unittest

from ghostmiles.phase3.flow import Optimized, allocate
from ghostmiles.phase3.measurement import measure
from ghostmiles.phase3.policy import Decision, Move, RandomCruise, Snapshot
from ghostmiles.phase3.reposition import FleetSimulation
from ghostmiles.simulation.config import parse_scenario
from ghostmiles.simulation.model import Request
from test_simulation import fixture


def snapshot(moves, budget=2):
    return Snapshot(1800, 1800, False, (), (("a", 2), ("b", 0), ("c", 0)),
                    (("a", 0), ("b", 1), ("c", 1)), tuple(moves), budget)


class PolicyTests(unittest.TestCase):
    def test_flow_matches_exhaustive_search_for_tiny_random_cases(self):
        rng = Random(8)
        gaps = {"a": -2, "b": 1.6, "c": 0.4}
        for _ in range(30):
            moves = [Move(i, "a", z, rng.random()*3, 60)
                     for i in range(2) for z in "bc" if rng.random() > 0.15]
            actual = allocate(snapshot(moves), gaps, 0.6)
            expected = 0
            for n in (1,2):
                for options in combinations(moves, n):
                    if len({m.vehicle for m in options}) == n and len({m.destination for m in options}) == n:
                        expected = min(expected, sum(0.6*m.miles+0.04-gaps[m.destination] for m in options))
            self.assertAlmostEqual(actual.objective, expected)

    def test_no_gain_and_bound_fallback(self):
        view = snapshot([Move(0,"a","b",3,60)])
        self.assertEqual(allocate(view, {"a": -2,"b":1,"c":1}, 10).status, "optimal_no_move")
        class Demand:
            def predict(self, *args):
                return {"a":0,"b":3,"c":0}
        fallback = Optimized(Demand(), 0.2, arc_cap=0).choose(view)
        self.assertEqual(fallback.status, "fallback_graph_limit")
        self.assertEqual(fallback.moves, view.moves)

    def test_engine_rejects_ineligible_move(self):
        class Invalid:
            def choose(self, view):
                return Decision((Move(7,"a","b",1,1),))
        simulation = FleetSimulation(parse_scenario(fixture()), Invalid(), weekend=False, interval=50)
        with self.assertRaisesRegex(ValueError, "infeasible reservation"):
            simulation.run([])

    def test_passenger_priority_and_reposition_accounting(self):
        simulation = FleetSimulation(parse_scenario(fixture()), RandomCruise(9),
                                     weekend=False, interval=150, budget=1)
        result = simulation.run([Request(0, 150, "a", "a", 1, 240)])
        self.assertEqual(result.jobs[0].assigned, 150)
        observed = measure(result)
        self.assertGreater(observed["reposition_miles"], 0)
        self.assertAlmostEqual(observed["empty_miles"], observed["pickup_miles"] + observed["reposition_miles"])

    def test_no_reposition_with_parked_supply_needed_to_preserve_reserve(self):
        raw = fixture()
        raw["energy"] = {"capacity_kwh": 10, "initial_fraction": 0.31, "kwh_per_mile": 1.4,
                         "reserve_kwh": 1, "charge_below_kwh": 3, "target_kwh": 9,
                         "charger_kw": 36, "chargers": 1, "depot": "a"}
        simulation = FleetSimulation(parse_scenario(raw), RandomCruise(9), weekend=False, interval=200)
        self.assertEqual(measure(simulation.run([]))["reposition_miles"], 0)
