"""Smoke test: every component renders onto a slide and saves.

Run directly (`python tests/test_components.py`) or with pytest.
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
from style import SLIDE_H, SLIDE_W

OUT = ROOT / "tests" / "_smoke.pptx"


def build_smoke():
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    dashed_group_box(slide, 0.3, 0.4, 2.2, 2.6, title="Raw")
    powder_pile(slide, 0.55, 1.1, 0.7, 0.8, element="Cu")
    powder_pile(slide, 1.45, 1.1, 0.7, 0.8, element="Si")
    cylinder_tank(slide, 2.9, 0.5, 1.4, 2.4)
    arrow_flow(slide, 4.45, 1.7)
    v_mixer(slide, 5.0, 0.5, 1.8, 2.4)
    cold_press(slide, 7.2, 0.5, 1.5, 2.4)
    muffle_furnace(slide, 9.1, 0.7, 1.9, 2.2)
    sample_disc(slide, 11.4, 1.0, 1.4, 1.1, label="Sample")
    label_text(slide, 0.3, 3.4, 6.0, 0.4, "component smoke test",
               size=14, bold=True)

    prs.save(OUT)
    return OUT


def test_components_smoke():
    out = build_smoke()
    assert out.exists(), "smoke pptx was not created"
    assert out.stat().st_size > 10_000, "smoke pptx looks empty"
    # Reopen to verify the file is a valid presentation with shapes.
    prs = Presentation(str(out))
    shapes = prs.slides[0].shapes
    assert len(shapes) > 40, f"expected many shapes, got {len(shapes)}"


if __name__ == "__main__":
    test_components_smoke()
    print(f"OK: {OUT} ({OUT.stat().st_size} bytes)")
