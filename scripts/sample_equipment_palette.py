"""Sample body, panel and accent colors from a reference photo."""

import argparse
import json
from colorsys import rgb_to_hls
from pathlib import Path
from statistics import median

from PIL import Image, ImageOps

ROLES = ("body", "panel", "accent")


def read_photo(path):
    with Image.open(path) as source:
        return ImageOps.exif_transpose(source).convert("RGBA")


def box(value, size):
    x1, y1, x2, y2 = value
    if not (0 <= x1 < x2 <= size[0] and 0 <= y1 < y2 <= size[1]):
        raise ValueError(f"Invalid pixel box {value} for image {size}")
    return x1, y1, x2, y2


def pixels(image):
    rgba = image.tobytes()
    return [tuple(rgba[i:i + 3]) for i in range(0, len(rgba), 4) if rgba[i + 3] >= 128]


def quantize(colors):
    if not colors:
        return []
    n = len(colors)
    sample = Image.new("RGB", (n, 1))
    sample.putdata(colors)
    indexed = sample.quantize(colors=12)
    palette = indexed.getpalette()
    return [(count, tuple(palette[3*i:3*i+3])) for count, i in
            sorted(indexed.getcolors(), key=lambda pair: (-pair[0], pair[1]))]


def swatch(rgb):
    return "#" + "".join(f"{round(value):02X}" for value in rgb)


def triplet(rgb):
    return {
        "highlight": swatch(tuple(value + min(20, (255-value)*.19) for value in rgb)),
        "base": swatch(rgb),
        "shade": swatch(tuple(value - min(20, value*.14) for value in rgb)),
    }


def extract(image, annotations=None):
    annotations = annotations or {}
    working = image.crop(box(annotations["bounds"], image.size)) if "bounds" in annotations else image.copy()
    working.thumbnail((180, 180))
    corners = [working.getpixel(point) for point in
               [(0,0),(working.width-1,0),(0,working.height-1),(working.width-1,working.height-1)]]
    white_background = "bounds" not in annotations and all(
        min(pixel[:3]) >= 225 and max(pixel[:3])-min(pixel[:3]) <= 20 and pixel[3] >= 128
        for pixel in corners)
    colors = pixels(working)
    if white_background:
        colors = [c for c in colors if min(c) < 235 or max(c)-min(c) > 20]
    bins = quantize(colors)

    def chroma(color):
        return rgb_to_hls(*(v / 255 for v in color))[2]

    body = next((c for count,c in bins if 65 < sum(c)/3 < 235 and chroma(c) < .38),
                bins[0][1] if bins else (176,187,192))
    panel = next((c for count,c in bins if 30 < sum(c)/3 < sum(body)/3-25
                  and count >= max(3,len(colors)*.015)), None)
    accent = next((c for count,c in bins if chroma(c) >= .43 and max(c)-min(c) > 42
                   and count >= max(3,len(colors)*.008)), None)
    guesses = {
        "body": (body, "inferred" if bins else "fallback"),
        "panel": (panel or tuple(v*.71 for v in body), "inferred" if panel else "fallback"),
        "accent": (accent or (111,153,173), "inferred" if accent else "fallback"),
    }
    result = {}
    for role in ROLES:
        region = annotations.get("samples", {}).get(role)
        color, source = guesses[role]
        if region is not None:
            crop = image.crop(box(region, image.size))
            crop.thumbnail((180, 180))
            values = pixels(crop)
            if not values:
                raise ValueError(f"Sample for {role} contains no visible pixels")
            color = tuple(median(channel) for channel in zip(*values))
            source = "region"
        result[role] = {"source": source, **triplet(color)}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("photo", type=Path)
    parser.add_argument("--regions", type=Path, help="Optional photo annotations JSON")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    regions = json.loads(args.regions.read_text(encoding="utf-8")) if args.regions else {}
    result = extract(read_photo(args.photo), regions)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(args.out)


if __name__ == "__main__":
    main()
