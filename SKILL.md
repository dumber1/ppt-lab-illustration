---
name: ppt-lab-illustration
description: Draw laboratory instrument and apparatus pseudo-3D illustrations (process flows, equipment schematics, powder/sample diagrams) as native editable PowerPoint .pptx files built from python-pptx shapes with gradient fills. Use when the user wants a scientific figure of lab equipment or an experimental procedure that stays editable in PowerPoint, WPS or LibreOffice.
---

# PPT Lab Illustration

Draw laboratory instruments as pseudo-3D illustrations made only of
native PowerPoint shapes, so every part stays editable.

## When to use

- The user asks for a figure of lab equipment, an apparatus schematic,
  or an experimental process flow for a paper, thesis or slides.
- The user provides a reference figure and wants a similar editable
  version, or wants instruments added, removed or relabeled.
- The user wants powder piles, specimens or samples drawn in the same
  pseudo-3D style.

## Inputs and outputs

- Input: instrument names or a process description, stage parameters
  (temperature, pressure, time, speed), label language, and optionally
  a reference image.
- Output: one `.pptx` (13.33 x 7.5 in slide by default) plus a PNG
  preview rendered from it. Deliver both, and say the PPTX is fully
  editable shape by shape.

## Workflow

- Decompose the figure into stages and instruments before writing
  code. List each stage, its instrument, its caption and its
  parameters, and confirm anything ambiguous with the user.
- Read `references/component-catalog.md` and pick existing components
  from `scripts/components.py` first. Write a new component function
  only when nothing fits, following the same signature
  `(slide, x, y, w, h, ...)` in inches.
- Read `references/style-guide.md` and reuse the palette, fonts and
  gradient directions from `scripts/style.py`. Do not invent new
  colors per figure.
- Compose the slide in a Python script: title, instruments left to
  right in process order, `arrow_flow` between stages, bold stage
  captions below, muted parameter lines under the captions.
- Run the script, then render a preview with
  `scripts/render_preview.py` (LibreOffice headless).
- Open the PNG and inspect it yourself. Check for overlaps, parts
  floating or disconnected, labels colliding or overflowing, arrows
  pointing the wrong way, and anything running off the slide.
- Fix the code and re-render until the preview passes the QA
  checklist in `references/style-guide.md`. Never deliver a figure
  you have not looked at.
- Deliver the PPTX and PNG, and mention which components were reused
  or newly added.

## Rules

- Build figures only from native shapes, freeforms and text boxes.
  Never paste a rasterized whole figure, a screenshot or an
  AI-generated image as the illustration.
- Keep one light source: gradients run light on the left to dark on
  the right for cylinders, top faces get a lighter ellipse, and every
  instrument sits on a ground shadow.
- Keep labels short. Stage name in bold, parameters on a second
  muted line, units always attached to numbers.
- Do not invent experimental parameters. Use only values the user
  gave, or mark placeholders clearly and ask.
- New components go into `scripts/components.py` and get a row in
  `references/component-catalog.md`, so the library grows with use.

## Setup

- Install dependencies once: `pip install -r requirements.txt`
  (python-pptx and Pillow).
- Preview rendering needs LibreOffice (`soffice`) on PATH, and
  `pdftoppm` (poppler) for multi-slide decks. Without LibreOffice,
  deliver the PPTX and say the preview could not be rendered.

## Example

- Run `python examples/example_process_flow.py` to build
  `examples/process_flow.pptx`: raw material powder piles, premixing
  tank, V-shaped mixer, cold press, sintering furnace and sample
  disc in one process flow. Use it as the layout template for new
  process figures.
