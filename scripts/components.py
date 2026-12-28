"""Parametric pseudo-3D laboratory instrument components.

Every component is a function taking (slide, x, y, w, h, ...) with
coordinates in inches. Components are built only from native PowerPoint
shapes (autoshapes + freeforms + text boxes) with gradient fills, so the
result stays fully editable in PowerPoint / WPS / LibreOffice.

Pseudo-3D recipe used throughout:
  * horizontal gradient (light -> mid -> dark) on cylinders and bodies
  * a lighter ellipse on top faces to fake a lit rim / opening
  * a flat translucent ellipse on the ground plus a soft drop shadow
  * darker side faces on boxes to fake depth
"""

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

from style import (
    ARROW_BLUE, COPPER, DARK_GLASS, FONT_EN, FONT_SANS, FURNACE_BODY,
    HEAT_ORANGE, INK, LINE_GRAY, MACHINE_BLUE, METAL, METAL_DARK, MUTED,
    POWDER_COLORS, add_freeform, add_shape, ground_shadow,
)


# ------------------------------------------------------------------ text
def label_text(slide, x, y, w, h, text, size=13, bold=False, color=INK,
               align=PP_ALIGN.CENTER, font=FONT_EN, italic=False):
    """Centered (by default) text box. Supports \\n line breaks."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.02)
    tf.margin_top = tf.margin_bottom = Inches(0)
    lines = str(text).split("\n")
    for i, line in enumerate(lines):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = align
        para.line_spacing = 1.05
        run = para.add_run()
        run.text = line
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.name = font
        run.font.color.rgb = color
    return box


def dashed_group_box(slide, x, y, w, h, title=None, title_size=12):
    """Dashed rounded rectangle grouping a stage, optional title on top."""
    box = add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h,
                    solid=None, line="8A97A5", line_width=1.25, dash="dash")
    try:
        box.adjustments[0] = 0.06
    except Exception:
        pass
    if title:
        label_text(slide, x + 0.05, y + 0.06, w - 0.1, 0.32, title,
                   size=title_size, bold=True)
    return box


def arrow_flow(slide, x, y, w=0.42, h=0.26):
    """Slim right-pointing process arrow, vertically centered on y."""
    arrow = add_shape(slide, MSO_SHAPE.RIGHT_ARROW, x, y - h / 2, w, h,
                      gradient=ARROW_BLUE, line="3E6FA3", line_width=0.75)
    try:
        arrow.adjustments[0] = 0.55   # head width ratio
        arrow.adjustments[1] = 0.55   # head length ratio
    except Exception:
        pass
    return arrow


# ---------------------------------------------------------------- powder
def powder_pile(slide, x, y, w, h, element="Cu", label=True, seed=7):
    """Conical powder pile with granular speckles and an element label.

    The pile occupies (x, y, w, h); the label is drawn just below it.
    Known elements: Cu, Sn, Si, C, Al, Fe (see style.POWDER_COLORS).
    """
    colors = POWDER_COLORS.get(element, POWDER_COLORS["Sn"])
    ground_shadow(slide, x + w * 0.04, y + h * 0.88, w * 0.92, h * 0.14)
    # Cone body: triangle with a slightly flattened apex.
    apex_x = x + w / 2
    pts = [
        (x + w * 0.03, y + h * 0.94),
        (apex_x - w * 0.07, y + h * 0.10),
        (apex_x + w * 0.07, y + h * 0.10),
        (x + w * 0.97, y + h * 0.94),
    ]
    add_freeform(slide, pts, gradient=colors, line=colors[2],
                 line_width=0.75, angle_deg=0)
    # Base ellipse to round the foot of the pile.
    add_shape(slide, MSO_SHAPE.OVAL, x + w * 0.03, y + h * 0.84,
              w * 0.94, h * 0.17, gradient=colors, line=colors[2],
              line_width=0.5)
    # Granular speckles, denser near the base.
    rng = random.Random(seed + hash(element) % 1000)
    for _ in range(46):
        t = rng.random() ** 0.6            # 0 apex -> 1 base
        half = w * 0.47 * t
        sx = apex_x + rng.uniform(-half, half)
        sy = y + h * (0.14 + 0.78 * t) + rng.uniform(-0.015, 0.015)
        d = rng.uniform(0.018, 0.04) * (w / 0.7)
        tone = rng.choice([colors[0], colors[2]])
        add_shape(slide, MSO_SHAPE.OVAL, sx - d / 2, sy - d / 2, d, d,
                  solid=tone, line=None)
    if label:
        label_text(slide, x - 0.1, y + h * 1.0, w + 0.2, 0.3, element,
                   size=13, bold=True)
    return slide


def sample_disc(slide, x, y, w, h, colors=COPPER, label=None):
    """Ring/disc specimen seen at a slight angle (brake pad, pellet...)."""
    ground_shadow(slide, x + w * 0.03, y + h * 0.80, w * 0.94, h * 0.18)
    # Side wall.
    add_shape(slide, MSO_SHAPE.CAN, x, y + h * 0.18, w, h * 0.62,
              gradient=(colors[1], colors[2], colors[2]),
              line=colors[2], line_width=1.0)
    # Top face.
    add_shape(slide, MSO_SHAPE.OVAL, x, y, w, h * 0.52,
              gradient=(colors[0], colors[1], colors[1]),
              line=colors[2], line_width=1.0, angle_deg=35)
    # Center hole.
    add_shape(slide, MSO_SHAPE.OVAL, x + w * 0.36, y + h * 0.14,
              w * 0.28, h * 0.24, gradient=DARK_GLASS,
              line=colors[2], line_width=0.75)
    # Highlight crescent on the rim.
    add_shape(slide, MSO_SHAPE.OVAL, x + w * 0.12, y + h * 0.06,
              w * 0.26, h * 0.09, solid="F7C894", line=None)
    if label:
        label_text(slide, x - 0.15, y + h * 1.02, w + 0.3, 0.3, label,
                   size=12, bold=True)
    return slide


# ------------------------------------------------------------- instruments
def cylinder_tank(slide, x, y, w, h, body=METAL, accent=MACHINE_BLUE):
    """Premixing bucket / cylindrical tank on short legs with a lid."""
    ground_shadow(slide, x + w * 0.02, y + h * 0.93, w * 0.96, h * 0.07)
    # Legs.
    for lx in (x + w * 0.14, x + w * 0.76):
        add_shape(slide, MSO_SHAPE.RECTANGLE, lx, y + h * 0.80,
                  w * 0.10, h * 0.15, gradient=METAL_DARK, line="5C6E82")
    # Body.
    add_shape(slide, MSO_SHAPE.CAN, x, y + h * 0.10, w, h * 0.74,
              gradient=body, line="5C6E82", line_width=1.25, shadow=True)
    # Reinforcing bands.
    for by in (0.34, 0.58):
        add_shape(slide, MSO_SHAPE.RECTANGLE, x + w * 0.03, y + h * by,
                  w * 0.94, h * 0.045, gradient=accent, line=None)
    # Lid: top ellipse + knob.
    add_shape(slide, MSO_SHAPE.OVAL, x - w * 0.02, y + h * 0.02,
              w * 1.04, h * 0.17, gradient=(body[0], body[0], body[1]),
              line="5C6E82", line_width=1.0)
    add_shape(slide, MSO_SHAPE.OVAL, x + w * 0.40, y - h * 0.015,
              w * 0.20, h * 0.07, gradient=accent, line="24507A")
    # Side outlet valve.
    add_shape(slide, MSO_SHAPE.OVAL, x + w * 0.90, y + h * 0.68,
              w * 0.17, w * 0.17, gradient=HEAT_ORANGE, line="C25E10",
              line_width=0.75)
    return slide


def v_mixer(slide, x, y, w, h, body=METAL, accent=MACHINE_BLUE):
    """V-shaped (twin-shell) powder mixer on a stand with a motor."""
    ground_shadow(slide, x + w * 0.04, y + h * 0.94, w * 0.92, h * 0.06)
    # Stand legs and cross bar.
    for lx in (x + w * 0.10, x + w * 0.82):
        add_shape(slide, MSO_SHAPE.RECTANGLE, lx, y + h * 0.52,
                  w * 0.08, h * 0.43, gradient=METAL_DARK, line="5C6E82")
    add_shape(slide, MSO_SHAPE.RECTANGLE, x + w * 0.06, y + h * 0.90,
              w * 0.88, h * 0.05, gradient=METAL_DARK, line="5C6E82")
    # Motor box on the right leg.
    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + w * 0.74, y + h * 0.40,
              w * 0.26, h * 0.20, gradient=accent, line="24507A",
              line_width=1.0, shadow=True)
    # Axle through the V junction.
    add_shape(slide, MSO_SHAPE.OVAL, x + w * 0.44, y + h * 0.44,
              w * 0.13, w * 0.13, gradient=METAL_DARK, line="5C6E82")
    # Two arms of the V (freeform polygons meeting at the bottom point).
    jx, jy = x + w * 0.50, y + h * 0.78     # junction / discharge point
    arm = w * 0.30                          # arm width
    left = [
        (x + w * 0.02, y + h * 0.06),
        (x + w * 0.02 + arm, y + h * 0.06),
        (jx + arm * 0.32, jy),
        (jx - arm * 0.32, jy),
    ]
    right = [
        (x + w * 0.98 - arm, y + h * 0.06),
        (x + w * 0.98, y + h * 0.06),
        (jx + arm * 0.32, jy),
        (jx - arm * 0.32, jy),
    ]
    add_freeform(slide, left, gradient=body, line="5C6E82",
                 line_width=1.25, shadow=True)
    add_freeform(slide, right, gradient=body, line="5C6E82",
                 line_width=1.25, shadow=True)
    # Openings on top of each arm.
    for ox in (x + w * 0.02, x + w * 0.98 - arm):
        add_shape(slide, MSO_SHAPE.OVAL, ox, y + h * 0.015, arm, h * 0.10,
                  gradient=DARK_GLASS, line="5C6E82", line_width=1.0)
        add_shape(slide, MSO_SHAPE.OVAL, ox + arm * 0.08, y + h * 0.022,
                  arm * 0.84, h * 0.075,
                  gradient=(body[0], body[1], body[1]), line=None)
    # Discharge valve at the junction.
    add_shape(slide, MSO_SHAPE.OVAL, jx - w * 0.055, jy - h * 0.01,
              w * 0.11, w * 0.11, gradient=HEAT_ORANGE, line="C25E10",
              line_width=0.75)
    return slide


def cold_press(slide, x, y, w, h, frame=MACHINE_BLUE, body=METAL):
    """Hydraulic cold press: frame, ram, die and pressure gauge."""
    ground_shadow(slide, x + w * 0.02, y + h * 0.94, w * 0.96, h * 0.06)
    # Columns.
    for cx in (x + w * 0.06, x + w * 0.84):
        add_shape(slide, MSO_SHAPE.RECTANGLE, cx, y + h * 0.14,
                  w * 0.10, h * 0.72, gradient=METAL_DARK, line="5C6E82")
    # Top beam and base.
    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h * 0.17,
              gradient=frame, line="24507A", line_width=1.25, shadow=True,
              angle_deg=90)
    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x - w * 0.02, y + h * 0.84,
              w * 1.04, h * 0.12, gradient=frame, line="24507A",
              line_width=1.25, angle_deg=90)
    # Hydraulic cylinder + piston rod + ram plate.
    add_shape(slide, MSO_SHAPE.CAN, x + w * 0.36, y + h * 0.15,
              w * 0.28, h * 0.24, gradient=body, line="5C6E82",
              line_width=1.0)
    add_shape(slide, MSO_SHAPE.RECTANGLE, x + w * 0.465, y + h * 0.38,
              w * 0.07, h * 0.16, gradient=METAL_DARK, line="5C6E82")
    add_shape(slide, MSO_SHAPE.RECTANGLE, x + w * 0.30, y + h * 0.53,
              w * 0.40, h * 0.06, gradient=METAL_DARK, line="5C6E82",
              line_width=1.0)
    # Die block with the green compact inside.
    add_shape(slide, MSO_SHAPE.RECTANGLE, x + w * 0.32, y + h * 0.66,
              w * 0.36, h * 0.18, gradient=body, line="5C6E82",
              line_width=1.0)
    add_shape(slide, MSO_SHAPE.OVAL, x + w * 0.40, y + h * 0.615,
              w * 0.20, h * 0.05, gradient=COPPER, line="8A4A1C")
    # Pressure gauge on the top beam.
    gx, gy, gd = x + w * 0.78, y + h * 0.20, w * 0.20
    add_shape(slide, MSO_SHAPE.OVAL, gx, gy, gd, gd, solid="FFFFFF",
              line="24507A", line_width=1.5)
    add_shape(slide, MSO_SHAPE.RECTANGLE, gx + gd * 0.47, gy + gd * 0.14,
              gd * 0.06, gd * 0.38, solid="C0392B", line=None,
              rotation=35)
    add_shape(slide, MSO_SHAPE.OVAL, gx + gd * 0.42, gy + gd * 0.42,
              gd * 0.16, gd * 0.16, solid="24507A", line=None)
    return slide


def muffle_furnace(slide, x, y, w, h, body=FURNACE_BODY,
                   accent=HEAT_ORANGE, display="950 °C"):
    """Box / muffle furnace with glowing door window and controller."""
    ground_shadow(slide, x + w * 0.02, y + h * 0.94, w * 0.96, h * 0.06)
    # Feet.
    for fx in (x + w * 0.10, x + w * 0.80):
        add_shape(slide, MSO_SHAPE.RECTANGLE, fx, y + h * 0.88,
                  w * 0.10, h * 0.08, gradient=METAL_DARK, line="5C6E82")
    # Chimney pipe.
    add_shape(slide, MSO_SHAPE.CAN, x + w * 0.70, y - h * 0.02,
              w * 0.14, h * 0.16, gradient=METAL, line="5C6E82")
    # Main body with a darker right side face for depth.
    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y + h * 0.10,
              w * 0.98, h * 0.80, gradient=body, line="8A6F45",
              line_width=1.25, shadow=True, angle_deg=90)
    # Door with glowing window.
    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + w * 0.08,
              y + h * 0.22, w * 0.52, h * 0.52, gradient=METAL,
              line="5C6E82", line_width=1.25)
    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + w * 0.17,
              y + h * 0.32, w * 0.34, h * 0.30, gradient=accent,
              line="8A4416", line_width=1.0, angle_deg=90)
    # Door handle.
    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + w * 0.63,
              y + h * 0.40, w * 0.045, h * 0.20, gradient=METAL_DARK,
              line="5C6E82")
    # Controller panel: display + buttons.
    add_shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + w * 0.08,
              y + h * 0.78, w * 0.52, h * 0.10, gradient=DARK_GLASS,
              line="101014")
    if display:
        label_text(slide, x + w * 0.08, y + h * 0.785, w * 0.52, h * 0.10,
                   display, size=11, bold=True, font=FONT_SANS,
                   color=_white())
    for i, tone in enumerate(("2ECC71", "F1C40F", "E74C3C")):
        add_shape(slide, MSO_SHAPE.OVAL,
                  x + w * (0.68 + i * 0.075), y + h * 0.80,
                  w * 0.05, w * 0.05, solid=tone, line="5C6E82",
                  line_width=0.5)
    return slide


def _white():
    from pptx.dml.color import RGBColor
    return RGBColor(0xFF, 0xFF, 0xFF)
