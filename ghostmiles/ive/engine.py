"""Sequential parcel state machine integrated with passenger-first dispatch."""
from collections import Counter
from math import isfinite, sqrt

from ghostmiles.phase3.demand import Forecast
from ghostmiles.phase3.policy import Policy, Stay
from ghostmiles.phase3.reposition import FleetSimulation
from ghostmiles.simulation.config import Scenario
from ghostmiles.simulation.engine import EPSILON, Event, Result
from ghostmiles.simulation.model import Purpose, Request, State, Vehicle
from ghostmiles.simulation.policy import Candidate

from .model import Economic, Offer, Parcel, ParcelOutcome as O, ServiceDraw
from .survival import Availability
from .valuation import Quote, book_quote, poisson_tail


class DualFleet(FleetSimulation):
    """One explicit event calendar, one request at a time per vehicle."""

    def __init__(self, scenario: Scenario, strategy: str, *, weekend: bool,
                 forecast: Forecast, availability: Availability,
                 economics: Economic = Economic(), reposition: Policy | None = None, curb_slots: int = 1,
                 cargo_capacity: int = 65) -> None:
        super().__init__(scenario, reposition or Stay(), weekend=weekend)
        self.strategy, self.forecast, self.availability = strategy, forecast, availability
        self.econ, self.curb_slots, self.cargo_capacity = economics, curb_slots, cargo_capacity
        self.parcels: dict[int,Parcel] = {}
        self.draws: dict[int,ServiceDraw] = {}
        self.offered: dict[int,Parcel] = {}
        self.active: dict[int,Parcel] = {}
        self.curb: Counter[str] = Counter()
        self.quotes: list[dict] = []
        self.handling_seconds = 0
        self.dedicated = {len(self.vehicles)-1,len(self.vehicles)-2} if strategy == "dedicated" else set()

    def candidates(self, request: Request) -> tuple[Candidate, ...]:
        return tuple(c for c in super().candidates(request) if c.vehicle_id not in self.dedicated)

    def run_dual(self, requests: list[Request], parcels: list[tuple[Offer, ServiceDraw]]) -> Result:
        for offer, draw in parcels:
            if (offer.id in self.parcels or offer.merchant not in self.net.zones or offer.recipient not in self.net.zones
                    or not 0 <= offer.arrival <= offer.ready <= offer.pickup_by < offer.deliver_by
                    or not offer.arrival <= offer.recipient_ready <= offer.deliver_by
                    or offer.arrival >= self.scenario.horizon_seconds or offer.liters <= 0
                    or not isfinite(offer.revenue) or offer.revenue < 0
                    or not isfinite(offer.handling_scale) or offer.handling_scale <= 0
                    or min(draw.load_s,draw.unload_s,draw.return_s) <= 0
                    or (draw.cancel_at is not None and draw.cancel_at < offer.arrival)):
                raise ValueError(f"Invalid parcel {offer}")
            self.parcels[offer.id], self.draws[offer.id] = Parcel(offer), draw
            self.schedule(offer.arrival,"parcel_offer",offer.id)
            self.schedule(offer.pickup_by,"parcel_expire",offer.id)
            if draw.cancel_at is not None:
                self.schedule(draw.cancel_at,"parcel_cancel",offer.id)
        result = super().run(requests)
        if self.active or self.offered or any(self.curb.values()) or any(
            p.outcome in {O.ACTIVE,O.WAITING} for p in self.parcels.values()
        ):
            raise RuntimeError("Parcel conservation failure")
        return result

    def handle(self, event: Event) -> None:
        if event.kind == "parcel_offer":
            self.offered[event.subject] = self.parcels[event.subject]
        elif event.kind in {"parcel_expire","parcel_cancel"}:
            if parcel := self.offered.pop(event.subject,None):
                parcel.outcome = O.EXPIRED if event.kind == "parcel_expire" else O.CANCELED
                parcel.finished = self.now
        elif event.kind == "parcel_handoff":
            self.handoff(self.vehicles[event.subject])
        else:
            super().handle(event)

    def eligible_quote(self, v: Vehicle, offer: Offer, idle: int) -> Quote | None:
        a = self.net.distance(v.zone,offer.merchant)
        b = self.net.distance(offer.merchant,offer.recipient)
        back = self.net.distance(offer.recipient,offer.merchant)
        energy = self.consume(a+b)
        if self.energy:
            need = self.energy.reserve_kwh + max(
                self.consume(a+b+back)+self.to_depot_energy(offer.merchant),
                energy+self.to_depot_energy(offer.recipient))
            if v.energy_kwh + EPSILON < need:
                return None
        # Known windows and upper planning allowances. Actual motion and handoff can still overrun.
        handling = round(240*offer.handling_scale)
        load = max(self.now+self.net.travel_seconds(a,self.now),offer.ready) + handling
        finish = max(load+self.net.travel_seconds(b,load),offer.recipient_ready) + handling
        if load > offer.pickup_by or finish > offer.deliver_by:
            return None
        duration = finish-self.now
        probability = self.availability.probability(v.zone,v.state_since,self.now,duration)
        if self.strategy == "no_idle":
            probability = 1.0
        forecast = self.forecast.predict(self.now,duration,self.weekend,tuple(
             a for a in self.history if a.time >= self.now-3600))
        demand = forecast[v.zone]
        inflated = demand if self.strategy == "no_uncertainty" else demand+0.6*sqrt(demand)
        local = self.parking[v.zone]
        risk = poisson_tail(inflated,max(0,local-1))
        costs = self.scenario.costs
        per_mile = costs.nonenergy_mile + self.consume(1)*costs.electricity_kwh
        positioning = self.econ.positioning_per_staged_vehicle * (
            forecast[offer.recipient]/(1+self.parking[offer.recipient]) - demand/(1+local))
        return book_quote(vehicle=v.id,zone=v.zone,idle=idle,duration=duration,mileage=a+b,return_miles=back,
                          load_s=2*handling,revenue=offer.revenue,failure=self.econ.failure_probability,
                          survival=probability,risk=risk,per_mile=per_mile,energy=energy,positioning=positioning,
                          econ=self.econ,opportunity=self.strategy != "no_opportunity")

    def permitted(self, quote: Quote) -> bool:
        policy = self.strategy
        if policy in {"offpeak","dedicated","greedy"}:
            return policy != "offpeak" or self.now//3600 in {10,11,12,13,14,19,20,21}
        if quote.value <= 0:
            return False
        if policy == "opportunity":
            return True
        if policy == "no_adaptive":
            return quote.idle_count > self.econ.peak_reserve
        return quote.idle_count > self.econ.peak_reserve and quote.risk <= self.econ.max_risk

    def dispatch(self) -> None:
        super().dispatch()
        if self.strategy == "baseline" or (self.pending and not self.dedicated):
            return
        if not self.offered or self.now >= self.scenario.horizon_seconds:
            return
        for parcel in sorted(self.offered.values(),key=lambda p:(p.offer.pickup_by,p.offer.id)):
            offer = parcel.offer
            curbs = {offer.merchant,offer.recipient}
            if offer.liters > self.cargo_capacity or any(self.curb[z] >= self.curb_slots for z in curbs):
                continue
            idle = [v for v in self.vehicles.values() if v.state is State.PARKED
                    and (not self.dedicated or v.id in self.dedicated)]
            quotes = [q for v in idle if (q := self.eligible_quote(v,offer,len(idle))) is not None]
            if not quotes:
                continue
            rank = (lambda q:(q.route_miles,q.vehicle)) if self.strategy in {"greedy","offpeak","dedicated"} else (
                lambda q:(-q.value,q.vehicle))
            approved = sorted((q for q in quotes if self.permitted(q)),key=rank)
            quote = approved[0] if approved else min(quotes,key=rank)
            self.quotes.append({"offer":offer.id,"time":self.now,"accepted":bool(approved),
                                "parked_since":self.vehicles[quote.vehicle].state_since,**vars(quote)})
            if not approved:
                continue
            v = self.vehicles[quote.vehicle]
            self.curb.update(curbs)
            self.active[v.id] = parcel
            del self.offered[offer.id]
            parcel.vehicle,parcel.started,parcel.outcome = v.id,self.now,O.ACTIVE
            self.depart(v,offer.merchant,State.TO_MERCHANT,Purpose.PARCEL_PICKUP)

    def finish_leg(self, vehicle: Vehicle, destination: str) -> None:
        marks = {
            State.TO_MERCHANT:(State.LOADING,"load_s","ready"),
            State.TO_RECIPIENT:(State.UNLOADING,"unload_s","recipient_ready"),
            State.TO_RETURN:(State.RETURNING,"return_s",None),
        }
        if vehicle.state not in marks:
            super().finish_leg(vehicle,destination)
            return
        parcel = self.active[vehicle.id]
        target, duration, ready = marks[vehicle.state]
        holding = getattr(self.draws[parcel.offer.id],duration)
        start = max(self.now,getattr(parcel.offer,ready)) if ready else self.now
        parcel.handling_seconds += holding
        self.handling_seconds += holding
        vehicle.zone = destination
        self.transition(vehicle,target)
        self.schedule(start+holding,"parcel_handoff",vehicle.id)

    def handoff(self, vehicle: Vehicle) -> None:
        parcel = self.active[vehicle.id]
        offer = parcel.offer
        draw = self.draws[offer.id]
        if vehicle.state is State.LOADING:
            if self.now > offer.pickup_by or draw.merchant_failure:
                self.finish_parcel(vehicle,O.MERCHANT_FAILED)
            else:
                parcel.loaded = self.now
                self.depart(vehicle,offer.recipient,State.TO_RECIPIENT,Purpose.CARGO)
        elif vehicle.state is State.UNLOADING:
            if draw.recipient_failure or self.now > offer.deliver_by:
                parcel.failure = O.RECIPIENT_FAILED if draw.recipient_failure else O.LATE_RETURN
                self.depart(vehicle,offer.merchant,State.TO_RETURN,Purpose.CARGO_RETURN)
            else:
                self.finish_parcel(vehicle,O.COMPLETED)
        elif vehicle.state is State.RETURNING:
            if parcel.failure is None:
                raise RuntimeError("Returning cargo requires a failed handoff")
            self.finish_parcel(vehicle,parcel.failure)
        else:
            raise RuntimeError("Parcel handoff in invalid state")

    def finish_parcel(self, vehicle: Vehicle, outcome: O) -> None:
        parcel = self.active.pop(vehicle.id)
        parcel.outcome,parcel.finished = outcome,self.now
        self.curb.subtract({parcel.offer.merchant,parcel.offer.recipient})
        self.transition(vehicle,State.PARCEL_DONE)
        if self.energy and vehicle.energy_kwh < self.energy.charge_below_kwh:
            self.depart(vehicle,self.energy.depot,State.TO_CHARGE,Purpose.CHARGER)
        else:
            self.park(vehicle)
