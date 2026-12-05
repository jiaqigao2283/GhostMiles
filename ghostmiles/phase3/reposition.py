"""Engine integration for passenger-priority, capacity-constrained idle moves."""
from collections import Counter
from math import isfinite
from time import perf_counter_ns

from ghostmiles.simulation.engine import EPSILON, Event, Simulation
from ghostmiles.simulation.model import Purpose, State

from .demand import Arrival
from .policy import Move, MoveTelemetry, Policy, Snapshot, Stay


class FleetSimulation(Simulation):
    """Expose only staged supply, admissible moves and already-arrived demand."""

    def __init__(self, scenario, policy: Policy, *, weekend: bool, interval: int = 1800,
                 horizon: int = 1800, max_miles: float = 3.0, budget: int = 3):
        super().__init__(scenario)
        if interval <= 0 or horizon <= 0 or not isfinite(max_miles) or max_miles <= 0 or budget < 0:
            raise ValueError("Invalid relocation control parameters")
        if self.energy:
            depot = self.energy.depot
            if any(
                self.consume(self.net.distance(depot, zone, same_zone_zero=True)) + self.to_depot_energy(zone)
                > self.energy.target_kwh - self.energy.reserve_kwh + EPSILON
                for zone in self.net.zones
            ):
                raise ValueError("Routed round trip from charger exceeds target energy")
            if any(v.energy_kwh < self.energy.reserve_kwh + self.to_depot_energy(v.zone) - EPSILON
                   for v in self.vehicles.values()):
                raise ValueError("Starting vehicles cannot preserve reserve on depot return")
        self.controller = policy
        self.weekend = weekend
        self.horizon = horizon
        self.max_miles = max_miles
        self.budget = budget
        self.tick_pending = False
        self.history: list[Arrival] = []
        self.telemetry = MoveTelemetry(Counter())
        if not isinstance(policy, Stay):
            for now in range(interval, scenario.horizon_seconds, interval):
                self.schedule(now, "rebalance", -1)

    def handle(self, event: Event) -> None:
        if event.kind == "rebalance":
            self.tick_pending = True
            return
        super().handle(event)
        if event.kind == "arrival":
            self.history.append(Arrival(self.now, self.jobs[event.subject].request.origin))

    def snapshot(self) -> Snapshot:
        zones = self.net.zones
        free = tuple((z, zones[z].parking_slots - self.parking[z]) for z in zones)
        moves = []
        for vehicle in self.vehicles.values():
            if vehicle.state is not State.PARKED:
                continue
            for destination, slots in free:
                if slots <= 0 or destination == vehicle.zone:
                    continue
                miles = self.net.distance(vehicle.zone, destination)
                seconds = self.net.travel_seconds(miles, self.now)
                if miles > self.max_miles or self.now + seconds >= self.scenario.horizon_seconds:
                    continue
                if self.energy and vehicle.energy_kwh + EPSILON < (
                    self.consume(miles) + self.to_depot_energy(destination) + self.energy.reserve_kwh
                ):
                    continue
                moves.append(Move(vehicle.id, vehicle.zone, destination, miles, seconds))
        return Snapshot(self.now, min(self.horizon, self.scenario.horizon_seconds - self.now),
                        self.weekend, tuple(a for a in self.history if a.time >= self.now - 3600),
                        tuple((z, self.parking[z]) for z in zones), free, tuple(moves), self.budget)

    def dispatch(self) -> None:
        super().dispatch()
        if not self.tick_pending:
            return
        self.tick_pending = False
        if self.pending:
            self.telemetry.statuses["queued_passenger_guard"] += 1
            return
        view = self.snapshot()
        started = perf_counter_ns()
        decision = self.controller.choose(view)
        elapsed = perf_counter_ns() - started
        self.telemetry.ticks += 1
        self.telemetry.runtime_ns += elapsed
        self.telemetry.max_ns = max(self.telemetry.max_ns, elapsed)
        self.telemetry.statuses[decision.status] += 1
        self.telemetry.objective_sum += decision.objective or 0
        selected = decision.moves
        used_slots = Counter(move.destination for move in selected)
        eligible = set(view.moves)
        free = dict(view.free_slots)
        if (len(selected) > view.budget or len({move.vehicle for move in selected}) != len(selected)
                or any(move not in eligible for move in selected)
                or any(count > free[zone] for zone, count in used_slots.items())):
            raise ValueError("Repositioning policy returned an infeasible reservation plan")
        for move in selected:
            self.parking[move.destination] += 1
            self.depart(self.vehicles[move.vehicle], move.destination, State.TO_REPOSITION, Purpose.REPOSITION)
