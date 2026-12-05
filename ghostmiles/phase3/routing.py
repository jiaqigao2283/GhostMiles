"""Construct a centerline graph and a deterministic routed OD cache."""
import argparse
import gzip
import hashlib
import json
from dataclasses import dataclass
from heapq import heappop, heappush
from math import asin, cos, inf, radians, sin, sqrt
from pathlib import Path

from ghostmiles.simulation.model import Network

Point = tuple[float, float]
Graph = dict[Point, dict[Point, float]]
CLASSES = frozenset({"Minor", "Primary", "Secondary", "Highway"})


def crow(a: Point, b: Point) -> float:
    """Haversine distance in miles from longitude, latitude pairs."""
    x1, y1, x2, y2 = map(radians, (*a, *b))
    h = sin((y2-y1)/2)**2 + cos(y1)*cos(y2)*sin((x2-x1)/2)**2
    return 7917.52 * asin(sqrt(min(1.0, h)))


def graph_from_features(features: list[dict]) -> Graph:
    """Keep public road classes and connect rounded segment endpoints only."""
    graph: Graph = {}
    for feature in features:
        if feature["attributes"]["Type"] not in CLASSES:
            continue
        for path in feature["geometry"]["paths"]:
            points = [tuple(point[:2]) for point in path]
            if len(points) < 2:
                continue
            a, b = (tuple(round(v, 5) for v in p) for p in (points[0], points[-1]))
            distance = sum(crow(p, q) for p, q in zip(points, points[1:]))
            if a == b or distance <= 0:
                continue
            for start, end in ((a, b), (b, a)):
                edges = graph.setdefault(start, {})
                edges[end] = min(distance, edges.get(end, inf))
    return graph


def shortest(graph: Graph, start: Point) -> dict[Point, float]:
    """Dijkstra over nonnegative street-centerline lengths."""
    distance = {start: 0.0}
    heap = [(0.0, start)]
    while heap:
        cost, node = heappop(heap)
        if cost != distance[node]:
            continue
        for endpoint, weight in graph[node].items():
            candidate = cost + weight
            if candidate < distance.get(endpoint, inf):
                distance[endpoint] = candidate
                heappush(heap, (candidate, endpoint))
    return distance


def build(snapshot: Path, zones: list[dict], snap_max_miles: float = 0.20) -> dict:
    raw = snapshot.read_bytes()
    source = json.loads(gzip.decompress(raw))
    graph = graph_from_features(source["features"])
    if not graph:
        raise ValueError("No usable road edges")
    snaps = {}
    for zone in zones:
        center = (zone["longitude"], zone["latitude"])
        offset, node = min((crow(center, p), p) for p in graph)
        if offset > snap_max_miles:
            raise ValueError(f"Unreachable anchor {zone['id']}: nearest endpoint {offset:.3f} mi")
        snaps[zone["id"]] = (offset, node)
    matrix = {}
    for origin, (start_offset, start) in snaps.items():
        tree = shortest(graph, start)
        matrix[origin] = {}
        for destination, (end_offset, end) in snaps.items():
            if end not in tree:
                raise ValueError(f"Disconnected road anchors: {origin} -> {destination}")
            matrix[origin][destination] = (
                0.0 if origin == destination else round(start_offset + tree[end] + end_offset, 7)
            )
    return {
        "source": source["endpoint"], "bounds": source["bounds"],
        "source_sha256": hashlib.sha256(raw).hexdigest(), "source_features": len(source["features"]),
        "graph_nodes": len(graph), "graph_undirected_edges": sum(map(len, graph.values()))//2,
        "snaps": {zone: {"offset_miles": offset, "node": node} for zone, (offset,node) in snaps.items()},
        "miles": matrix,
    }


@dataclass(frozen=True)
class RoadNetwork(Network):
    """Fixed shortest-distance routes with the base model's synthetic speed clock."""

    matrix: dict[str, dict[str, float]]

    def distance(self, origin: str, destination: str, *, same_zone_zero: bool = False) -> float:
        if origin == destination:
            return super().distance(origin, destination, same_zone_zero=same_zone_zero)
        return self.matrix[origin][destination]

    def hour_start_seconds(self, origin: str, destination: str) -> list[int]:
        """OD travel-time matrix entry across 24 departures on the hour."""
        return [self.travel_seconds(self.distance(origin, destination), t * 3600) for t in range(24)]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("zones", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    matrix = build(args.snapshot, json.loads(args.zones.read_text())["zones"])
    args.output.write_text(json.dumps(matrix, indent=2) + "\n")


if __name__ == "__main__":
    main()
