"""Build the Overview street, coast and park layers from Census 2025 TIGER/Line."""
import argparse
import gzip
import hashlib
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

import shapefile
from shapely import box, make_valid
from shapely.geometry import LineString, shape

from scripts.build_west_la_map import ARTERIAL, ROAD_CLASSES


BOUNDS = (-118.73, 33.90, -118.18, 34.25)
PARK_CLASSES = {"K2180", "K2181", "K2182", "K2184", "K2185", "K2188"}
REGION = box(*BOUNDS)


def geometries(archive):
    with ZipFile(archive) as source:
        shp = next(name for name in source.namelist() if name.endswith(".shp"))
        reader = shapefile.Reader(
            shp=BytesIO(source.read(shp)),
            dbf=BytesIO(source.read(shp[:-3] + "dbf")), encodingErrors="replace"
        )
        yield from reader.iterShapeRecords(bbox=BOUNDS)


def parts(geometry, kind):
    if geometry.is_empty:
        return
    if geometry.geom_type == kind:
        yield geometry
    elif hasattr(geometry, "geoms"):
        for item in geometry.geoms:
            yield from parts(item, kind)


def coordinates(path, digits):
    return [[round(lat, digits), round(lon, digits)] for lon, lat in path]


def roads(archive):
    rows = []
    for item in geometries(archive):
        record = item.record.as_dict()
        code, name = record["MTFCC"], record["FULLNAME"]
        if code not in ROAD_CLASSES:
            continue
        rank = 3 if code == "S1100" else 2 if code == "S1200" or ARTERIAL.search(name) else 1
        for a, b in zip(item.shape.parts, [*item.shape.parts[1:], len(item.shape.points)]):
            if b - a < 2:
                continue
            clipped = LineString(item.shape.points[a:b]).intersection(REGION)
            for line in parts(clipped, "LineString"):
                points = coordinates(line.simplify(.000035).coords, 5)
                if len(set(map(tuple, points))) >= 2:
                    rows.append([rank, name if rank > 1 else "", points])
    return sorted(rows)


def polygon_rows(name, geometry):
    for polygon in parts(geometry.simplify(.00009), "Polygon"):
        if polygon.area > .0000001:
            yield [name, [coordinates(polygon.exterior.coords, 5),
                          *[coordinates(ring.coords, 5) for ring in polygon.interiors]]]


def polygons(archive, parks=False):
    rows = []
    for item in geometries(archive):
        record = item.record.as_dict()
        if parks and record["MTFCC"] not in PARK_CLASSES:
            continue
        clipped = make_valid(shape(item.shape.__geo_interface__)).intersection(REGION)
        rows.extend(polygon_rows(record["FULLNAME"], clipped))
    return sorted(rows)


def offshore(archive):
    california = next(item for item in geometries(archive) if item.record.as_dict()["STATEFP"] == "06")
    # Supplement offshore display past the county water polygons while preserving
    # the higher-resolution near-shore boundaries from TIGER area water.
    land = make_valid(shape(california.shape.__geo_interface__))
    return list(polygon_rows("Pacific Ocean · offshore context", REGION.difference(land.buffer(.012))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for source in ("roads", "water", "parks", "land"):
        parser.add_argument(source, type=Path)
    parser.add_argument("--output", type=Path, default=Path("web/editorial"))
    args = parser.parse_args()
    paths = roads(args.roads)
    atlas = {
        "bounds": [[BOUNDS[1], BOUNDS[0]], [BOUNDS[3], BOUNDS[2]]],
        "roads": [row for row in paths if row[0] >= 2],
        "water": offshore(args.land) + polygons(args.water),
        "parks": polygons(args.parks, parks=True),
    }
    if len(paths) < 10000 or not any(name == "Pacific Ocean" for name, _ in atlas["water"]):
        raise ValueError("The atlas lacks expected street or Pacific Ocean coverage")
    def encode(value):
        return json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "atlas-base.js").write_text(
        "// Generated from Census 2025 TIGER/Line by scripts/build_editorial_atlas.py.\n"
        "export const overviewAtlas = " + encode(atlas) + ";\n", encoding="utf-8")
    (args.output / "atlas-streets.json.gz").write_bytes(gzip.compress(encode(paths).encode(), mtime=0))
    for source in (args.roads, args.water, args.parks, args.land):
        with source.open("rb") as stream:
            print(source.name, hashlib.file_digest(stream, "sha256").hexdigest())
    print(len(paths), {key: len(atlas[key]) for key in ("roads", "water", "parks")})


if __name__ == "__main__":
    main()
