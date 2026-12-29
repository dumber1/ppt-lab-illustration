# Drawing reference guide

## Choose the view before choosing the asset

| View | What the reader should see | When to choose it |
| --- | --- | --- |
| Equipment exterior | Recognizable silhouette, major housings, supports, controls | Equipment identification or a stage icon in an experimental workflow |
| Internal cutaway or exploded assembly | Concealed parts and their relative positions or assembly order | The method depends on internal geometry, such as a specimen within an SPS die |
| Operating principle or contact detail | Working parts and their interaction, such as contact, rotation, or load | The reader needs to understand how the experiment operates |
| Material or specimen | Feedstock form, sample shape, or a transition between material states | The preparation sequence depends on the material state |

A workflow can include an exterior view plus one inset when the inset explains
a relationship that matters. Confirm the model and view from the current
input. A principle diagram or die cutaway cannot establish a machine's outer
housing. An exterior photo alone cannot establish concealed structures.

## Reference assets

The PNGs are original reference sheets supplied by the project owner from the
PowerPoint drawing collection. Each sheet may include multiple views. Inspect
the relevant region. Use the image to guide native PowerPoint redrawing and
leave the PNG out of the editable illustration.

| Reference sheet | View types covered | Reusable visual details | Source deck, if supplied |
| --- | --- | --- | --- |
| [Flask](../assets/references/Flask1.png) | Equipment exterior and component states | Glassware silhouette, liquid surface, tilted beaker, magnetic stirrer exterior | Slide 3 |
| [SPS](../assets/references/SPS1.png) | Operating principle and internal cutaway / exploded assembly | Left: load frame and current schematic. Center: punches, cutaway die, liner and specimen. Right: material and specimen examples | Slides 1–2 |
| [HT-1000](../assets/references/HT-10001.png) | Operating principle and contact detail | Loading assembly, ball–disc contact, wear track and rotation axis | Slides 4–5 |
| [Powder](../assets/references/powder1.png) | Material representations | Powder heaps, granular clusters, platelets, sheet-like forms | Slide 6 |

If the user supplies `仪器示意图.pptx`, inspect the matching slide and use
editable shapes from a working copy where appropriate. Prefer current
user-provided evidence for machine geometry, configuration, experimental
parameters, and sample shape. Without a matching reference, use the component
catalog for generic shapes or redraw from the current input. The repository
reference set has no verified stand-alone exterior for the SPS or HT-1000.

## Native PowerPoint assets

| Asset | Editable group | Preview | Provenance and use |
| --- | --- | --- | --- |
| [Ball-mill cutaway](../assets/editable/ball-mill-cutaway.pptx) | `ball-mill-cutaway` | [PNG](../assets/references/ball-mill-cutaway.png) | Source deck slide 7. Shows the vertical milling jar, media, feedstock, axis and rotation arrow. Adapt particle colors to the current feedstock. Use a different view for a different milling configuration. |
| [SPS die cutaway](../assets/editable/sps-die-cutaway.pptx) | `sps-die-cutaway` | [PNG](../assets/references/sps-die-cutaway.png) | Source deck slide 1, central cutaway group. Shows upper and lower punches, exposed die, lining and specimen. Use only for a matching SPS configuration. |

Open asset slide 1 and copy the named shape group into the target slide as
editable PowerPoint shapes. The group can be expanded to edit the underlying
parts. If automating the copy, check that the native object hierarchy survives
the transfer. For layout previews, use the companion PNG. The
[Cu–graphite example](../examples/cu-graphite.md) demonstrates the two assets
in the same process sequence.

## When to ask the user

- Use the view already specified or clearly implied by the request. For a
  preparation workflow, default to recognizable exterior or stage icons and
  add a detail only if it communicates something the workflow needs.
- Ask one focused question when the view changes what the figure communicates
  and the request is unclear. For example, ask whether the SPS stage should
  show the equipment exterior, a die cutaway, or both.
- Ask for a photo when model-specific exterior details matter and are missing.
  Ask for an internal reference when exact internal geometry or contact
  matters. Continue stages or panels that the supplied evidence supports.
- Include temperature, pressure, speed, time, and other conditions only when
  supplied or confirmed. Omit missing optional values. Ask when a missing
  condition changes the depicted process. Never carry example values forward.

## Review against the intended use

For a manuscript panel, check readability at the intended placement size.
Keep the silhouette and key parts recognizable. Use consistent occlusion and
lighting, restrained strokes and shadows, short labels, balanced whitespace
and stage spacing, and arrows that support the reading order. Use a slide
title only when the requested layout needs one. Verify sample geometry,
including whether a disc has a bore. Check that arrows, labels, and
subassemblies remain editable in the PPTX. A rendered preview is required
for visual sign-off when the renderer is available.
