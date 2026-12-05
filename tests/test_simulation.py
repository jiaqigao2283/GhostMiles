"""Analytical micro-cases, invariants, seeded sampling and CLI integration."""

import json
import subprocess
import sys
import unittest
from collections import defaultdict
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

from ghostmiles.ingest import ROOT
from ghostmiles.simulation.__main__ import run
from ghostmiles.simulation.config import parse_scenario
from ghostmiles.simulation.demand import generate
from ghostmiles.simulation.engine import Simulation
from ghostmiles.simulation.experiments import expectation, references, scale_to_reference
from ghostmiles.simulation.metrics import summarize
from ghostmiles.simulation.model import Outcome, Purpose, Request, State


def fixture():
    return {
        "version": 1, "name": "analytic", "seed": 42, "horizon_seconds": 1000,
        "zones": [
            {"id": "a", "name": "A", "latitude": 0, "longitude": 0, "parking_slots": 2},
            {"id": "b", "name": "B", "latitude": 0, "longitude": 0.01447, "parking_slots": 1},
        ],
        "network": {"circuity": 1, "intrazonal_miles": 1, "mph_by_hour": [60] * 24},
        "fleet": {"vehicles": 1, "seats": 2, "start_zone": "a", "max_wait_seconds": 100,
                  "pickup_seconds": 10, "dropoff_seconds": 10},
        "energy": None,
        "costs": {"vehicle_hour": 3.6, "nonenergy_mile": 1, "electricity_kwh": 0.25},
        "demand": {"windows": [], "party_weights": [1]},
    }


def battery(initial_fraction=0.9):
    return {"capacity_kwh": 10, "initial_fraction": initial_fraction, "kwh_per_mile": 0.5,
            "reserve_kwh": 1, "charge_below_kwh": 3, "target_kwh": 9,
            "charger_kw": 36, "chargers": 1, "depot": "a"}


