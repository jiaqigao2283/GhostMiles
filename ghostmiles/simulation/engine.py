"""Deterministic discrete-event state machine for passenger service."""

from collections import Counter, deque
from dataclasses import dataclass, field
from heapq import heappop, heappush
from itertools import count
from math import ceil

from .config import Scenario
from .model import Job, Ledger, Leg, Outcome, Purpose, Request, State, Vehicle
from .policy import Candidate, DispatchPolicy, NearestPickup

EPSILON = 1e-9
TRANSITIONS = {
    State.PARKED: {State.TO_PICKUP, State.TO_CHARGE, State.TO_REPOSITION, State.TO_MERCHANT},
    State.TO_PICKUP: {State.PICKUP},
    State.PICKUP: {State.OCCUPIED},
    State.OCCUPIED: {State.DROPOFF},
    State.DROPOFF: {State.PARKED, State.TO_PARK, State.TO_CHARGE},
    State.TO_MERCHANT: {State.LOADING},
    State.LOADING: {State.TO_RECIPIENT, State.PARCEL_DONE},
    State.TO_RECIPIENT: {State.UNLOADING},
    State.UNLOADING: {State.TO_RETURN, State.PARCEL_DONE},
    State.TO_RETURN: {State.RETURNING},
    State.RETURNING: {State.PARCEL_DONE},
    State.PARCEL_DONE: {State.PARKED, State.TO_PARK, State.TO_CHARGE},
    State.TO_PARK: {State.PARKED},
    State.TO_REPOSITION: {State.PARKED},
    State.TO_CHARGE: {State.CHARGE_QUEUE},
    State.CHARGE_QUEUE: {State.CHARGING},
    State.CHARGING: {State.PARKED, State.TO_PARK},
}


@dataclass(order=True, frozen=True)
class Event:
    time: int
    priority: int
    sequence: int
    kind: str = field(compare=False)
    subject: int = field(compare=False)
    destination: str = field(compare=False, default="")


@dataclass
class Result:
    scenario: Scenario
    jobs: dict[int, Job]
    vehicles: dict[int, Vehicle]
    ledger: Ledger
    end: int
    initial_kwh: float


