"""IVE 2.0 integration using the original passenger and parcel transitions."""
from collections import Counter
from dataclasses import asdict
from math import ceil
from random import Random

from ghostmiles.ive.engine import DualFleet
from ghostmiles.ive.model import ParcelOutcome
from ghostmiles.phase3.reposition import FleetSimulation
from ghostmiles.simulation.engine import EPSILON, Event
from ghostmiles.simulation.model import Purpose, State

from .landmarks import LandmarkModel
from .policy import Action, PolicyConfig, View, select


class Engine(DualFleet):
    """Shared fleet with one optional action per tick and an auditable stay fallback."""

    def __init__(self, *args, config: PolicyConfig, landmark: LandmarkModel, settings: dict,
                 trace: bool = False, **kwargs):
        super().__init__(*args,**kwargs)
        self.config, self.landmark, self.settings = config,landmark,settings
        self.actions = Counter()
        self.log: list[dict] = []
        self.trace_enabled = trace
        self.tick = False
        self._merchant_share = {"village":4/11,"sawtelle":3/11,"century":2/11,"culver_city":2/11}
        self._random = Random(self.scenario.seed ^ 0x822318)
        for t in range(settings["tick_seconds"],self.scenario.horizon_seconds,settings["tick_seconds"]):
            self.schedule(t,"ive_v2_tick",-1)

    def handle(self, event: Event) -> None:
        if event.kind=="ive_v2_tick":
            self.tick=True
        else:
            super().handle(event)

    def view(self) -> View:
        staged=Counter(v.zone for v in self.vehicles.values() if v.state is State.PARKED)
        history=tuple(a for a in self.history if a.time>=self.now-3600)
        forecast=self.forecast.predict(self.now,self.config.lookahead,self.weekend,history)
        start=max(0,self.now-900)
        expected_recent=sum(self.forecast.predict(start,self.now-start,self.weekend,()).values())
        recently=sum(start<=x.time<self.now for x in history)
        shock=self.now>=900 and recently>expected_recent*1.45+3
        merchant={z:(0 if not 8*3600<=self.now<22*3600 else self._merchant_share.get(z,0)*
                     self.settings["parcel_rate"]*self.config.lookahead/3600) for z in self.net.zones}
        c=self.scenario.costs
        mile=c.nonenergy_mile+self.consume(1)*c.electricity_kwh
        return View(self.now,dict(staged),forecast,sum(staged.values()),shock,merchant,max(0,self.econ.fare-5*mile))

    def candidates_for_actions(self, view: View) -> list[Action]:
        actions=[Action("stay",None,None,None)]
        idle=[v for v in self.vehicles.values() if v.state is State.PARKED]
        offers=sorted(self.offered.values(),key=lambda p:(p.offer.pickup_by,p.offer.id))[:3]
        c=self.scenario.costs
        cpmi=c.nonenergy_mile+self.consume(1)*c.electricity_kwh
        depot=self.energy.depot if self.energy else None
        horizon=self.scenario.horizon_seconds
        ranked=sorted(self.net.zones,key=lambda z:(-view.expected[z]/(1+view.staged.get(z,0)),z))
        for vehicle in idle:
            zone=vehicle.zone
            for parcel in offers:
                offer=parcel.offer
                curb_ok=all(self.curb[z]<self.curb_slots for z in {offer.merchant,offer.recipient})
                q=self.eligible_quote(vehicle,offer,len(idle)) if curb_ok and offer.liters<=self.cargo_capacity else None
                if q is None:
                    reason=("curb or cargo volume" if not curb_ok or offer.liters>self.cargo_capacity
                            else "time windows or round-trip battery reserve")
                    actions.append(Action("delivery",vehicle.id,zone,offer.recipient,parcel=offer.id,
                                          physical=False,reason=reason))
                    continue
                if self.now+q.duration_s>horizon:
                    actions.append(Action("delivery",vehicle.id,zone,offer.recipient,parcel=offer.id,
                                          physical=False,reason="planned completion after operating close"))
                    continue
                p=self.econ.failure_probability
                return_miles=self.net.distance(offer.recipient,offer.merchant)
                nominal_handling=max(1,round(480*offer.handling_scale))
                direct=(q.route_miles+p*return_miles)*cpmi+nominal_handling/3600*self.econ.parcel_handling_per_hour
                direct+=self.econ.switch_cost+p*self.econ.failure_cost+self.consume(q.route_miles)*self.econ.charging_shadow_per_kwh
                # Integrate two predeclared handoff scenarios in the availability score.
                survival=0.75*self.landmark.probability(zone,self.now,self.now-vehicle.state_since,q.duration_s)
                survival+=0.25*self.landmark.probability(zone,self.now,self.now-vehicle.state_since,q.duration_s+420)
                if not self.config.uncertainty:
                    survival=self.landmark.probability(zone,self.now,self.now-vehicle.state_since,q.duration_s)
                actions.append(Action("delivery",vehicle.id,zone,offer.recipient,q.duration_s,q.route_miles,
                                      offer.id,(1-p)*offer.revenue,direct,idle_probability=survival))
            if not self.config.multi_action:
                continue
            destinations=[z for z in ranked if z!=zone and z!=depot][:2]
            other=[z for z in self.net.zones if z!=zone and z!=depot]
            options=[("reposition",z) for z in destinations]
            if other:
                options.append(("cruise",self._random.choice(other)))
            if depot is not None and depot!=zone:
                options.append(("return_depot",depot))
            for kind,target in options:
                miles=self.net.distance(zone,target)
                travel=self.net.travel_seconds(miles,self.now)
                feasible=(self.has_slot(target) and miles<=self.settings["max_optional_miles"]
                          and self.now+travel<horizon and (
                              not self.energy or vehicle.energy_kwh+EPSILON>=self.energy.reserve_kwh+
                              self.consume(miles)+self.to_depot_energy(target)))
                actions.append(Action(kind,vehicle.id,zone,target,travel,miles,direct_cost=cpmi*miles,
                                      physical=feasible,reason="parking, mileage, horizon or battery limit"))
            if self.energy and self.config.charging:
                miles=self.net.distance(zone,depot,same_zone_zero=True)
                used=self.consume(miles)
                gain=max(0,self.energy.target_kwh-vehicle.energy_kwh+used)
                seconds=self.net.travel_seconds(miles,self.now)+ceil(3600*gain/self.energy.charger_kw)
                feasible=(vehicle.energy_kwh+EPSILON>=self.energy.reserve_kwh+used and
                          vehicle.energy_kwh<=self.energy.charge_below_kwh+8 and
                          len(self.charging)+len(self.charge_queue)+sum(v.state is State.TO_CHARGE for v in self.vehicles.values())
                          <self.energy.chargers and self.now+seconds<horizon and miles<=self.settings["max_optional_miles"])
                actions.append(Action("charge",vehicle.id,zone,depot,seconds,miles,direct_cost=cpmi*miles,
                                      energy_credit=self.settings["soc_credit_per_kwh"]*gain,
                                      physical=feasible,reason="charge saturation, SOC, range or horizon"))
        return actions

    def dispatch(self) -> None:
        FleetSimulation.dispatch(self)
        if not self.tick:
            return
        self.tick=False
        if self.pending:
            self.actions["passenger_queue_guard"]+=1
            if self.trace_enabled:
                self.log.append({"time":self.now,"selected":"stay","reason":"known passenger backlog","actions":[]})
            return
        view=self.view()
        selected,evaluated=select(self.candidates_for_actions(view),view,self.config)
        action=selected.action
        self.actions[action.kind]+=1
        if self.trace_enabled:
            self.log.append({"time":self.now,"selected":action.kind,"selected_action":asdict(action),
                             "reason":selected.rationale,"forecast":view.expected,"shock":view.shock,
                             "staged":view.staged,"actions":[asdict(x) for x in evaluated]})
        if action.kind=="stay":
            return
        vehicle=self.vehicles[action.vehicle]
        if action.kind=="delivery":
            parcel=self.offered.pop(action.parcel)
            self.curb.update({parcel.offer.merchant,parcel.offer.recipient})
            self.active[vehicle.id]=parcel
            parcel.vehicle,parcel.started,parcel.outcome=vehicle.id,self.now,ParcelOutcome.ACTIVE
            self.depart(vehicle,parcel.offer.merchant,State.TO_MERCHANT,Purpose.PARCEL_PICKUP)
        elif action.kind=="charge":
            self.depart(vehicle,self.energy.depot,State.TO_CHARGE,Purpose.CHARGER)
        else:
            self.parking[action.destination]+=1
            self.depart(vehicle,action.destination,State.TO_REPOSITION,Purpose.REPOSITION)