class EngineTests(unittest.TestCase):
    def test_one_request_exact_accounting_and_vehicle_transitions(self):
        result = Simulation(parse_scenario(fixture())).run([Request(1, 10, "a", "a", 2, 110)])
        job = result.jobs[1]
        self.assertEqual((job.assigned, job.picked_up, job.dropped_off), (10, 80, 150))
        self.assertEqual(result.vehicles[0].state, State.PARKED)
        self.assertEqual([leg.purpose for leg in result.ledger.legs], [Purpose.PICKUP, Purpose.PASSENGER])
        self.assertEqual([target for _, _, _, target in result.ledger.trace], [
            "to_pickup", "pickup_service", "occupied", "dropoff_service", "parked",
        ])
        result_metrics = summarize(result)
        self.assertEqual(result_metrics["parked_vehicle_seconds"], 860)
        self.assertEqual(result_metrics["total_miles"], 2)
        self.assertEqual(result_metrics["empty_share"], 0.5)
        self.assertEqual(result_metrics["estimated_cost_usd"], 3.0)

    def test_fifo_backlog_and_bypass_for_party_capacity(self):
        sim = Simulation(parse_scenario(fixture()))
        simulated = sim.run([
            Request(10, 0, "a", "a", 3, 100),
            Request(20, 0, "a", "a", 1, 160),
            Request(30, 1, "a", "b", 1, 300),
            Request(40, 2, "a", "a", 1, 190),
        ])
        self.assertEqual([job.outcome for job in simulated.jobs.values()],
                         [Outcome.EXPIRED, Outcome.COMPLETED, Outcome.COMPLETED, Outcome.EXPIRED])
        self.assertEqual(simulated.jobs[30].assigned, simulated.jobs[20].dropped_off)

    def test_pickup_at_exact_deadline_is_valid(self):
        sim = Simulation(parse_scenario(fixture()))
        simulated = sim.run([Request(0, 0, "a", "a", 1, 70), Request(1, 0, "a", "a", 1, 69)])
        self.assertEqual(simulated.jobs[0].picked_up, 70)
        self.assertEqual(simulated.jobs[1].outcome, Outcome.EXPIRED)

    def test_future_arrival_does_not_dispatch_early(self):
        sim = Simulation(parse_scenario(fixture()))
        simulated = sim.run([Request(0, 700, "a", "a", 1, 800)])
        self.assertEqual(simulated.jobs[0].assigned, 700)

    def test_full_zone_requires_empty_parking_movement(self):
        payload = fixture()
        payload["zones"][1]["parking_slots"] = 0
        sim = Simulation(parse_scenario(payload))
        result = sim.run([Request(0, 0, "a", "b", 1, 100)])
        self.assertEqual([leg.purpose for leg in result.ledger.legs],
                         [Purpose.PICKUP, Purpose.PASSENGER, Purpose.PARKING])
        self.assertEqual(result.vehicles[0].zone, "a")
        self.assertEqual(sim.parking["b"], 0)

    def test_resource_capacity_and_fifo_charging(self):
        payload = fixture()
        payload["fleet"]["vehicles"] = 2
        payload["energy"] = battery(0.2)
        sim = Simulation(parse_scenario(payload))
        result = sim.run([])
        measurements = summarize(result)
        self.assertEqual(measurements["charge_sessions"], 2)
        self.assertEqual(result.ledger.charge_queue_seconds, [0, 700])
        self.assertEqual(measurements["operational_end_seconds"], 1401)
        self.assertEqual(measurements["charged_kwh"], 14)
        self.assertTrue(all(v.energy_kwh == 9 for v in result.vehicles.values()))

    def test_charge_after_dropoff_and_traction_conservation(self):
        payload = fixture()
        payload["energy"] = battery(0.35)
        sim = Simulation(parse_scenario(payload))
        result = sim.run([Request(0, 10, "a", "a", 2, 110)])
        self.assertEqual(summarize(result)["traction_kwh"], 1)
        self.assertEqual(summarize(result)["charged_kwh"], 6.5)
        self.assertEqual(result.vehicles[0].energy_kwh, 9)

    def test_trip_fails_admission_if_energy_commitment_would_exceed_soc(self):
        payload = fixture()
        payload["energy"] = battery(0.31)
        payload["energy"]["kwh_per_mile"] = 1.4
        sim = Simulation(parse_scenario(payload))
        result = sim.run([Request(0, 0, "a", "b", 1, 100)])
        self.assertEqual(result.jobs[0].outcome, Outcome.EXPIRED)
        self.assertFalse(result.ledger.legs)

    def test_network_integrates_across_an_hour_boundary(self):
        payload = fixture()
        payload["network"]["mph_by_hour"][1] = 30
        network = parse_scenario(payload).network
        self.assertEqual(network.travel_seconds(1, 3570), 90)
        self.assertEqual(network.travel_seconds(0, 3570), 1)

    def test_no_demand_has_null_service_and_zero_mileage(self):
        output = run(fixture())["metrics"]
        self.assertEqual(output["total_miles"], 0)
        self.assertIsNone(output["empty_share"])
        self.assertIsNone(output["served_fraction"])
        self.assertIsNone(output["wait_p95_seconds_served"])

    def test_invalid_configuration_or_request_is_rejected(self):
        payload = fixture()
        payload["fleet"]["vehicles"] = 4
        with self.assertRaisesRegex(ValueError, "insufficient total parking"):
            parse_scenario(payload)
        sim = Simulation(parse_scenario(fixture()))
        repeated = Request(10, 0, "a", "b", 1, 100)
        with self.assertRaisesRegex(ValueError, "Invalid request"):
            sim.run([repeated, repeated])

    def test_dispatch_policy_cannot_bypass_eligibility(self):
        class InvalidPolicy:
            def choose(self, request, candidates):
                return 99
        with self.assertRaisesRegex(ValueError, "ineligible"):
            Simulation(parse_scenario(fixture()), InvalidPolicy()).run([Request(1, 10, "a", "a", 1, 110)])

    def test_changed_fleet_keeps_synthetic_arrivals_identical(self):
        raw = json.loads((ROOT / "configs/west-la.json").read_text())
        comparison = deepcopy(raw)
        comparison["fleet"]["vehicles"] += 6
        self.assertEqual(generate(parse_scenario(raw)), generate(parse_scenario(comparison)))
        comparison["seed"] += 1
        self.assertNotEqual(generate(parse_scenario(raw)), generate(parse_scenario(comparison)))

    def test_reference_matches_offered_trip_expectation(self):
        raw = json.loads((ROOT / "configs/west-la.json").read_text())
        target = references(ROOT / "data/derived/ghostmiles.sqlite")["calibration_2025"]["occupied_miles_per_completed"]
        raw["network"]["circuity"] = scale_to_reference(raw, target)
        self.assertAlmostEqual(expectation(raw), target)
        self.assertEqual(run(raw)["metrics"]["data_class"], "simulated")

    def test_cli_reproduces_trace_in_separate_processes(self):
        with TemporaryDirectory() as directory:
            first, second = Path(directory) / "a.json", Path(directory) / "b.json"
            cmd = [sys.executable, "-m", "ghostmiles.simulation", "configs/west-la.json", "--trace", "--output"]
            for output in [first, second]:
                subprocess.run([*cmd, str(output)], cwd=ROOT, check=True)
            self.assertEqual(first.read_bytes(), second.read_bytes())
            payload = json.loads(first.read_text())
            self.assertEqual(payload["metrics"]["completed"] + payload["metrics"]["expired"], len(payload["jobs"]))
            self.assertEqual(payload["metrics"]["requests"], len(payload["jobs"]))

            # Reconstruct resource occupancy and vehicle continuity independently of the engine.
            active_charges = set()
            for _, vid, old, new in payload["state_trace"]:
                if old == "charging":
                    active_charges.remove(vid)
                if new == "charging":
                    active_charges.add(vid)
                    self.assertLessEqual(len(active_charges), payload["scenario"]["energy"]["chargers"])
            self.assertFalse(active_charges)
            legs_by_vehicle = defaultdict(list)
            for leg in payload["legs"]:
                legs_by_vehicle[leg["vehicle"]].append(leg)
            for legs in legs_by_vehicle.values():
                for previous, following in zip(legs, legs[1:]):
                    self.assertLessEqual(previous["arrive"], following["depart"])
                    self.assertEqual(previous["destination"], following["origin"])
            reconstructed_total = sum(leg["miles"] for leg in payload["legs"])
            self.assertAlmostEqual(reconstructed_total, payload["metrics"]["total_miles"])
