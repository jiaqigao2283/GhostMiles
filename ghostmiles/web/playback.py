"""Execute one bounded simulation and serialize genuine event and movement ledgers."""
from dataclasses import asdict, dataclass, replace
from math import isfinite

from ghostmiles.agent.contracts import CASES, ResearchError
from ghostmiles.agent.tools import Budget, ResearchTools, digest, validate_run
from ghostmiles.ive.engine import DualFleet
from ghostmiles.ive.experiment import paired_account, parcel_stream, variants
from ghostmiles.ive.model import Economic
from ghostmiles.ive_v2.engine import Engine
from ghostmiles.ive_v2.policy import PolicyConfig
from ghostmiles.phase3.demand import synthetic_day
from ghostmiles.phase3.flow import Optimized
from ghostmiles.phase3.policy import Balancing, DemandSeeking, RandomCruise
from ghostmiles.simulation.metrics import summarize

PLAY_POLICIES=("stay","cruise","demand","balance","flow","greedy","offpeak","dedicated","opportunity","ive1","ive2")


@dataclass(frozen=True)
class PlaybackRequest:
    case: str = "base"
    policy: str = "stay"
    vehicles: int = 12
    passenger_scale: float = 1
    delivery_scale: float = 1
    battery_kwh: int = 65
    chargers: int = 2
    mile_cost: float = 0.38
    hours: int = 24
    seed: int = 65000

    def __post_init__(self):
        ints=((self.vehicles,6,24),(self.battery_kwh,45,85),(self.chargers,1,5),(self.seed,65000,99999))
        scalars=((self.passenger_scale,.4,1.8),(self.delivery_scale,0,1.8),(self.mile_cost,.10,1.5))
        if self.case not in CASES or self.policy not in PLAY_POLICIES or type(self.hours) is not int or self.hours not in {6,12,24}:
            raise ResearchError("Unsupported scenario, policy or duration")
        if any(type(n) is not int or not lo<=n<=hi for n,lo,hi in ints) or any(
            type(n) not in (int,float) or not isfinite(n) or not lo<=n<=hi for n,lo,hi in scalars
        ):
            raise ResearchError("Fleet, demand, battery, charger, cost or seed is outside its allowed range")


def play(tools: ResearchTools, req: PlaybackRequest, budget: Budget) -> dict:
    budget.cohort(1)
    base,phase4,design,models,v1,landmark=tools.models(budget)
    opts=dict(next(c for c in design["cases"] if c["id"]==req.case))
    opts.update(vehicles=req.vehicles,capacity=req.battery_kwh,target=round(req.battery_kwh*.8),
                chargers=req.chargers,mile_cost=req.mile_cost)
    opts.update(passenger_scale=opts.get("passenger_scale",1)*req.passenger_scale,
                delivery_scale=opts.get("delivery_scale",1)*req.delivery_scale)
    scenario=variants(base,opts)
    end=req.hours*3600
    scenario=replace(scenario,seed=req.seed,horizon_seconds=end,
                     windows=tuple(replace(w,end=min(w.end,end)) for w in scenario.windows if w.start<end))
    econ=Economic(**phase4["economics"])
    forecast=models[opts.get("forecast","adaptive")]
    kwargs=dict(weekend=False,forecast=forecast,availability=v1,economics=econ)
    if req.policy=="ive2":
        sim=Engine(scenario,"v2",**kwargs,
                   config=PolicyConfig(design["lookahead_seconds"],design["minimum_idle"],design["max_incremental_risk"],
                   future_delivery_value=design["opportunity_fee"],minimum_nonparcel_gain=design["minimum_nonparcel_gain"]),
                   landmark=landmark,settings=design|{"parcel_rate":phase4["parcel_hourly"]})
    else:
        reposition={"cruise":lambda:RandomCruise(req.seed),"demand":lambda:DemandSeeking(forecast),
                    "balance":lambda:Balancing(forecast,.55),"flow":lambda:Optimized(forecast,2)}
        mode={"stay":"baseline","ive1":"ive"}.get(req.policy,req.policy)
        control=reposition.get(req.policy)
        sim=DualFleet(scenario,"baseline" if control else mode,**kwargs,reposition=control() if control else None)
    initial=[{"id":v.id,"zone":v.zone,"soc_kwh":v.energy_kwh} for v in sim.vehicles.values()]
    # Generate the full-day exogenous cohort before clipping, including the surprise overlay.
    sample=synthetic_day(variants(base,opts),req.seed,weekend=False,event=opts.get("surprise",False),
                         scale=opts["passenger_scale"])
    requests=[r for r in sample.requests if r.arrival<end]
    parcels=[(o,d) for o,d in parcel_stream(scenario,req.seed,opts,phase4) if o.arrival<end]
    result=sim.run_dual(requests,parcels)
    summarize(result)
    metrics=paired_account(result,sim,econ)
    validate_run(metrics)
    budget.check()
    return {"data_class":"synthetic_simulation","spatial_class":"zone_center_proxy",
            "metrics":metrics,"input":asdict(req),"end":result.end,"horizon":end,
            "initial":initial,"legs":[asdict(leg) for leg in result.ledger.legs],
            "transitions":result.ledger.trace,"zones":[asdict(z) for z in scenario.network.zones.values()],
            "cohort_sha256":digest({"passengers":[asdict(r) for r in requests],
                                   "parcels":[(asdict(o),asdict(d)) for o,d in parcels]})}
