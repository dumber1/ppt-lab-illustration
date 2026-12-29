"""Build a native PowerPoint slide and scene preview from approved redraw geometry."""

import argparse
import json
import re
from itertools import count
from pathlib import Path
from types import SimpleNamespace

from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.oxml.xmlchemy import OxmlElement

EMU_PER_PIXEL = 11430
PREVIEW_SCALE = 3
PATH_TOKEN = re.compile(r"[MLCZ]|-?\d+(?:\.\d+)?")
PATH_COMMANDS = {"M": (1, "moveTo"), "L": (1, "lnTo"), "C": (3, "cubicBezTo"), "Z": (0, "close")}


def bounds(points):
    xs, ys = zip(*points)
    return min(xs), min(ys), max(xs), max(ys)


def parse_path(path):
    tokens = PATH_TOKEN.findall(path)
    if "".join(tokens) != "".join(path.split()):
        raise ValueError(f"Unsupported path syntax: {path}")
    commands = []
    offset = 0
    while offset < len(tokens):
        command = tokens[offset]
        if command not in PATH_COMMANDS:
            raise ValueError(f"Expected an explicit path command: {path}")
        offset += 1
        length = PATH_COMMANDS[command][0] * 2
        values = list(map(float, tokens[offset:offset + length]))
        if len(values) != length:
            raise ValueError(f"Incomplete {command} command: {path}")
        commands.append((command, tuple(zip(values[::2], values[1::2]))))
        offset += length
    if not commands or commands[0][0] != "M":
        raise ValueError("Each path must start with M")
    if any(command in ("M", "Z") for command, _ in commands[1:-1]) or (
        len(commands) > 1 and commands[-1][0] == "M"
    ):
        raise ValueError("Use one contour per shape")
    if len(commands) < 2 or (len(commands) == 2 and commands[-1][0] == "Z"):
        raise ValueError("A path must contain at least one drawable segment")
    return commands


def load_node(spec):
    name = spec["name"]
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Every shape and group requires a name")
    if "children" in spec:
        children = [load_node(child) for child in spec["children"]]
        if not children:
            raise ValueError(f"Empty group: {name}")
        extent = bounds([point for child in children for point in (child.box[:2], child.box[2:])])
        return SimpleNamespace(name=name, box=extent, children=children)
    fill, stroke = spec.get("fill"), spec.get("stroke")
    if not (fill or stroke):
        raise ValueError(f"No fill or stroke: {name}")
    for color in (fill, stroke):
        if color and not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
            raise ValueError(f"Use an RGB hex color: {name}")
    commands = None
    if "ellipse" in spec:
        left, top, width, height = spec["ellipse"]
        if width <= 0 or height <= 0:
            raise ValueError(f"Invalid ellipse dimensions: {name}")
        extent = left, top, left + width, top + height
    else:
        commands = parse_path(spec["d"])
        extent = bounds([point for _, points in commands for point in points])
    stroke_width = spec.get("width", 1)
    if stroke and stroke_width <= 0:
        raise ValueError(f"Stroke width must be positive: {name}")
    return SimpleNamespace(
        name=name, box=extent, children=None, commands=commands,
        fill=fill, stroke=stroke, stroke_width=stroke_width,
    )


def element(parent, tag, **attrs):
    child = OxmlElement(tag)
    for key, value in attrs.items():
        child.set(key, str(value))
    if parent is not None:
        parent.append(child)
    return child


def color_fill(parent, color):
    if color:
        element(element(parent, "a:solidFill"), "a:srgbClr", val=color[1:].upper())
    else:
        element(parent, "a:noFill")


def emu(value):
    return round(value * EMU_PER_PIXEL)


def transform(parent, box, group=False):
    left, top, right, bottom = map(emu, box)
    width, height = max(1, right - left), max(1, bottom - top)
    xf = element(parent, "a:xfrm")
    element(xf, "a:off", x=left, y=top)
    element(xf, "a:ext", cx=width, cy=height)
    if group:
        element(xf, "a:chOff", x=left, y=top)
        element(xf, "a:chExt", cx=width, cy=height)
    return width, height


