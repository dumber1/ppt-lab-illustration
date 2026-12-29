import hashlib
import json
import re
import runpy
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.oxml.ns import qn
from pptx.util import Inches, Mm

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from components import muffle_furnace
from render_equipment_redraw import build, place_scene
from sample_equipment_palette import extract
from inspect_equipment_photo import comparison, grid_preview
from redraw_primitives import (
    box_3d, button, callout, caster, control_panel, cylinder_3d, glass,
    handle, knob, named_group, screen, tubing,
)

SCENE = ROOT / "examples" / "equipment-redraw" / "open-lid" / "scene.json"
ANNOTATIONS = "Figure annotations"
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
                self.assertEqual(preview.size, (920, 854))
                self.assertIsNotNone(preview.getbbox())
                self.assertLess(min(lo for lo, _ in preview.getextrema()), 150)
            with ZipFile(pptx) as deck_zip, ZipFile(pptx_repeat) as repeat_zip:
                name = "ppt/slides/slide1.xml"
                self.assertEqual(deck_zip.read(name), repeat_zip.read(name))
                self.assertNotIn(b"<p:pic>", deck_zip.read(name))
                self.assertFalse(any(entry.startswith("ppt/media/") for entry in deck_zip.namelist()))

            deck = Presentation(pptx)
            slide = deck.slides[0]
            groups = [shape for shape in slide.shapes if shape.shape_type == MSO_SHAPE_TYPE.GROUP
                      and shape.name != ANNOTATIONS]
            self.assertEqual([group.name for group in groups], GROUPS)
            self.assertEqual(len(list(leaves(slide.shapes))), 187)
            self.assertGreater(sum(len(list(shape._element.iter(qn("a:cubicBezTo"))))
                                   for shape in leaves(slide.shapes)), 0)
            for shape in leaves(slide.shapes):
                self.assertIn(shape.shape_type, (MSO_SHAPE_TYPE.AUTO_SHAPE, MSO_SHAPE_TYPE.FREEFORM, MSO_SHAPE_TYPE.TEXT_BOX))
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
            edited_groups = [s for s in result.slides[0].shapes if s.shape_type == MSO_SHAPE_TYPE.GROUP
                             and s.name != ANNOTATIONS]
            self.assertEqual([g.name for g in edited_groups], GROUPS)
            self.assertEqual([next(leaves(g.shapes)).name for g in edited_groups],
                             [f"edited-part-{index}" for index in range(len(GROUPS))])
            self.assertEqual(len(list(leaves(result.slides[0].shapes))), 187)

    def test_furnace_example_has_editable_groups_and_unreadable_display_is_blank(self):
        scene = SCENE.parent.parent / "muffle-furnace" / "scene.json"
        with tempfile.TemporaryDirectory() as work:
            pptx, png = build(scene, work)
            with Image.open(png) as preview:
                self.assertEqual(preview.size, (920, 640))
            shapes = Presentation(pptx).slides[0].shapes
            self.assertEqual([s.name for s in shapes if s.shape_type == MSO_SHAPE_TYPE.GROUP], [
                "Rear caster", "Front left caster", "Front right caster", "Housing and vents",
                "Chamber and refractory frame", "Right door and insulation",
                "Controller and switches", ANNOTATIONS,
            ])
            self.assertEqual(len(list(leaves(shapes))), 104)
            self.assertEqual([s.text for s in leaves(shapes) if s.has_text_frame and s.text],
                             ["Vent slots", "Chamber", "Insulated door", "Control panel",
                              "Casters", "Muffle furnace"])

    def test_primitives_emit_editable_paths_groups_and_transparency(self):
        curve = [("M", (180, 45)), ("C", (215, 38), (182, 115), (223, 117))]
        assembly = named_group(
            "Assembly",
            box_3d("Housing", (20, 30, 92, 90), (14, -9), ("#EAEEF0", "#C8D4DA", "#93ABB7")),
            cylinder_3d("Vessel", (132, 28, 46, 80), 17, ("#ECF0F2", "#A8BFCA", "#75929F")),
            control_panel("Controls", (30, 65, 77, 30),
                          screen("Screen", (34, 69, 28, 16)),
                          knob("Knob", 66, 69, 15), button("Button", 85, 69, 15, fill="#EEF3F5")),
            caster("Caster", 28, 114, 12),
            handle("Handle", [("M", (35, 43)), ("Q", (55, 25), (72, 43))], width=3),
            tubing("Hose", curve),
            glass("Shield", (129, 30, 50, 75), opacity=.35),
            callout("Outlet", [("M", (223, 117)), ("L", (232, 112))], (233, 99, 51, 17), "Outlet"),
        )
        with tempfile.TemporaryDirectory() as work:
            scene = Path(work) / "primitives.json"
            scene.write_text(json.dumps({"version": 1, "canvas": [288, 170], "shapes": [assembly]}),
                             encoding="utf-8")
            pptx, png = build(scene, work)
            slide = Presentation(pptx).slides[0]
            group = slide.shapes[0]
            self.assertEqual(group.name, "Assembly")
            self.assertEqual(len(group.shapes), 8)
            leaves_list = list(leaves(group.shapes))
            self.assertFalse(any(s.shape_type == MSO_SHAPE_TYPE.PICTURE for s in leaves_list))
            self.assertIn("Outlet", [s.text for s in leaves_list if s.has_text_frame and s.text])
            for tag in ("a:cubicBezTo", "a:quadBezTo", "a:alpha"):
                self.assertTrue(list(group._element.iter(qn(tag))))
            shield = next(s for s in leaves_list if s.name == "Shield")
            self.assertEqual(next(shield._element.iter(qn("a:alpha"))).get("val"), "35000")
            with Image.open(png) as preview:
                self.assertNotEqual(preview.getpixel((145, 65)), (206, 223, 230))

    def test_photo_measure_palette_and_comparison(self):
        image = Image.new("RGBA", (160, 120), "white")
        draw = ImageDraw.Draw(image)
        draw.rectangle((20, 20, 139, 99), fill="#A2B8C5")
        draw.rectangle((34, 45, 103, 70), fill="#435865")
        draw.rectangle((111, 45, 129, 62), fill="#B74938")
        regions = {
            "bounds": [20,20,140,100],
            "parts": {"screen": [34,45,104,71]},
            "samples": {"panel": [34,45,104,71], "accent": [111,45,130,63]},
        }
        palette = extract(image, regions)
        self.assertEqual(palette["body"]["base"], "#A2B8C5")
        self.assertEqual(palette["panel"]["base"], "#435865")
        self.assertEqual(palette["accent"]["base"], "#B74938")
        self.assertEqual(palette, extract(image, regions))
        grid, report = grid_preview(image, regions, None, 24, 10)
        self.assertEqual(grid.size, image.size)
        self.assertEqual(report["aspect_width_over_height"], 1.5)
        self.assertEqual(report["parts"]["screen"]["size_fraction"], [0.5833,0.325])
        pair, overlay, review = comparison(image, image, None, None, 24, 160)
        self.assertEqual(pair.size, (332, 188))
        self.assertEqual(overlay.size, (160, 160))
        self.assertEqual(review["silhouette_iou"], 1)
        draw.point((0,0), fill="#47596D")
        _, overlay, review = comparison(image, image, None, None, 24, 160)
        self.assertIsNone(overlay)
        self.assertIn("overlay_unavailable", review)

    def test_paper_presets_and_scene_placement(self):
        with tempfile.TemporaryDirectory() as work:
            for preset, width in [("single-column",85),("double-column",180)]:
                path, _ = build(SCENE, work, preset=preset)
                deck = Presentation(path)
                self.assertEqual(deck.slide_width, Mm(width))
                self.assertEqual(deck.slide_height, round(Mm(width)*854/920))
                self.assertEqual(len(deck.slides[0].shapes),1)
                self.assertEqual(len(list(leaves(deck.slides[0].shapes))),187)
        deck = Presentation()
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        muffle_furnace(slide, .1, .1, 2, 2)
        equipment = place_scene(slide, SCENE, 3, 1, 4, 2, name="Workflow equipment")
        self.assertEqual(equipment.name,"Workflow equipment")
        expected_width = round(Inches(2)*920/854)
        self.assertEqual((equipment.left,equipment.top), (Inches(3)+(Inches(4)-expected_width)//2, Inches(1)))
        self.assertEqual((equipment.width,equipment.height),(expected_width,Inches(2)))
        self.assertEqual(len(list(leaves(equipment.shapes))),187)
        ids = [s.shape_id for s in leaves(slide.shapes)]
        self.assertEqual(ids, list(dict.fromkeys(ids)))

    def test_journal_examples_have_native_leaders_and_no_auxiliary_shapes(self):
        base = SCENE.parent.parent
        sources = {
            "muffle-furnace": json.loads((base/"muffle-furnace"/"scene.json").read_text(encoding="utf-8")),
            "open-lid": json.loads(SCENE.read_text(encoding="utf-8")),
            "benchtop-reactor": runpy.run_path(str(base/"benchtop-reactor"/"build.py"))["reactor"](),
        }
        expected = {
            "muffle-furnace": ("Muffle furnace", {"Vent slots", "Chamber", "Insulated door", "Control panel", "Casters"}),
            "open-lid": ("Open-lid vessel assembly", {"Hinged lid", "Base", "Jar clamp", "Vessel", "Turntable"}),
            "benchtop-reactor": ("Benchtop reactor", {"Drive housing", "Tubing", "Controller", "Side ports", "Vessel", "Catch tray"}),
        }
        auxiliary = re.compile(r"\b(?:grid|guide|auxiliary|construction|alignment)\b|网格|辅助线|参考线", re.I)

        def assert_clean(nodes):
            for node in nodes:
                self.assertIsNone(auxiliary.search(node["name"]), node["name"])
                self.assertNotIn(node.get("role"), {"guide", "grid", "construction", "alignment"})
                assert_clean(node.get("children", ()))

        with tempfile.TemporaryDirectory() as work:
            for name, scene in sources.items():
                with self.subTest(example=name):
                    assert_clean(scene["shapes"])
                    path = Path(work) / f"{name}.json"
                    path.write_text(json.dumps(scene), encoding="utf-8")
                    pptx, _ = build(path, work, preset="single-column")
                    deck = Presentation(pptx)
                    self.assertEqual(deck.slide_width, Mm(85))
                    page = deck.slides[0].shapes[0]
                    annotations = next(shape for shape in page.shapes if shape.name == ANNOTATIONS)
                    title, labels = expected[name]
                    self.assertEqual(next(shape.text for shape in annotations.shapes
                                          if shape.name == "Figure title"), title)
                    callouts = [shape for shape in annotations.shapes if shape.shape_type == MSO_SHAPE_TYPE.GROUP]
                    self.assertEqual({shape.name for shape in callouts}, labels)
                    for group in callouts:
                        parts = {shape.name: shape for shape in group.shapes}
                        self.assertEqual(set(parts), {"Anchor", "Leader", "Label"})
                        self.assertEqual(parts["Leader"].shape_type, MSO_SHAPE_TYPE.FREEFORM)
                        self.assertTrue(parts["Leader"]._element.xpath(".//a:lnTo"))
                        self.assertEqual(parts["Label"].text, group.name)
                        run = parts["Label"].text_frame.paragraphs[0].runs[0]
                        self.assertEqual(run.font.name, "Arial")
                        self.assertGreaterEqual(run.font.size.pt, 7)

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
