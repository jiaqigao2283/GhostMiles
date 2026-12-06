"""Generate the Overview's WGS84 reference geometry (build-only: geographiclib==2.1)."""
import json
from math import pi
from pathlib import Path

from geographiclib.geodesic import Geodesic


ROOT = Path(__file__).resolve().parents[1]
MILES_TO_METERS = 1609.344
RADIUS_MILES = 5
# Match the display extract in scripts/build_editorial_atlas.py.
STREET_BOUNDS = [[33.90, -118.73], [34.25, -118.18]]


def build_scope() -> dict:
    scenario = json.loads((ROOT / "configs/phase3/west-la.json").read_text())
    zones = scenario["zones"]
    ucla = next(zone for zone in zones if zone["id"] == "campus")
    lat, lon = ucla["latitude"], ucla["longitude"]
    earth = Geodesic.WGS84

    def distance(a, b):
        return earth.Inverse(lat, lon, a, b)["s12"] / MILES_TO_METERS

    ring = []
    for bearing in range(0, 360, 2):
        point = earth.Direct(lat, lon, bearing, RADIUS_MILES * MILES_TO_METERS)
        ring.append([round(point["lat2"], 7), round(point["lon2"], 7)])
    return {
        "center": [lat, lon],
        "radius_miles": RADIUS_MILES,
        "theoretical_area_sq_miles": pi * RADIUS_MILES ** 2,
        "ring": ring,
        "street_bounds": STREET_BOUNDS,
        "zones": [{**zone, "distance_miles": distance(zone["latitude"], zone["longitude"])}
                  for zone in zones],
    }


if __name__ == "__main__":
    output = ROOT / "web/editorial/scope.json"
    output.write_text(json.dumps(build_scope(), separators=(",", ":")) + "\n", encoding="utf-8")
