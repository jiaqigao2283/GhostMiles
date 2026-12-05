"""Exact optional integral min-cost flow for one relocation decision epoch."""
from dataclasses import dataclass
from math import ceil, inf, isfinite

from .demand import Forecast
from .policy import Balancing, Decision, Move, Snapshot, targets

TOLERANCE = 1e-10
Node = tuple[str, str | int]


@dataclass
class Edge:
    end: Node
    reverse: int
    capacity: int
    cost: float


class Flow:
    """Small residual graph with deterministic successive shortest augmentation."""

    def __init__(self):
        self.graph: dict[Node, list[Edge]] = {}

    def add(self, start: Node, end: Node, capacity: int, cost: float) -> Edge:
        if capacity < 0 or not isfinite(cost):
            raise ValueError("Invalid capacity or arc cost")
        a = self.graph.setdefault(start, [])
        b = self.graph.setdefault(end, [])
        forward = Edge(end, len(b), capacity, cost)
        b.append(Edge(start, len(a), 0, -cost))
        a.append(forward)
        return forward

    def solve(self, source: Node, sink: Node, budget: int) -> float:
        objective = 0.0
        for _ in range(budget):
            # Bellman-Ford handles negative marginal staging rewards and reverse arcs.
            distances = {source: 0.0}
            predecessor: dict[Node, tuple[Node, int]] = {}
            for _ in range(len(self.graph)-1):
                changed = False
                for start, edges in self.graph.items():
                    if start not in distances:
                        continue
                    for index, edge in enumerate(edges):
                        value = distances[start] + edge.cost
                        if edge.capacity and value < distances.get(edge.end, inf) - TOLERANCE:
                            distances[edge.end] = value
                            predecessor[edge.end] = (start, index)
                            changed = True
                if not changed:
                    break
            if distances.get(sink, inf) >= -TOLERANCE:
                break
            objective += distances[sink]
            cursor = sink
            seen = set()
            while cursor != source:
                if cursor in seen or cursor not in predecessor:
                    raise ArithmeticError("Invalid residual predecessor chain")
                seen.add(cursor)
                step, index = predecessor[cursor]
                edge = self.graph[step][index]
                edge.capacity -= 1
                self.graph[cursor][edge.reverse].capacity += 1
                cursor = step
        return objective


def allocate(view: Snapshot, gaps: dict[str, float], mile_penalty: float,
             arc_cap: int = 6000) -> Decision:
    """Minimize move cost minus diminishing deficit reduction, with optional flow."""
    if not isfinite(mile_penalty) or mile_penalty < 0:
        raise ValueError("Mileage penalty must be finite and nonnegative")
    if len(view.moves) > arc_cap:
        return Decision(status="graph_limit")
    network = Flow()
    source, sink = ("super", "source"), ("super", "sink")
    surplus = {z: max(0, int(-gap)) for z, gap in gaps.items()}
    for zone, count in surplus.items():
        if count:
            network.add(source, ("origin", zone), count, 0.0)
    destinations = set()
    for zone, spaces in view.free_slots:
        slots = max(0, min(spaces, ceil(gaps[zone])))
        for unit in range(slots):
            destinations.add(zone)
            network.add(("destination", zone), sink, 1, -(gaps[zone] - unit))
    choices: list[tuple[Move, Edge]] = []
    linked_vehicles = set()
    for move in view.moves:
        if not surplus[move.origin] or move.destination not in destinations:
            continue
        if move.vehicle not in linked_vehicles:
            network.add(("origin", move.origin), ("vehicle", move.vehicle), 1, 0.0)
            linked_vehicles.add(move.vehicle)
        cost = mile_penalty * move.miles + 0.04 * move.seconds / 60
        choices.append((move, network.add(("vehicle", move.vehicle), ("destination", move.destination), 1, cost)))
    if not choices or not view.budget:
        return Decision(status="optimal_no_move", objective=0.0)
    value = network.solve(source, sink, view.budget)
    moves = tuple(move for move, edge in choices if edge.capacity == 0)
    return Decision(moves, "optimal" if moves else "optimal_no_move", value)


class Optimized:
    """Bound the graph and use a feasible greedy fallback when exact flow is unavailable."""

    def __init__(self, forecast: Forecast, mile_penalty: float, arc_cap: int = 6000):
        self.forecast, self.mile_penalty, self.arc_cap = forecast, mile_penalty, arc_cap
        self.fallback = Balancing(forecast, mile_penalty)

    def choose(self, view: Snapshot) -> Decision:
        _, gaps = targets(view, self.forecast)
        try:
            plan = allocate(view, gaps, self.mile_penalty, self.arc_cap)
            if plan.status != "graph_limit":
                return plan
            reason = plan.status
        except ArithmeticError:
            reason = "numeric_failure"
        return Decision(self.fallback.choose(view).moves, f"fallback_{reason}")
