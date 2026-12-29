import hashlib
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from PIL import Image
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from components import muffle_furnace
from render_equipment_redraw import build

SCENE = ROOT / "examples" / "equipment-redraw" / "open-lid" / "scene.json"
GROUPS = ["机座", "翻盖", "转盘", "后左罐及夹具", "后右罐及夹具", "前左罐及夹具", "前右罐及夹具"]


def leaves(shapes):
    for shape in shapes:
        if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from leaves(shape.shapes)
        else:
            yield shape


class EquipmentRedrawTest(unittest.TestCase):
    def test_build_and_edit_native_groups(self):
        with tempfile.TemporaryDirectory() as work:
            pptx, png = build(SCENE, Path(work) / "first")
            pptx_repeat, png_repeat = build(SCENE, Path(work) / "second")
            self.assertEqual(hashlib.sha256(png.read_bytes()).digest(),
                             hashlib.sha256(png_repeat.read_bytes()).digest())
            with Image.open(png) as preview:
                self.assertEqual(preview.size, (800, 800))
                self.assertIsNotNone(preview.getbbox())
                self.assertLess(min(lo for lo, _ in preview.getextrema()), 150)
            with ZipFile(pptx) as deck_zip, ZipFile(pptx_repeat) as repeat_zip:
                name = "ppt/slides/slide1.xml"
                self.assertEqual(deck_zip.read(name), repeat_zip.read(name))
                self.assertNotIn(b"<p:pic>", deck_zip.read(name))
                self.assertFalse(any(entry.startswith("ppt/media/") for entry in deck_zip.namelist()))

            deck = Presentation(pptx)
            slide = deck.slides[0]
            groups = [shape for shape in slide.shapes if shape.shape_type == MSO_SHAPE_TYPE.GROUP]
            self.assertEqual([group.name for group in groups], GROUPS)
            self.assertEqual(len(list(leaves(slide.shapes))), 176)
            self.assertGreater(sum(len(list(shape._element.iter(qn("a:cubicBezTo"))))
                                   for shape in leaves(slide.shapes)), 0)
            for shape in leaves(slide.shapes):
                self.assertIn(shape.shape_type, (MSO_SHAPE_TYPE.AUTO_SHAPE, MSO_SHAPE_TYPE.FREEFORM))
                self.assertGreaterEqual(shape.left, 0)
                self.assertGreaterEqual(shape.top, 0)
                self.assertLessEqual(shape.left + shape.width, deck.slide_width)
                self.assertLessEqual(shape.top + shape.height, deck.slide_height)
            for group in groups[3:]:
                self.assertEqual([s.name for s in group.shapes if s.shape_type == MSO_SHAPE_TYPE.GROUP],
                                 ["罐体与罐盖", "夹具与压紧机构"])

            # Edit a leaf within each group and verify that its parent and siblings survive.
            edited = Path(work) / "edited.pptx"
            for index, group in enumerate(groups):
                parts = list(leaves(group.shapes))
                self.assertGreater(len(parts), 1)
                parts[0].name = f"edited-part-{index}"
                parts[0].left += 120
            deck.save(edited)
            result = Presentation(edited)
            edited_groups = [s for s in result.slides[0].shapes if s.shape_type == MSO_SHAPE_TYPE.GROUP]
            self.assertEqual([g.name for g in edited_groups], GROUPS)
            self.assertEqual([next(leaves(g.shapes)).name for g in edited_groups],
                             [f"edited-part-{index}" for index in range(len(GROUPS))])
            self.assertEqual(len(list(leaves(result.slides[0].shapes))), 176)

    def test_muffle_furnace_reading_is_opt_in(self):
        deck = Presentation()
        blank = deck.slides.add_slide(deck.slide_layouts[6])
        explicit = deck.slides.add_slide(deck.slide_layouts[6])
        muffle_furnace(blank, 0.5, 0.5, 2, 2)
        muffle_furnace(explicit, 0.5, 0.5, 2, 2, display="850 °C")
        self.assertFalse([shape.text for shape in blank.shapes if shape.has_text_frame and shape.text])
        self.assertIn("850 °C", [shape.text for shape in explicit.shapes if shape.has_text_frame])


if __name__ == "__main__":
    unittest.main()