def add_native_node(parent, node, ids):
    grouped = node.children is not None
    if grouped:
        group = element(parent, "p:grpSp")
        native = element(group, "p:nvGrpSpPr")
        element(native, "p:cNvPr", id=next(ids), name=node.name)
        element(native, "p:cNvGrpSpPr")
        element(native, "p:nvPr")
        transform(element(group, "p:grpSpPr"), node.box, group=True)
        for child in node.children:
            add_native_node(group, child, ids)
        return
    shape = element(parent, "p:sp")
    native = element(shape, "p:nvSpPr")
    element(native, "p:cNvPr", id=next(ids), name=node.name)
    element(native, "p:cNvSpPr")
    element(native, "p:nvPr")
    props = element(shape, "p:spPr")
    width, height = transform(props, node.box)
    if node.commands is None:
        element(element(props, "a:prstGeom", prst="ellipse"), "a:avLst")
    else:
        geometry = element(props, "a:custGeom")
        for tag in ("a:avLst", "a:gdLst", "a:ahLst", "a:cxnLst"):
            element(geometry, tag)
        element(geometry, "a:rect", l="l", t="t", r="r", b="b")
        paths = element(geometry, "a:pathLst")
        options = {} if node.fill else {"fill": "none"}
        path = element(paths, "a:path", w=width, h=height, **options)
        left, top = map(emu, node.box[:2])
        for command, points in node.commands:
            segment = element(path, f"a:{PATH_COMMANDS[command][1]}")
            for x, y in points:
                element(segment, "a:pt", x=emu(x) - left, y=emu(y) - top)
    color_fill(props, node.fill)
    if node.stroke:
        line = element(props, "a:ln", w=emu(node.stroke_width), cap="rnd")
        color_fill(line, node.stroke)
        element(line, "a:round")
    else:
        color_fill(element(props, "a:ln"), None)


def draw_pptx(canvas, nodes, output):
    deck = Presentation()
    deck.slide_width, deck.slide_height = map(emu, canvas)
    slide = deck.slides.add_slide(deck.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor.from_string("FFFFFF")
    # Curves and nested groups use native DrawingML geometry in the slide tree.
    tree = slide.shapes._spTree
    ids = count(2)
    for node in nodes:
        add_native_node(tree, node, ids)
    deck.save(output)


def sample_curve(start, controls):
    first, second, end = controls
    for step in range(1, 33):
        t = step / 32
        u = 1 - t
        yield tuple(
            u**3 * a + 3 * u**2 * t * b + 3 * u * t**2 * c + t**3 * d
            for a, b, c, d in zip(start, first, second, end)
        )


def preview_points(commands):
    points = []
    for command, coords in commands:
        if command in ("M", "L"):
            points.extend(coords)
        elif command == "C":
            points.extend(sample_curve(points[-1], coords))
        else:
            points.append(points[0])
    return [tuple(round(PREVIEW_SCALE * value) for value in point) for point in points]


def draw_preview_node(draw, node):
    if node.children is not None:
        for child in node.children:
            draw_preview_node(draw, child)
        return
    width = max(1, round(node.stroke_width * PREVIEW_SCALE))
    if node.commands is None:
        # Pillow strokes ellipses inward. Expand by half the stroke for a centered outline.
        box = [round(value * PREVIEW_SCALE) for value in node.box]
        if node.stroke:
            box = [
                box[0] - width // 2, box[1] - width // 2,
                box[2] + width // 2, box[3] + width // 2,
            ]
        draw.ellipse(box, fill=node.fill, outline=node.stroke, width=width)
        return
    points = preview_points(node.commands)
    if node.fill:
        draw.polygon(points, fill=node.fill)
    if node.stroke:
        if node.fill and points[0] != points[-1]:
            points.append(points[0])
        draw.line(points, fill=node.stroke, width=width, joint="curve")
        radius = width / 2
        for x, y in (points[0], points[-1]):
            draw.ellipse((x-radius, y-radius, x+radius, y+radius), fill=node.stroke)


def draw_png(canvas, nodes, output):
    image = Image.new("RGB", tuple(side * PREVIEW_SCALE for side in canvas), "#FFFFFF")
    draw = ImageDraw.Draw(image)
    for node in nodes:
        draw_preview_node(draw, node)
    image.resize(canvas, Image.Resampling.LANCZOS).save(output)


def build(scene_path, out_dir):
    scene = json.loads(Path(scene_path).read_text(encoding="utf-8"))
    if scene.get("version") != 1:
        raise ValueError("Unsupported equipment redraw scene version")
    canvas = tuple(scene["canvas"])
    if len(canvas) != 2 or any(type(side) is not int or side <= 0 for side in canvas):
        raise ValueError("Canvas must contain two positive integer dimensions")
    nodes = [load_node(spec) for spec in scene["shapes"]]
    if not nodes:
        raise ValueError("The scene contains no shapes")
    for node in nodes:
        left, top, right, bottom = node.box
        if left < 0 or top < 0 or right > canvas[0] or bottom > canvas[1]:
            raise ValueError(f"Shape is outside the canvas: {node.name}")
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    pptx_path, png_path = (out_dir / f"{Path(scene_path).stem}.{suffix}" for suffix in ("pptx", "png"))
    draw_pptx(canvas, nodes, pptx_path)
    draw_png(canvas, nodes, png_path)
    return pptx_path, png_path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene", type=Path)
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()
    pptx_path, png_path = build(args.scene, args.out_dir)
    print(pptx_path)
    print(png_path)


if __name__ == "__main__":
    main()
