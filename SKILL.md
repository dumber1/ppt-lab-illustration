---
name: ppt-lab-illustration
description: >-
  Create native editable PowerPoint figures for materials research papers and
  experiments, with an initial focus on metallic materials preparation. Use for
  redrawing lab equipment photos or reference images as pseudo-3D shapes,
  illustrating instrument operating principles, or turning written experimental
  procedures into preparation and workflow diagrams. Preview the proposed figure
  for approval before building the final editable PowerPoint.
---

# PPT Lab Illustration

Build figures from native PowerPoint shapes, freeforms, lines, and editable
text. Group and name meaningful parts so users can move a device as a unit or
edit its parts. The first release prioritizes metallic materials preparation,
especially powder metallurgy.

## Select the material module

Infer the material family from the user's stated material, composition,
feedstock, and process. Prefer an explicit material designation over process
keywords. For example, SPS is a process and can apply to several material
families. Resolve the material module separately from the drawing mode.

| Material module | Status and routing |
| --- | --- |
| Metals | Active. Use for metals, alloys, and metal-matrix composites such as Cu–Sn–Si powder metallurgy. Read the [drawing reference guide](references/drawing-references.md) for matching references. |
| Other or mixed materials | Shared workflow until a dedicated module exists. Use the user's process and references. Apply the metal module only to stages where its components actually fit. |

For a multi-material experiment, route by the matrix or by stage when the
stages need distinct references. Ask about the material only if it remains
ambiguous and changes the drawing or the needed references. Register future
modules here with their trigger criteria and reference links, and load
module-specific guidance only when the module is selected.

## Select the drawing mode

Use the mode that answers the user's question. Combine modes when a preparation
figure needs a redrawn instrument, a cutaway, or a testing inset.

### 1. Equipment redraw from a photo or image

Use the [equipment-redraw module](modules/equipment-redraw.md) for photo-based drawings. Follow the module’s review workflow. For scene-based redraws, generate the PNG directly from the scene and use an Office-rendered preview when available.
Finished redraws must pass the [journal figure and anti-AI self-check](references/de-ai-flavor.md).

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
reported by the user. For a workflow with internal equipment views, use the
[Cu–graphite example](examples/cu-graphite.md) to see how to record stages,
assign native assets, and render an approval preview. The older
[linear layout demo](examples/example_process_flow.py) illustrates spacing
only; build the current stage sequence from the user's input. Use grouped lanes or separate rows when parallel
conditions, shared steps, or a return path need to be clear. Place each supplied
parameter with its stage and preserve its unit. Finished workflow figures must
also pass the [journal figure and anti-AI self-check](references/de-ai-flavor.md). Ask about gaps only if they
change the depicted sequence, structure, or scientific meaning.

## Plan the figure and choose references

Before drawing, identify the figure's purpose, the views that will make it
clear, the verified stages and parameters, and the requested output size or
language when provided. Read the [drawing reference guide](references/drawing-references.md)
and inspect only the PNGs that match the planned views. The guide also defines
when a missing detail needs a user question.

Check the guide for a matching editable asset before rebuilding a device.
Reuse its named native group when the configuration and requested view match.
Use its companion PNG only in a working preview. Keep a shared stage list
with asset IDs, confirmed labels and geometry for preview and final assembly.
For a solid specimen, use a solid primitive; the legacy sample_disc helper
always draws a central hole.

Treat repository examples as layout and drawing references. Match a device to
its supplied photo or verified configuration before reusing geometry. Apply
the style guide's page, title, shadow, and layout defaults only where they suit
the intended placement, especially when the figure will sit inside a paper.

## Preview and approve

Before previewing, map each equipment or material drawing to the actual
source image region, editable source object, or explicit user description
that supports it. Open each selected image and inspect the relevant region.
Keep the reference's visible silhouette, camera angle when useful, key
assemblies, and contact or connection points. If using image generation for a
mockup, pass the actual selected images as inputs and compare the result to
them. When a reference-driven render drifts, redraw from the reference using
native geometry or reuse the supplied editable source. A text-only image
generation prompt does not fulfill a reference-based redraw.

If equipment references are missing, identify only the missing stages. Ask for
a photo or editable source when the requested figure must match the real
equipment. For an interim layout, use clearly labeled stage placeholders or
show only the supported parts. Use generic machines only when the user asks
for or accepts a generic schematic.

1. Produce one standalone image preview of the whole proposed figure at its
   intended aspect ratio. Show the actual stage order, chosen equipment views,
   material states, labels, arrows, and insets. Use the user's verified
   parameters and omit optional unconfirmed values. A native-shape draft render
   or an image mockup is suitable. Inspect the preview before showing it.
2. Present the preview and call out assumptions that affect the science or
   geometry. For equipment redraws, use the module’s policy for approved scenes
   and explicit requests for direct PPTX delivery. For other cases, ask whether to revise it or proceed with the formal editable
   PowerPoint. Stop before generating or delivering the formal PPTX until the
   user explicitly approves a specific preview. If the user requests changes
   to the proposed figure, show the revised preview for approval.
3. Carry the approved layout, shape relationships, and labels into the native
   PowerPoint build. A rendered or generated mockup guides reconstruction.
   Use editable PowerPoint objects for the final illustration; keep the
   preview image external to the deck.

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
Direct scene previews for equipment redraws use Pillow. The legacy PowerPoint
renderer requires LibreOffice (`soffice`) and, for multi-slide decks, `pdftoppm`.
If Office rendering is unavailable, report which preview was produced.
