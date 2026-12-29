# Authoring reusable redraw geometry

The scene runner takes editable geometry in the source photo's projected
coordinates. Use `scripts/redraw_primitives.py` to compose recurring parts.
Trace unique silhouettes such as a hinged cover with explicit paths.

| Need | Primitive |
| --- | --- |
| Enclosure or cylindrical vessel | `box_3d`, `cylinder_3d` |
| Fascia, display and controls | `control_panel`, `screen`, `button`, `knob` |
| Supports and grips | `caster`, `handle` |
| Curves, hoses and transparent faces | `freeform`, `tubing`, `glass` |
| Callouts and nested assemblies | `label`, `callout`, `named_group` |

For example, construct a control panel before composing the full scene:

```python
from redraw_primitives import button, control_panel, knob, screen

panel = control_panel(
    "Control panel", (75, 305, 157, 44),
    screen("Blank screen", (83, 313, 64, 27)),
    knob("Selector", 159, 316, 20),
    button("Run", 191, 316, 20, fill="#76BF9F"),
)
```

Place `panel` as a node in `{"version": 1, "canvas": [800, 600], "shapes": [...]}`
and write it as JSON. Shape order is back to front. Coordinates are in pixels
starting at the canvas's top-left. A path uses explicit absolute `M` (start),
`L` (line), `Q` (quadratic), `C` (cubic), and `Z` (close) commands.
`opacity` is fill opacity, from greater than 0 through 1. A glass outline
stays opaque. Text is a native text box with a single line and a font and size
specified by the scene. Choose a locally installed font for accurate glyphs in
the PNG, especially for non-Latin scripts.

A `children` array defines a named group, which becomes a native PowerPoint
group. Nest it when an assembly such as a vessel and its clamp should move
together while retaining independent subgroups. The renderer checks canvas
bounds and keeps the geometry, not a picture, in the slide.

## Reuse in workflow figures

Use photo-derived scenes for specific equipment whose shape or port layout
matters. Use the existing `scripts/components.py` functions for generic
equipment icons in established workflows. Both paths produce native objects
and can be used on the same slide:

```python
from render_equipment_redraw import place_scene

equipment = place_scene(slide, "build/benchtop-reactor/scene.json",
                        x=2, y=1, w=3, h=3, name="Reactor")
```

The placement bounds are in inches. The scene is centered and fitted without
stretching, and the returned group keeps its editable subgroups. Use source
scenes sized to their intended icon appearance, particularly when the scene
includes labels or very thin lines.

For standalone paper figures, pass `--preset single-column` (85 mm wide) or
`--preset double-column` (180 mm). Both presets preserve the scene aspect
ratio and set the PPT page width. Check your journal's exact column widths
when they differ. The review PNG uses the scene pixel dimensions.
