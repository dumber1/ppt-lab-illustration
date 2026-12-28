"""Example: powder-metallurgy process flow as one editable slide.

Raw materials -> Premixing -> V-shaped mixing -> Cold pressing ->
Sintering -> Sample. Run from the skill root:

    python examples/example_process_flow.py

Writes examples/process_flow.pptx and, if LibreOffice is available,
examples/process_flow.png.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from pptx import Presentation
from pptx.util import Inches

from components import (
    arrow_flow, cold_press, cylinder_tank, dashed_group_box, label_text,
    muffle_furnace, powder_pile, sample_disc, v_mixer,
)
from style import MUTED, SLIDE_H, SLIDE_W

OUT = ROOT / "examples" / "process_flow.pptx"


def build():
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank

    label_text(slide, 0.4, 0.25, SLIDE_W - 0.8, 0.55,
               "Fabrication Process of Cu-Matrix Composite",
               size=24, bold=True)

    # Stage geometry: (x, width) for six stages, arrows between them.
    stages = [
        (0.35, 2.15),   # raw materials
        (2.95, 1.45),   # premixing
        (4.85, 1.70),   # V-shaped mixing
        (7.00, 1.45),   # cold pressing
        (8.90, 1.85),   # sintering
        (11.20, 1.55),  # sample
    ]
    top, height = 1.50, 3.60
    arrow_y = top + height / 2

    # 1. Raw materials in a dashed box.
    x, w = stages[0]
    dashed_group_box(slide, x, top, w, height)
    for i, el in enumerate(("Cu", "Sn", "Si")):
        powder_pile(slide, x + 0.10 + i * 0.68, top + 1.05, 0.62, 0.85,
                    element=el)
    label_text(slide, x, top + 2.45, w, 0.35, "Cu / Sn / Si powders",
               size=11, color=MUTED)

    # 2-5. Instruments.
    x, w = stages[1]
    cylinder_tank(slide, x + 0.12, top + 0.45, w - 0.24, 2.75)
    x, w = stages[2]
    v_mixer(slide, x + 0.05, top + 0.35, w - 0.10, 2.90)
    x, w = stages[3]
    cold_press(slide, x + 0.08, top + 0.30, w - 0.16, 3.00)
    x, w = stages[4]
    muffle_furnace(slide, x + 0.05, top + 0.60, w - 0.10, 2.65,
                   display="950 °C")

    # 6. Sintered sample disc.
    x, w = stages[5]
    sample_disc(slide, x + 0.15, top + 1.10, w - 0.30, 1.30)

    # Arrows between stages.
    for (x1, w1), (x2, _w2) in zip(stages, stages[1:]):
        arrow_flow(slide, x1 + w1 + 0.03, arrow_y, w=0.38, h=0.26)

    # Stage captions + parameters.
    captions = [
        ("Raw Materials", "weighed powders"),
        ("Premixing", "30 min"),
        ("V-shaped Mixing", "8 h, 30 rpm"),
        ("Cold Pressing", "650 MPa"),
        ("Sintering", "950 °C, 2 h"),
        ("Sample", "Cu-MMC disc"),
    ]
    for (x, w), (title, param) in zip(stages, captions):
        label_text(slide, x - 0.08, top + height + 0.18, w + 0.16, 0.35,
                   title, size=14, bold=True)
        label_text(slide, x - 0.08, top + height + 0.55, w + 0.16, 0.32,
                   param, size=11.5, color=MUTED)

    prs.save(OUT)
    print(OUT)
    return OUT


if __name__ == "__main__":
    pptx_path = build()
    try:
        from render_preview import render
        render(pptx_path)
    except Exception as exc:  # preview is best-effort
        print(f"Preview skipped: {exc}")
