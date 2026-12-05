"""Analytical checks for parcel custody, causal quotes and financial conservation."""
import unittest
from dataclasses import replace

from ghostmiles.ive.engine import DualFleet
from ghostmiles.ive.experiment import paired_account
from ghostmiles.ive.model import Economic, Offer, ParcelOutcome, ServiceDraw
from ghostmiles.ive.survival import Availability, Spell, fit_curve
from ghostmiles.ive.valuation import book_quote, poisson_tail
from ghostmiles.simulation.config import parse_scenario
from ghostmiles.simulation.engine import Simulation
from ghostmiles.simulation.metrics import summarize
from ghostmiles.simulation.model import Outcome, Purpose, Request
from test_simulation import fixture


class FlatForecast:
    def predict(self, *args):
        return {"a":0.3,"b":0.2}


def dual(policy="greedy", payload=None, **options):
    raw = payload or fixture()
    model = Availability.fit([Spell("a",0,500,True),Spell("b",0,1000,False)])
    return DualFleet(parse_scenario(raw),policy,weekend=False,forecast=FlatForecast(),
                     availability=model,**options)


def offer(oid=1, liters=10):
    return Offer(oid,10,"a","b",20,700,350,990,liters,13)


def draw(**updates):
    return ServiceDraw(**({"load_s":110,"unload_s":115,"return_s":140,
                           "merchant_failure":False,"recipient_failure":False,"cancel_at":None}|updates))


