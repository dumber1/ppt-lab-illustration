"""Shared style constants and DrawingML helpers for ppt-lab-illustration.

python-pptx has no public API for gradient fills, soft shadows, dashed
lines or arrowheads, so those are written as DrawingML XML directly.
All coordinates in this project are in inches (floats).
"""

from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import nsdecls, qn
from pptx.oxml import parse_xml
from pptx.util import Inches, Pt

# ---------------------------------------------------------------- palette
# Metal / machine body colors (light, mid, dark) for horizontal gradients.
METAL = ("E8EDF2", "B9C4D0", "7E8FA3")
METAL_DARK = ("C7D0DB", "8FA0B3", "5C6E82")
MACHINE_BLUE = ("7FB2E5", "3E7CB1", "24507A")
MACHINE_TEAL = ("8FD0C5", "3E9C8C", "256B5E")
HEAT_ORANGE = ("FFD9A0", "F59E42", "C25E10")
FURNACE_BODY = ("F2E9DC", "D8C6A8", "A68B62")
DARK_GLASS = ("4A4A55", "26262E", "101014")
COPPER = ("F3B27A", "C87533", "8A4A1C")

INK = RGBColor(0x1F, 0x2A, 0x37)        # main label text
MUTED = RGBColor(0x5B, 0x6B, 0x7B)      # parameter / secondary text
LINE_GRAY = RGBColor(0x8A, 0x97, 0xA5)  # outlines, dashed boxes
ARROW_BLUE = ("9CC3E5", "5B8DBF", "3E6FA3")

# Powder colors: (light, mid, dark)
POWDER_COLORS = {
    "Cu": ("F0A868", "C46A2B", "8A4416"),   # copper red-brown
    "Sn": ("E6E9EC", "AEB6BD", "767F87"),   # tin silver gray
    "Si": ("8A8F96", "4C5057", "26282C"),   # silicon dark gray
    "C": ("6E6E6E", "383838", "161616"),    # carbon / graphite
    "Al": ("F2F4F6", "C9D1D9", "98A4B0"),   # aluminium
    "Fe": ("C9B8A6", "96826C", "66553F"),   # iron
}

FONT_EN = "Times New Roman"   # falls back to Liberation Serif on Linux
FONT_SANS = "Arial"           # falls back to Liberation Sans on Linux
FONT_CN = "Microsoft YaHei"

SLIDE_W = 13.33
SLIDE_H = 7.5


# ---------------------------------------------------------------- helpers
def _spPr(shape):
    return shape._element.spPr


def set_gradient(shape, colors, angle_deg=0):
    """Apply a linear gradient fill. colors: tuple of hex strings.

    angle_deg 0 = left to right (use for cylinders / curved surfaces),
    90 = top to bottom (use for flat panels).
    """
    stops = []
    n = len(colors)
    for i, c in enumerate(colors):
        pos = int(i * 100000 / max(n - 1, 1))
        stops.append(
            f'<a:gs pos="{pos}"><a:srgbClr val="{c}"/></a:gs>'
        )
    xml = (
        f"<a:gradFill {nsdecls('a')} rotWithShape=\"1\">"
        f"<a:gsLst>{''.join(stops)}</a:gsLst>"
        f"<a:lin ang=\"{int(angle_deg * 60000)}\" scaled=\"1\"/>"
        "</a:gradFill>"
    )
    grad = parse_xml(xml)
    spPr = _spPr(shape)
    for tag in ("a:noFill", "a:solidFill", "a:gradFill", "a:blipFill",
                "a:pattFill", "a:grpFill"):
        for el in spPr.findall(qn(tag)):
            spPr.remove(el)
    ln = spPr.find(qn("a:ln"))
    if ln is not None:
        ln.addprevious(grad)
    else:
        spPr.append(grad)
    return shape


def set_solid(shape, hex_color):
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor.from_string(hex_color)
    return shape


def set_no_fill(shape):
    shape.fill.background()
    return shape


