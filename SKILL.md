---
name: ppt-lab-illustration
description: >-
  Create native editable PowerPoint figures for materials research papers and
  experiments, with an initial focus on metallic materials preparation. Use for
  redrawing lab equipment photos or reference images as pseudo-3D shapes,
  illustrating instrument operating principles, or turning written experimental
  procedures into editable preparation and workflow diagrams.
---

# PPT Lab Illustration

Build figures from native PowerPoint shapes, freeforms, lines, and editable
text. Group and name meaningful parts so users can move a device as a unit or
edit its parts. The first release prioritizes metallic materials preparation,
especially powder metallurgy.

## Select the drawing mode

Use the mode that answers the user's question. Combine modes when a preparation
figure needs a redrawn instrument, a cutaway, or a testing inset.

### 1. Equipment redraw from a photo or image

Identify the device silhouette and the visible assemblies that distinguish it.
Rebuild the casing, supports, controls, and other relevant parts with native
shapes. Use consistent face angles, gradients, and occlusion to suggest depth.
Preserve identifying proportions and connections when visible. Follow the
requested view or use the clearest view supported by the reference. Leave
uncertain hidden geometry out unless the user supplies another view or explains it.

### 2. Equipment principle and experimental setup

Identify the relationship the figure must show, such as contact and relative
motion, or the position of a specimen inside a die. Use a cutaway, exploded view,
or local inset as needed. Keep load and motion arrows distinct from stage
arrows. Confirm the contact point, arrow direction, component labels, and any
internal structure against the current reference or experiment description.
Use HT-1000 as a reference for ball-on-disc contact and SPS for the punch–die–sample
assembly when the configurations match.

### 3. Experimental workflow or materials preparation

Extract the stages, material states, equipment, supplied parameters, and
branching or merging relationships from the description. For a powder metallurgy
workflow, typical objects include feedstock powders, mixing equipment, compaction
or sintering equipment, and the resulting specimen. Include only the stages
reported by the user. Use [the process-flow example](examples/example_process_flow.py)
for a short linear sequence. Use grouped lanes or separate rows when parallel
conditions, shared steps, or a return path need to be clear. Place each supplied
parameter with its stage and preserve its unit. Ask about gaps only if they
change the depicted sequence, structure, or scientific meaning.

## Plan the figure and choose references

Before drawing, identify the figure's purpose, the views that will make it
clear, the verified stages and parameters, and the requested output size or
language when provided. Read the [drawing reference guide](references/drawing-references.md)
and inspect only the PNGs that match the planned views. The guide also defines
when a missing detail needs a user question.

Treat repository examples as layout and drawing references. Match a device to
its supplied photo or verified configuration before reusing geometry. Apply
the style guide's page, title, shadow, and layout defaults only where they suit
the intended placement, especially when the figure will sit inside a paper.

## Build and verify the PowerPoint

1. Read the [component catalog](references/component-catalog.md) for suitable
   shapes and the [style guide](references/style-guide.md) for palette,
   lighting, typography, and QA. Apply its linear layout guidance to linear
   workflows. Preserve the requested canvas and label language, with a 16:9
   slide as the default.
2. Use `scripts/components.py` and `scripts/style.py` for generated parts.
   For a new reusable component, follow the existing
   `(slide, x, y, w, h, ...)` signature in inches and update the catalog when
   contributing it to the skill. Keep figure-specific details in the figure script.
3. Check the generated PPTX for editable geometry and text across the
   illustration. Recurse into groups when inspecting the objects. Check that
   the most important parts can be selected independently and that no
   illustration is flattened into a picture.
4. Render with `scripts/render_preview.py` and inspect the result. Check
   clipping, overlaps, labels, layering, contact and connection points, and arrow
   direction. Verify sample names, test conditions, and units against the input.
   Compare silhouette, contact or assembly positions, and visual hierarchy against
   the chosen references at the intended display size. Fix issues and render again.
5. Deliver the editable PPTX and rendered PNG. State any unverified
   scientific detail or editability check that could not be performed.

Install the Python dependencies with `pip install -r requirements.txt`.
Preview rendering requires LibreOffice (`soffice`) and, for multi-slide decks,
`pdftoppm`. If rendering dependencies are unavailable, deliver the PPTX and
report the missing preview.
