"""Shortest path and data validity checks, including isolated road segments."""
import gzip
import json
import tempfile
import unittest
from pathlib import Path

from ghostmiles.phase3.routing import build, graph_from_features, shortest


def segment(a, b, road_class="Primary"):
    return {"attributes": {"Type": road_class}, "geometry": {"paths": [[a, b]]}}


class StreetGraphTests(unittest.TestCase):
    def test_paths_use_network_and_discard_noncar_segments(self):
        a, b, c, remote = (0, 0), (0.01, 0.01), (0.02, 0), (0.03, 0)
        graph = graph_from_features([segment(a, b), segment(b, c), segment(c, remote, "Pedestrian Walkway")])
        self.assertGreater(shortest(graph, a)[c], 1.9)
        self.assertNotIn(remote, graph)
        self.assertAlmostEqual(shortest(graph, c)[a], shortest(graph, a)[c])

    def test_disconnected_anchor_has_no_silent_fallback(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "fixture.gz"
            features = [segment((0, 0), (0.01, 0)), segment((1, 0), (1.01, 0))]
            path.write_bytes(gzip.compress(json.dumps({"features": features}).encode()))
            with self.assertRaisesRegex(ValueError, "Disconnected road anchors"):
                build(path, [
                    {"id": "a", "longitude": 0, "latitude": 0}, {"id": "b", "longitude": 1, "latitude": 0}
                ])