def set_line(shape, hex_color="8A97A5", width_pt=1.0, dash=None):
    if hex_color is None:
        shape.line.fill.background()
        return shape
    shape.line.color.rgb = RGBColor.from_string(hex_color)
    shape.line.width = Pt(width_pt)
    if dash:
        ln = _spPr(shape).find(qn("a:ln"))
        if ln is not None:
            for el in ln.findall(qn("a:prstDash")):
                ln.remove(el)
            dash_el = parse_xml(
                f"<a:prstDash {nsdecls('a')} val=\"{dash}\"/>"
            )
            solid = ln.find(qn("a:solidFill"))
            if solid is not None:
                solid.addnext(dash_el)
            else:
                ln.append(dash_el)
    return shape


def set_shadow(shape, blur_pt=6, dist_pt=3, direction_deg=90,
               color="334155", alpha_pct=28):
    """Soft drop shadow under a shape (grounding for pseudo-3D)."""
    xml = (
        f"<a:effectLst {nsdecls('a')}>"
        f"<a:outerShdw blurRad=\"{int(blur_pt * 12700)}\" "
        f"dist=\"{int(dist_pt * 12700)}\" "
        f"dir=\"{int(direction_deg * 60000)}\" rotWithShape=\"0\">"
        f"<a:srgbClr val=\"{color}\">"
        f"<a:alpha val=\"{int(alpha_pct * 1000)}\"/>"
        "</a:srgbClr></a:outerShdw></a:effectLst>"
    )
    spPr = _spPr(shape)
    for el in spPr.findall(qn("a:effectLst")):
        spPr.remove(el)
    spPr.append(parse_xml(xml))
    return shape


def add_shape(slide, shape_type, x, y, w, h, gradient=None, solid=None,
              line="8A97A5", line_width=1.0, angle_deg=0, shadow=False,
              dash=None, rotation=None):
    """Add an autoshape in inches with fill/line/shadow applied."""
    shape = slide.shapes.add_shape(
        shape_type, Inches(x), Inches(y), Inches(w), Inches(h)
    )
    if gradient:
        set_gradient(shape, gradient, angle_deg)
    elif solid:
        set_solid(shape, solid)
    else:
        set_no_fill(shape)
    set_line(shape, line, line_width, dash=dash)
    if shadow:
        set_shadow(shape)
    if rotation is not None:
        shape.rotation = rotation
    shape.shadow.inherit = False
    return shape


def add_freeform(slide, points, gradient=None, solid=None, line="8A97A5",
                 line_width=1.0, angle_deg=0, shadow=False):
    """Add a closed polygon from [(x, y), ...] in inches."""
    # python-pptx freeform local coordinates are integers, so work in
    # thousandths of an inch: local = inches * 1000, scale = EMU per unit.
    local = [(round(px * 1000), round(py * 1000)) for px, py in points]
    builder = slide.shapes.build_freeform(
        local[0][0], local[0][1], scale=914.4
    )
    builder.add_line_segments(local[1:], close=True)
    shape = builder.convert_to_shape()
    if gradient:
        set_gradient(shape, gradient, angle_deg)
    elif solid:
        set_solid(shape, solid)
    else:
        set_no_fill(shape)
    set_line(shape, line, line_width)
    if shadow:
        set_shadow(shape)
    shape.shadow.inherit = False
    return shape


def ground_shadow(slide, x, y, w, h=0.16):
    """Flat translucent ellipse under an instrument."""
    shape = add_shape(slide, MSO_SHAPE.OVAL, x, y, w, h,
                      solid="B9C4D0", line=None)
    # Make it translucent via alpha on the solid fill.
    solid = _spPr(shape).find(qn("a:solidFill"))
    if solid is not None:
        clr = solid.find(qn("a:srgbClr"))
        if clr is not None:
            clr.append(parse_xml(f"<a:alpha {nsdecls('a')} val=\"45000\"/>"))
    return shape
