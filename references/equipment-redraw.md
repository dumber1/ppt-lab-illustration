# Equipment redraw protocol

Use this protocol for a photo-driven, editable PowerPoint illustration. For an
accepted scene, rebuild directly with the scene renderer. Reopening the reference
and reauthoring the geometry are useful only when the source or requested view changes.

## 1. Read the reference

One clear photo is enough when it shows the requested view and the distinguishing
assemblies. A neutral background, adequate resolution, and an identified model
help when available. Ask for another photo only if the missing view or detail
would change the requested structure. Keep the photographed perspective by
default. If the user requests a squarer view, correct obvious camera distortion
consistently across shared axes and disclose the change. Avoid inferring hidden
geometry or using pixel measurements as physical dimensions.

Run the [photo analysis commands](photo-analysis.md) to sample the palette, map
projected proportions, and prepare review overlays. Record a short analysis
before drawing:

| Field | Record |
| --- | --- |
| View and silhouette | Visible faces, camera direction, open or closed parts, outline bounding box and width-to-height ratio |
| Anchors and proportions | Opening, hinges, footprint, supports, major panels, and their positions relative to the silhouette |
| Assemblies and occlusion | Counts, which parts overlap, attachment points, and parts that remain uncertain |
| Palette | Highlight, base and shade sampled or visually inferred from broad surfaces; adjust them together for readability |
| Detail decisions | What to retain, simplify or omit, and what the source fails to establish |
| Fidelity | Icon, recognizable equipment illustration (default), or detail view |

In icon mode retain the silhouette and distinguishing parts. At the default
level retain the view, relative proportions, major interfaces and the count and
placement of visible assemblies. Use detail mode when hardware, contacts or
controls need to be read at enlargement and the source supports them.

## 2. Draw the scene

- Block out the silhouette and attachment points before adding fasteners,
  vents or controls. Keep shared depth directions consistent within the device.
  Follow the photo's convergence where visible. Reuse exact geometry only when
  the assembly matches. For repeated parts, transform shared shapes and adjust
  the visible overlap.
- Use the approved rounded style: restrained local color differences, selective
  thin outlines, rounded corners where appropriate, and a weak optional ground
  shadow. Use fill contrast to distinguish adjacent planes. Where a boundary needs a stroke, start at 1 scene pixel; use heavier strokes only when the stroke depicts a physical part such as a hose. Apply a common
  lighting direction within the same illustration.
- Trace visible cables along their supported route with a stroked curve.
  For transparent material, keep the visible rim, show only the structures
  supported by the photo, and use a restrained translucent fill where the
  authoring format supports it. Use fill opacity and an opaque rim for scene-based glass.
- Omit incidental branding and unreadable screen text by default. Keep a logo
  only when requested and supplied by the user. Render a control display as
  blank or as a clear schematic when its reading is uncertain. Include
  quantitative readings only if the user confirms them.
- Put meaningful assemblies in named native groups. Keep individual geometry
  editable within each group. Use one approved scene as the source of both the
  preview and the PPTX.

## 3. Review and deliver

For a new photo, show one side-by-side review at comparable scale by default.
Check the silhouette and aspect ratio, alignment of key anchors, visible part
count, open/closed state, overlap, attachment points, label accuracy, and
whether simplification changes the interpretation. Ask only about uncertainties
that affect the result. If the user requests direct PPTX delivery, use the
same checks locally and skip the separate approval turn. If the scene was
already approved, rebuild it without another approval round.

The scene renderer creates a PNG from the same shapes as the PPTX without
PowerPoint or LibreOffice. This PNG is a geometry and layout preview. Where
available, also open or render the generated PPTX in an Office application to
check application-specific rendering. Recurse into the package's shape groups
to confirm editability and the absence of picture objects. If the assistant
cannot see images, it can build and check the file structure, then share the
PNG for the user to inspect.

### Photo comparison checklist

Run the full [journal figure and anti-AI checklist](de-ai-flavor.md) before sign-off.

- [ ] After scaling to the same height, the overall width and silhouette match the source.
- [ ] Mark and compare the main anchors in both views: hinges, opening, panel, supports, and contact points.
- [ ] Confirm the number and relative exposure of visible assemblies; do not give hidden parts more exposure than in the photo.
- [ ] Check that omitted labels, reflections, or fasteners do not change interpretation.
- [ ] **Information layer complete.** Verify the title, English component labels, leader endpoints, any confirmed parameters, and legibility at 85 mm.
- [ ] **Decorative elements cleared.** Check that every element has a structural or explanatory purpose and that auxiliary grids and guides are absent.
- [ ] Open the selection pane or inspect the native slide tree and check meaningful names, independent subgroups, and the absence of rasterized illustration parts.

Use the [geometry primitives](redraw-primitives.md) for recurring forms and custom
paths for device-specific silhouettes. Compare the [reproducible muffle furnace](../examples/equipment-redraw/muffle-furnace/README.md)
for layered flat panels with the [reproducible open-lid equipment example](../examples/equipment-redraw/open-lid/README.md)
for a curved cover, a turntable, and overlapping cylindrical vessels. Both include a
source photo, analysis, editable geometry, and a build command.
