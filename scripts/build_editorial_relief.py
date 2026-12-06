"""Render a restrained georeferenced relief layer from Mapzen Skadi elevation tiles."""
import gzip
from pathlib import Path
import sys

import numpy as np
from PIL import Image

from scripts.build_editorial_atlas import BOUNDS


def relief(tiles: Path, output: Path) -> None:
    west, south, east, north = BOUNDS
    width, height = 1340, 1000
    longitude = np.linspace(west, east, width)
    mercator = lambda lat: np.arcsinh(np.tan(np.deg2rad(lat)))
    latitude = np.rad2deg(np.arctan(np.sinh(np.linspace(mercator(north), mercator(south), height))))
    elevation = np.empty((height, width))
    for degree in (33, 34):
        data = np.frombuffer(gzip.decompress((tiles / f"N{degree}W119.hgt.gz").read_bytes()), dtype=">i2")
        side = round(np.sqrt(data.size))
        grid = data.reshape((side, side))
        band = (latitude >= degree) & (latitude < degree + 1)
        y = np.rint((degree + 1 - latitude[band]) * (side - 1)).astype(int)
        x = np.rint((longitude + 119) * (side - 1)).astype(int)
        elevation[band] = grid[np.ix_(y, x)]
    elevation = np.maximum(elevation, 0)
    dy = (north - south) * 111132 / (height - 1)
    dx = (east - west) * 111320 * np.cos(np.deg2rad((north + south) / 2)) / (width - 1)
    sy, sx = np.gradient(elevation, dy, dx)
    # Northwest light, 45 degrees above the horizon. Tint increases in higher terrain.
    light = (.707 + .5 * (sx + sy)) / np.sqrt(1 + sx * sx + sy * sy)
    shade = np.maximum(0, 0.707 - light) * 122
    tint = np.minimum(elevation, 500) * .072
    rgba = np.empty((height, width, 4), dtype=np.uint8)
    rgba[:, :, :3] = (83, 106, 60)
    rgba[:, :, 3] = np.clip(shade + tint, 0, 108).astype(np.uint8)
    Image.fromarray(rgba).save(output, lossless=True, method=6)


if __name__ == "__main__":
    relief(Path(sys.argv[1]), Path("web/editorial/atlas-relief.webp"))
