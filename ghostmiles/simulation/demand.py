"""Synthetic marked Poisson requests with explicit time and OD assumptions."""

from random import Random

from .config import Scenario
from .model import Request


def generate(scenario: Scenario) -> list[Request]:
    """Generate at most one demand stream per scenario, independent of dispatch."""
    clock = Random(scenario.seed)
    marks = Random(scenario.seed ^ 0xE793E611)
    requests = []
    for window in scenario.windows:
        if not window.requests_per_hour:
            continue
        time = float(window.start)
        pairs = [(a, b) for a, b, _ in window.od_weights]
        weights = [w for _, _, w in window.od_weights]
        while True:
            time += clock.expovariate(window.requests_per_hour / 3600)
            if time >= window.end:
                break
            origin, destination = marks.choices(pairs, weights)[0]
            party = marks.choices(range(1, len(scenario.party_weights) + 1), scenario.party_weights)[0]
            arrival = int(time)
            requests.append(Request(len(requests), arrival, origin, destination, party,
                                    arrival + scenario.fleet.max_wait_seconds))
    return requests
