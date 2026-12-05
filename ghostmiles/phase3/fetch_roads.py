"""Cache the bounded LA County CAMS public feature-service response."""
import argparse
import gzip
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ENDPOINT = "https://services.arcgis.com/RmCCgQtiZLDCtblq/arcgis/rest/services/eGIS_Addressing_ROAD_LINES/FeatureServer/0/query"
BOUNDS = "-118.520,33.993,-118.38,34.093"
PARAMS = {
    "where": "1=1", "geometry": BOUNDS, "inSR": "4326",
    "geometryType": "esriGeometryEnvelope", "spatialRel": "esriSpatialRelIntersects",
    "f": "json",
}


def query(**overrides) -> dict:
    url = ENDPOINT + "?" + urlencode(PARAMS | overrides)
    request = Request(url, headers={"User-Agent": "GhostMiles local research/1.0"})
    with urlopen(request, timeout=45) as response:
        result = json.load(response)
    if "error" in result:
        raise ValueError(result["error"])
    return result


def fetch(path: Path) -> None:
    if path.exists():
        raise FileExistsError(f"Existing snapshot: {path}; fetch to a new path to update")
    expected = query(returnCountOnly="true")["count"]
    features = []
    for offset in range(0, expected, 2000):
        page = query(outFields="OBJECTID,Type,Elevation,Status,DrivingDir", outSR="4326",
                     returnGeometry="true", resultOffset=offset, resultRecordCount=2000,
                     orderByFields="OBJECTID ASC")
        features.extend(page["features"])
    ids = [row["attributes"]["OBJECTID"] for row in features]
    if len(ids) != expected or ids != sorted(set(ids)) or query(returnCountOnly="true")["count"] != expected:
        raise ValueError("Feature inventory changed or pagination was incomplete")
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {"endpoint": ENDPOINT, "bounds": BOUNDS, "features": features}
    path.write_bytes(gzip.compress(json.dumps(data, separators=(",", ":")).encode(), mtime=0))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    fetch(parser.parse_args().output)