class Simulation:
    """Run one event calendar with explicit vehicle, request and resource states."""

    def __init__(self, scenario: Scenario, policy: DispatchPolicy | None = None):
        self.scenario = scenario
        self.fleet = scenario.fleet
        self.net = scenario.network
        self.energy = scenario.energy
        self.policy = policy if policy is not None else NearestPickup()
        self.calendar: list[Event] = []
        self.sequence = count()
        self.now = 0
        self.jobs: dict[int, Job] = {}
        self.pending: dict[int, Job] = {}
        self.vehicles: dict[int, Vehicle] = {}
        self.parking: Counter[str] = Counter()
        self.charge_queue: deque[tuple[int, int]] = deque()
        self.charging: set[int] = set()
        self.ledger = Ledger()
        parking_candidates = sorted(self.net.zones, key=lambda zone: (
            self.net.distance(scenario.fleet.start_zone, zone, same_zone_zero=True), zone
        ))
        initial = self.energy.capacity_kwh * self.energy.initial_fraction if self.energy else 0.0
        for vid in range(self.fleet.vehicles):
            zone = next(z for z in parking_candidates if self.has_slot(z))
            self.parking[zone] += 1
            self.vehicles[vid] = Vehicle(vid, zone, initial)
        self.initial_kwh = initial * self.fleet.vehicles
        self.started = False

    def schedule(self, time: int, kind: str, subject: int, destination: str = "") -> None:
        priority = {"arrival": 1, "deadline": 2}.get(kind, 0)
        if time < self.now:
            raise RuntimeError("Cannot schedule an event in the past")
        heappush(self.calendar, Event(time, priority, next(self.sequence), kind, subject, destination))

    def has_slot(self, zone: str) -> bool:
        return self.parking[zone] < self.net.zones[zone].parking_slots

    def transition(self, vehicle: Vehicle, target: State) -> None:
        if target not in TRANSITIONS[vehicle.state]:
            raise RuntimeError(f"Illegal vehicle transition {vehicle.state.value} -> {target.value}")
        if vehicle.state is State.PARKED:
            self.ledger.parked_seconds += self.now - vehicle.state_since
            self.parking[vehicle.zone] -= 1
        self.ledger.trace.append((self.now, vehicle.id, vehicle.state.value, target.value))
        vehicle.state = target
        vehicle.state_since = self.now

    def consume(self, miles: float) -> float:
        return self.energy.kwh_per_mile * miles if self.energy else 0.0

    def to_depot_energy(self, zone: str) -> float:
        if not self.energy:
            return 0.0
        return self.consume(self.net.distance(zone, self.energy.depot, same_zone_zero=True))

    def depart(self, vehicle: Vehicle, destination: str, state: State, purpose: Purpose) -> None:
        same_zone_zero = purpose in {Purpose.PARKING, Purpose.CHARGER}
        miles = self.net.distance(vehicle.zone, destination, same_zone_zero=same_zone_zero)
        consumption = self.consume(miles)
        if self.energy and vehicle.energy_kwh - consumption < self.energy.reserve_kwh - EPSILON:
            raise RuntimeError("Vehicle would breach its battery reserve")
        self.transition(vehicle, state)
        arrive = self.now + self.net.travel_seconds(miles, self.now)
        vehicle.energy_kwh -= consumption
        self.ledger.legs.append(Leg(vehicle.id, vehicle.zone, destination, purpose,
                                    self.now, arrive, miles, consumption))
        self.schedule(arrive, "leg_done", vehicle.id, destination)

    def candidates(self, request: Request) -> tuple[Candidate, ...]:
        if request.party > self.fleet.seats:
            return ()
        occupied = self.net.distance(request.origin, request.destination)
        minimum = self.energy.reserve_kwh + self.to_depot_energy(request.destination) if self.energy else 0.0
        result = []
        for v in self.vehicles.values():
            if v.state is not State.PARKED:
                continue
            miles = self.net.distance(v.zone, request.origin)
            seconds = self.net.travel_seconds(miles, self.now) + self.fleet.pickup_seconds
            if self.now + seconds > request.deadline:
                continue
            if v.energy_kwh + EPSILON < self.consume(miles + occupied) + minimum:
                continue
            result.append(Candidate(v.id, v.zone, seconds, miles, v.energy_kwh))
        return tuple(result)

    def dispatch(self) -> None:
        for rid, job in list(self.pending.items()):
            candidates = self.candidates(job.request)
            selected = self.policy.choose(job.request, candidates)
            if selected is None:
                continue
            if selected not in {candidate.vehicle_id for candidate in candidates}:
                raise ValueError("Dispatch policy returned an ineligible vehicle")
            vehicle = self.vehicles[selected]
            job.assigned, job.vehicle, job.outcome = self.now, vehicle.id, Outcome.ASSIGNED
            vehicle.job = rid
            del self.pending[rid]
            self.depart(vehicle, job.request.origin, State.TO_PICKUP, Purpose.PICKUP)

    def park(self, vehicle: Vehicle) -> None:
        available = [
            (self.net.distance(vehicle.zone, zone, same_zone_zero=True), zone)
            for zone in self.net.zones if self.has_slot(zone)
        ]
        # A vehicle outside parking accounts for itself, so a global slot must exist.
        if self.energy:
            available = [(miles, zone) for miles, zone in available
                         if vehicle.energy_kwh + EPSILON >= self.energy.reserve_kwh +
                         self.consume(miles) + self.to_depot_energy(zone)]
        if not available:
            if self.energy and vehicle.state in {State.DROPOFF, State.PARCEL_DONE}:
                self.depart(vehicle, self.energy.depot, State.TO_CHARGE, Purpose.CHARGER)
                return
            raise RuntimeError("No reachable parking. Check parking and depot configuration.")
        _, zone = min(available, key=lambda row: (row[0], row[1] != vehicle.zone, row[1]))
        self.parking[zone] += 1
        if zone == vehicle.zone:
            self.transition(vehicle, State.PARKED)
        else:
            self.depart(vehicle, zone, State.TO_PARK, Purpose.PARKING)

    def recharge(self) -> None:
        if not self.energy:
            raise RuntimeError("Charging event in energy-disabled scenario")
        while self.charge_queue and len(self.charging) < self.energy.chargers:
            vid, joined = self.charge_queue.popleft()
            vehicle = self.vehicles[vid]
            self.ledger.charge_queue_seconds.append(self.now - joined)
            self.transition(vehicle, State.CHARGING)
            self.charging.add(vid)
            gain = max(0.0, self.energy.target_kwh - vehicle.energy_kwh)
            seconds = max(1, ceil(3600 * gain / self.energy.charger_kw))
            self.schedule(self.now + seconds, "charge_done", vid)

    def finish_leg(self, vehicle: Vehicle, destination: str) -> None:
        vehicle.zone = destination
        if vehicle.state is State.TO_PICKUP:
            self.transition(vehicle, State.PICKUP)
            self.schedule(self.now + self.fleet.pickup_seconds, "pickup_done", vehicle.id)
        elif vehicle.state is State.OCCUPIED:
            self.transition(vehicle, State.DROPOFF)
            self.schedule(self.now + self.fleet.dropoff_seconds, "dropoff_done", vehicle.id)
        elif vehicle.state in {State.TO_PARK, State.TO_REPOSITION}:
            self.transition(vehicle, State.PARKED)
        elif vehicle.state is State.TO_CHARGE:
            self.transition(vehicle, State.CHARGE_QUEUE)
            self.charge_queue.append((vehicle.id, self.now))
            self.recharge()
        else:
            raise RuntimeError("Leg completed for a stationary vehicle")

    def handle(self, event: Event) -> None:
        if event.kind == "arrival":
            self.pending[event.subject] = self.jobs[event.subject]
            return
        if event.kind == "deadline":
            job = self.pending.pop(event.subject, None)
            if job:
                job.outcome = Outcome.EXPIRED
            return
        vehicle = self.vehicles[event.subject]
        if event.kind == "leg_done":
            self.finish_leg(vehicle, event.destination)
        elif event.kind == "charge_done":
            if not self.energy:
                raise RuntimeError("Invalid charging event")
            self.charging.remove(vehicle.id)
            gain = max(0.0, self.energy.target_kwh - vehicle.energy_kwh)
            vehicle.energy_kwh += gain
            self.ledger.supplied_kwh += gain
            self.ledger.charge_sessions += 1
            self.park(vehicle)
            self.recharge()
        else:
            if vehicle.job is None:
                raise RuntimeError("Passenger service event has no assigned request")
            job = self.jobs[vehicle.job]
            if event.kind == "pickup_done":
                if not self.now <= job.request.deadline or vehicle.state is not State.PICKUP:
                    raise RuntimeError("Pickup was late or vehicle was in an invalid state")
                job.picked_up, job.outcome = self.now, Outcome.ONBOARD
                vehicle.passengers = job.request.party
                self.depart(vehicle, job.request.destination, State.OCCUPIED, Purpose.PASSENGER)
            elif event.kind == "dropoff_done":
                if vehicle.state is not State.DROPOFF:
                    raise RuntimeError("Vehicle was not at drop-off")
                job.dropped_off, job.outcome = self.now, Outcome.COMPLETED
                vehicle.job, vehicle.passengers = None, 0
                if self.energy and vehicle.energy_kwh < self.energy.charge_below_kwh:
                    self.depart(vehicle, self.energy.depot, State.TO_CHARGE, Purpose.CHARGER)
                else:
                    self.park(vehicle)
            else:
                raise RuntimeError(f"Unknown event {event.kind!r}")

    def run(self, requests: list[Request]) -> Result:
        if self.started:
            raise RuntimeError("Use a new Simulation for each experiment")
        self.started = True
        for r in sorted(requests, key=lambda request: (request.arrival, request.id)):
            if (type(r.id) is not int or r.id in self.jobs or type(r.arrival) is not int
                    or type(r.deadline) is not int or r.deadline <= r.arrival
                    or not 0 <= r.arrival < self.scenario.horizon_seconds
                    or r.origin not in self.net.zones or r.destination not in self.net.zones
                    or type(r.party) is not int or r.party < 1):
                raise ValueError(f"Invalid request {r}")
            self.jobs[r.id] = Job(r)
            self.schedule(r.arrival, "arrival", r.id)
            self.schedule(r.deadline, "deadline", r.id)
        if self.energy:
            for vehicle in self.vehicles.values():
                if vehicle.energy_kwh < self.energy.charge_below_kwh:
                    self.depart(vehicle, self.energy.depot, State.TO_CHARGE, Purpose.CHARGER)
        while self.calendar:
            self.now = self.calendar[0].time
            while self.calendar and self.calendar[0].time == self.now:
                self.handle(heappop(self.calendar))
            self.dispatch()
        end = max(self.scenario.horizon_seconds,
                  *(vehicle.state_since for vehicle in self.vehicles.values()),
                  *(job.request.deadline for job in self.jobs.values() if job.outcome is Outcome.EXPIRED))
        if (self.pending or self.charging or self.charge_queue
                or any(j.outcome not in {Outcome.EXPIRED, Outcome.COMPLETED} for j in self.jobs.values())
                or any(v.state is not State.PARKED or v.job is not None or v.passengers for v in self.vehicles.values())
                or sum(self.parking.values()) != self.fleet.vehicles
                or any(not 0 <= n <= self.net.zones[z].parking_slots for z, n in self.parking.items())):
            raise RuntimeError("Simulation failed to conserve requests, vehicles or resource state")
        self.ledger.parked_seconds += sum(end - vehicle.state_since for vehicle in self.vehicles.values())
        return Result(self.scenario, self.jobs, self.vehicles, self.ledger, end, self.initial_kwh)
