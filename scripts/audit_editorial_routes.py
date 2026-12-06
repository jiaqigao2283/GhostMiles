"""Check reconstructed, pinned CAMS shortest paths against the Overview radius."""
import gzip
from heapq import heappop, heappush
import json
from math import inf
from pathlib import Path

from geographiclib.geodesic import Geodesic

from ghostmiles.phase3.routing import CLASSES, crow, graph_from_features


def tree(graph, start):
    distance = {start: 0.0}
    parents = {}
    heap = [(0.0, start)]
    while heap:
        cost, node = heappop(heap)
        if cost != distance[node]:
            continue
        for endpoint, weight in graph[node].items():
            candidate = cost + weight
            if candidate < distance.get(endpoint, inf):
                distance[endpoint] = candidate
                parents[endpoint] = node
                heappush(heap, (candidate, endpoint))
    return distance, parents


def audit():
    root = Path("data/derived/phase3")
    source = json.loads(gzip.decompress((root / "cams-west-la.json.gz").read_bytes()))
    cache = json.loads((root / "od-miles.json").read_text())
    scope = json.loads(Path("web/editorial/scope.json").read_text())
    center = scope["center"]
    centers = {z["id"]: (z["longitude"], z["latitude"]) for z in scope["zones"]}
    graph = graph_from_features(source["features"])
    shapes = {}
    for feature in source["features"]:
        if feature["attributes"]["Type"] not in CLASSES:
            continue
        for raw in feature["geometry"]["paths"]:
            if len(raw) < 2:
                continue
            path = tuple(tuple(point[:2]) for point in raw)
            a, b = (tuple(round(n, 5) for n in point) for point in (path[0], path[-1]))
            cost = sum(crow(p, q) for p, q in zip(path, path[1:]))
            if a != b and cost == graph.get(a, {}).get(b):
                shapes.setdefault((a, b), path)
                shapes.setdefault((b, a), path[::-1])

    def geodesic(a, b):
        return Geodesic.WGS84.Inverse(a[1], a[0], b[1], b[0])["s12"] / 1609.344

    def radius(p):
        return geodesic((center[1], center[0]), p)

    max_vertex = 0.0
    upper = 0.0
    routes = 0
    for origin, snap in cache["snaps"].items():
        start = tuple(snap["node"])
        distance, parents = tree(graph, start)
        for destination, end_snap in cache["snaps"].items():
            if destination == origin:
                continue
            end = tuple(end_snap["node"])
            rebuilt = round(distance[end] + snap["offset_miles"] + end_snap["offset_miles"], 7)
            if abs(rebuilt - cache["miles"][origin][destination]) > 1e-7:
                raise ValueError(f"OD mismatch: {origin} → {destination}")
            path = [centers[destination], end]
            cursor = end
            while cursor != start:
                previous = parents[cursor]
                path.extend(shapes[cursor, previous])
                cursor = previous
            path.append(centers[origin])
            max_vertex = max(max_vertex, *(radius(p) for p in path))
            upper = max(upper, *(max(radius(p), radius(q)) + geodesic(p, q) / 2
                                 for p, q in zip(path, path[1:])))
            routes += 1
    print(f"{routes} directed modeled OD paths reproduced")
    print(f"Farthest path vertex: {max_vertex:.3f} mi")
    print(f"Conservative segment upper bound: {upper:.3f} mi")


if __name__ == "__main__":
    audit()
