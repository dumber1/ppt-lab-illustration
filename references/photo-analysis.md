# Photo analysis and review commands

From the repository root, with Python and the project requirements installed:

```bash
python scripts/sample_equipment_palette.py photo.png --out build/palette.json
python scripts/inspect_equipment_photo.py measure photo.png --out-dir build/review
python scripts/inspect_equipment_photo.py compare photo.png build/scene.png --out-dir build/review
```

The palette JSON contains highlight/base/shade triplets for body, panel and
accent. With no region data, it uses color clusters and marks results as
inferred or fallback. With region data, each designated role uses the median
color of its crop, ignoring transparent pixels. The highlight and shade move
each RGB channel by at most 20 levels.

Measure writes a 10 × 10 grid by default, a projected outline aspect ratio, and
the relative size and position of each box supplied in a regions file. These
percentages are image measurements. The scripts interpret rectangles as
`[left, top, right, bottom]` in pixels of the EXIF-oriented photo, with
exclusive right and bottom edges. A single regions file can provide the
equipment box, named parts, and color samples:

```json
{
  "bounds": [15, 20, 380, 280],
  "parts": {"panel": [45, 170, 335, 240]},
  "samples": {"body": [90, 55, 180, 100], "panel": [70, 180, 100, 200]}
}
```

Pass it to either command with `--regions`. Without a manual equipment box,
measure uses image alpha, a supplied `--mask`, or color distance from a
uniform background to estimate the equipment's outer bounds. For a busy
background, use a manual box or a same-size black-and-white foreground mask.

Compare always creates a same-size side-by-side image and a JSON report.
The optional outline overlay is blue for the reference, orange for the
redraw, and purple where the strokes touch. The report includes mask
provenance and intersection over union when both masks are usable. Use
`--source-mask` and `--redraw-mask` when you have reviewed masks. Both panels
are fitted to the same canvas without stretching or separately cropping the
subjects. Match the photo's framing in the redraw for a meaningful overlay.
Repeated parts, ports, routing, and occlusion still need a photo comparison.
An estimated mask can miss highlights or include shadows.

See the [reactor example](../examples/equipment-redraw/benchtop-reactor/README.md)
for a real reference with manually confirmed regions and a foreground mask.
