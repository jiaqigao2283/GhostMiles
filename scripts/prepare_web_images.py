"""Create display-sized WebP assets; original photographs remain untouched.

Uses Pillow from the existing optional requirements-viz.txt environment.
"""
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
for source, name, widths in [
    (ROOT/'web/editorial/media/hero-quarter-01.jpg', 'hero-quarter-01', (760, 1600)),
    (ROOT/'data/derived/photo-preview/interior.jpg', 'waymo-interior', (760, 1440)),
]:
    with Image.open(source) as original:
        image = ImageOps.exif_transpose(original).convert('RGB')
        for width in widths:
            display_width = min(width, image.width)
            resized = image.resize((display_width, round(image.height*display_width/image.width)), Image.Resampling.LANCZOS)
            target = ROOT/f'web/editorial/media/{name}-{width}.webp'
            resized.save(target, 'WEBP', quality=85, method=6, icc_profile=original.info.get('icc_profile', b''))
            print(target.name, resized.size, target.stat().st_size)
