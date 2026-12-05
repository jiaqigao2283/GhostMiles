"""Explainable one-epoch action search over causal fleet snapshots."""
from dataclasses import dataclass, replace
from math import isfinite

from ghostmiles.ive.valuation import poisson_tail


@dataclass(frozen=True)
class Action:
    kind: str
    vehicle: int | None
    origin: str | None
    destination: str | None
    seconds: int = 0
    miles: float = 0
    parcel: int | None = None
    gross: float = 0
    direct_cost: float = 0
    energy_credit: float = 0
    idle_probability: float = 1
    physical: bool = True
    reason: str = ""


@dataclass(frozen=True)
class PolicyConfig:
    lookahead: int
    minimum_idle: int
    max_risk: float
    positioning: bool = True
    protection: bool = True
    idle: bool = True
    uncertainty: bool = True
    multi_action: bool = True
    charging: bool = True
    future_delivery_value: float = 0.65
    minimum_nonparcel_gain: float = 1.2


@dataclass(frozen=True)
class View:
    now: int
    staged: dict[str,int]
    expected: dict[str,float]
    idle: int
    shock: bool
    merchant_rate: dict[str,float]
    passenger_margin: float


@dataclass(frozen=True)
class Evaluation:
    action: Action
    value: float
    opportunity: float
    positioning: float
    future_delivery: float
    risk: float
    passes: bool
    rationale: str


def score(action: Action, view: View, config: PolicyConfig) -> Evaluation:
    if action.kind=="stay":
        return Evaluation(action,0,0,0,0,0,True,"retain all current capacity")
    if not action.physical:
        return Evaluation(action,0,0,0,0,1,False,action.reason)
    if not all(isfinite(v) for v in (action.direct_cost, action.gross, action.energy_credit,
                                     action.idle_probability, *view.expected.values())):
        return Evaluation(action,0,0,0,0,1,False,"invalid forecast or score input")
    zone,dest = action.origin,action.destination
    share=min(1,action.seconds/config.lookahead)
    mean_home=view.expected[zone]
    # For one unit of capacity, the marginal expected overflow is the Poisson tail.
    capacity=max(0,view.staged.get(zone,0)-1)
    home=poisson_tail(mean_home*share,capacity)
    scenarios=(0.75,1.0,1.45) if config.uncertainty else (1.0,)
    stress=1.35 if view.shock and config.uncertainty else 1.0
    risk=max(poisson_tail(mean_home*share*mult*stress,capacity) for mult in scenarios)
    moved = dest!=zone
    if moved:
        # The origin loses access during the entire horizon under this staged surrogate.
        home=poisson_tail(mean_home,capacity)
        risk=max(risk,max(poisson_tail(mean_home*mult*stress,capacity) for mult in scenarios))
    opportunity=view.passenger_margin*home
    positioning=(view.passenger_margin*poisson_tail(view.expected[dest]*(1-share),view.staged.get(dest,0))
                 if moved and config.positioning else 0.0)
    later_delivery=(config.future_delivery_value*(1-share)*(
        view.merchant_rate[dest]/(1+view.staged.get(dest,0))-view.merchant_rate[zone]/(1+view.staged.get(zone,0))
    ) if moved else 0.0)
    minimum=config.minimum_idle+int(view.shock and config.uncertainty)
    value=action.gross-action.direct_cost-opportunity+positioning+later_delivery+action.energy_credit
    if config.protection and (view.idle<=minimum or risk>config.max_risk):
        return Evaluation(action,value,opportunity,positioning,later_delivery,risk,False,"reserve or stress-risk screen")
    if config.idle and action.kind=="delivery" and action.idle_probability<0.24:
        return Evaluation(action,value,opportunity,positioning,later_delivery,risk,False,"insufficient vehicle idle survival")
    if action.kind!="delivery" and value<config.minimum_nonparcel_gain:
        return Evaluation(action,value,opportunity,positioning,later_delivery,risk,False,
                          "nonparcel value below anti-churn margin")
    return Evaluation(action,value,opportunity,positioning,later_delivery,risk,True,"admissible")


def select(actions: list[Action], view: View, config: PolicyConfig) -> tuple[Evaluation,list[Evaluation]]:
    """Finite enumeration. Stable ordering prefers stay on an economic tie."""
    evaluated=[score(a,view,config) for a in actions]
    best=max((e for e in evaluated if e.passes),key=lambda e:(e.value,e.action.kind=="stay"))
    return best,evaluated


def ablation(config: PolicyConfig, policy: str) -> PolicyConfig:
    modifications={"no_idle":{"idle":False},"no_multi":{"multi_action":False},
                   "no_protect":{"protection":False},"no_uncertainty":{"uncertainty":False},
                   "no_position":{"positioning":False},"no_charge":{"charging":False}}
    return replace(config,**modifications.get(policy,{}))
