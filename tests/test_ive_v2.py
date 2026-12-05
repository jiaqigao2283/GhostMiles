"""Tests for prospective model support, bounds, feasibility and external accounting."""
import unittest
from dataclasses import replace

from ghostmiles.ive.survival import Spell
from ghostmiles.ive_v2.benchmark import validate_design, wilson
from ghostmiles.ive_v2.landmarks import Landmark, LandmarkModel, landmarks
from ghostmiles.ive_v2.policy import Action, PolicyConfig, View, select


class HardeningTests(unittest.TestCase):
    def test_terminal_censor_does_not_create_early_failure(self):
        x=landmarks([Spell("a",7200,3600,False)],10800)
        self.assertEqual(len(x),3)
        self.assertTrue(all(r.residual==2400 for r in x))
        self.assertEqual(landmarks([Spell("a",10200,600,False)],10800),[])

    def test_quantiles_are_monotone_and_support_is_bounded(self):
        data=[Landmark("a",7200,0,x) for x in (10,20,1200,2400)]*25
        m=LandmarkModel.fit(data)
        self.assertLess(m.quantile(.1,"a",7200,0),m.quantile(.9,"a",7200,0))
        probabilities=[m.probability("b",7200,0,h) for h in (10,20,1200,2400,2401)]
        self.assertEqual(probabilities,sorted(probabilities,reverse=True))
        self.assertEqual(probabilities[-1],0)

    def test_hard_guard_and_physically_infeasible_alternatives(self):
        cfg=PolicyConfig(1800,2,.34)
        view=View(0,{"a":1,"b":2},{"a":4,"b":3},3,True,{"a":1,"b":1},10)
        alt=Action("delivery",0,"a","b",1200,gross=80)
        bad=replace(alt,physical=False,reason="battery")
        best,scored=select([Action("stay",None,None,None),alt,bad],view,cfg)
        self.assertEqual(best.action.kind,"stay")
        self.assertFalse(scored[1].passes)
        self.assertEqual(scored[2].rationale,"battery")

    def test_idle_survival_gate_is_separate_from_expected_value(self):
        cfg=PolicyConfig(1800,2,.34,protection=False)
        view=View(0,{"a":5},{"a":0.2},5,False,{"a":0.2},10)
        alt=Action("delivery",0,"a","a",900,gross=40,idle_probability=.1)
        args=[Action("stay",None,None,None),alt]
        self.assertEqual(select(args,view,cfg)[0].action.kind,"stay")
        self.assertEqual(select(args,view,replace(cfg,idle=False))[0].action.kind,"delivery")

    def test_actions_have_fail_closed_fallback_for_bad_predictions(self):
        cfg=PolicyConfig(1800,2,.34)
        view=View(0,{"a":5},{"a":float("nan")},5,False,{"a":0.2},10)
        self.assertEqual(select([Action("stay",None,None,None),
                                 Action("charge",0,"a","a",300,energy_credit=10)],view,cfg)[0].action.kind,"stay")

    def test_violation_interval_and_seed_split(self):
        lo,hi=wilson(0,32)
        self.assertAlmostEqual(lo,0)
        self.assertGreater(hi,.10)
        with self.assertRaisesRegex(ValueError,"disjoint"):
            validate_design({"training_seeds":[1,3],"development_seeds":[3,5],"evaluation_seeds":[6,8]})