class IveTests(unittest.TestCase):
    def test_complete_parcel_has_distinct_cargo_and_empty_legs(self):
        engine=dual()
        result=engine.run_dual([],[(offer(),draw())])
        self.assertEqual(engine.parcels[1].outcome,ParcelOutcome.COMPLETED)
        self.assertEqual([leg.purpose for leg in result.ledger.legs],[Purpose.PARCEL_PICKUP,Purpose.CARGO])
        out=paired_account(result,engine,Economic())
        self.assertAlmostEqual(out["total_miles"],out["completely_empty_miles"]+out["cargo_miles"])
        self.assertAlmostEqual(out["contribution"],13-out["estimated_cost"]-out["additional_parcel_cost"])
        summarize(result)

    def test_recipient_failure_returns_to_merchant_and_clears_custody(self):
        engine=dual()
        result=engine.run_dual([],[(offer(),draw(recipient_failure=True))])
        self.assertEqual(engine.parcels[1].outcome,ParcelOutcome.RECIPIENT_FAILED)
        self.assertEqual(result.ledger.legs[-1].purpose,Purpose.CARGO_RETURN)
        self.assertEqual(result.vehicles[0].zone,"a")
        self.assertFalse(any(engine.curb.values()))
        self.assertEqual(paired_account(result,engine,Economic())["parcel_revenue"],0)

    def test_merchant_failure_moves_no_loaded_cargo(self):
        engine=dual()
        result=engine.run_dual([],[(offer(),draw(merchant_failure=True))])
        self.assertEqual(engine.parcels[1].outcome,ParcelOutcome.MERCHANT_FAILED)
        self.assertNotIn(Purpose.CARGO,[leg.purpose for leg in result.ledger.legs])

    def test_same_second_passenger_priority(self):
        request=Request(7,10,"a","a",1,120)
        engine=dual()
        result=engine.run_dual([request],[(offer(),draw())])
        self.assertEqual(result.jobs[7].assigned,10)
        self.assertGreaterEqual(engine.parcels[1].started,result.jobs[7].dropped_off)

    def test_infeasible_size_cannot_take_capacity_and_cancel_is_distinct(self):
        engine=dual()
        result=engine.run_dual([],[(offer(liters=100),draw()),(offer(2,100),draw(cancel_at=85))])
        self.assertFalse(result.ledger.legs)
        self.assertEqual(engine.parcels[1].outcome,ParcelOutcome.EXPIRED)
        self.assertEqual(engine.parcels[2].outcome,ParcelOutcome.CANCELED)

    def test_passenger_only_retains_identical_event_ledger(self):
        scenario=parse_scenario(fixture())
        request=Request(7,10,"a","b",1,120)
        base=Simulation(scenario).run([request])
        extended=dual("baseline").run_dual([request],[(offer(),draw())])
        self.assertEqual(base,extended)

    def test_hidden_service_realization_does_not_change_quote(self):
        a,b=dual(),dual()
        a.run_dual([],[(offer(),draw())])
        b.run_dual([],[(offer(),draw(recipient_failure=True,unload_s=700))])
        self.assertEqual(a.quotes[0],b.quotes[0])
        self.assertNotEqual(a.parcels[1].outcome,b.parcels[1].outcome)

    def test_carried_parcel_condition_can_veto_energy_admission(self):
        raw=fixture()
        raw["energy"]={"capacity_kwh":10,"initial_fraction":0.32,"kwh_per_mile":1.4,
                      "reserve_kwh":1,"charge_below_kwh":3,"target_kwh":9,
                      "charger_kw":36,"chargers":1,"depot":"a"}
        engine=dual(payload=raw)
        self.assertFalse(engine.run_dual([],[(offer(),draw())]).ledger.legs)
        self.assertEqual(engine.parcels[1].outcome,ParcelOutcome.EXPIRED)

    def test_kaplan_meier_skips_right_censor_and_conditions_on_age(self):
        curve=fit_curve([Spell("a",0,10,True),Spell("a",0,20,False),Spell("a",0,30,True)])
        self.assertAlmostEqual(curve.at(20),2/3)
        self.assertAlmostEqual(curve.remaining(11,8),1)
        self.assertEqual(curve.at(30),0)
        self.assertEqual(curve.remaining(11,50),0)

    def test_break_even_and_opportunity_cost_are_algebraically_consistent(self):
        args=dict(vehicle=1,zone="a",idle=3,duration=840,mileage=3,return_miles=2,load_s=420,
                  revenue=13,failure=.1,survival=.3,risk=.2,per_mile=.6,energy=.7,
                  positioning=.1,econ=Economic())
        with_cost=book_quote(**args,opportunity=True)
        without=book_quote(**args,opportunity=False)
        self.assertGreater(with_cost.break_even,without.break_even)
        self.assertAlmostEqual(book_quote(**(args|{"revenue":with_cost.break_even}),opportunity=True).value,0)
        self.assertGreater(poisson_tail(2,1),poisson_tail(2,2))

    def test_curb_reservation_serializes_same_merchant_and_recipient(self):
        raw=fixture()
        raw["fleet"]["vehicles"]=2
        engine=dual(payload=raw)
        engine.run_dual([],[(offer(),draw()),(replace(offer(2),pickup_by=1100,deliver_by=1600),draw())])
        first,second=engine.parcels[1],engine.parcels[2]
        self.assertGreaterEqual(second.started,first.finished)
        self.assertFalse(any(engine.curb.values()))

    def test_late_recipient_service_triggers_cargo_return(self):
        engine=dual()
        result=engine.run_dual([],[(offer(),draw(unload_s=900))])
        self.assertEqual(engine.parcels[1].outcome,ParcelOutcome.LATE_RETURN)
        self.assertEqual(result.ledger.legs[-1].purpose,Purpose.CARGO_RETURN)
        self.assertGreater(result.end,1000)

    def test_guard_rejects_candidate_after_passenger_reserve_is_reached(self):
        guarded=dual("ive")
        permissive=dual("greedy")
        guarded.run_dual([],[(offer(),draw())])
        permissive.run_dual([],[(offer(),draw())])
        self.assertEqual(guarded.parcels[1].outcome,ParcelOutcome.EXPIRED)
        self.assertEqual(permissive.parcels[1].outcome,ParcelOutcome.COMPLETED)

    def test_parcel_inputs_fail_closed_on_invalid_time_windows(self):
        engine=dual()
        impossible=replace(offer(),deliver_by=600)
        with self.assertRaisesRegex(ValueError,"Invalid parcel"):
            engine.run_dual([],[(impossible,draw())])
