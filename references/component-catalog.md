# Component Catalog

All components live in `scripts/components.py`. Signature convention:
`component(slide, x, y, w, h, ...)` with coordinates in inches; the
component fills the given box. Labels drawn by a component go just
below its box unless noted.

## Available

| Component | Draws | Key parameters | Use for |
| --- | --- | --- | --- |
| `powder_pile` | Conical powder pile with speckles and element label | `element` (Cu/Sn/Si/C/Al/Fe), `label`, `seed` | Raw material powders |
| `sample_disc` | Ring/disc specimen at a slight angle | `colors`, `label` | Sintered sample, brake pad, pellet |
| `cylinder_tank` | Lidded cylindrical tank on legs, bands, outlet valve | `body`, `accent` gradients | Premixing bucket, storage tank, reactor |
| `v_mixer` | V-shaped twin-shell mixer on a stand with motor | `body`, `accent` gradients | Powder mixing stage |
| `cold_press` | Hydraulic press: frame, ram, die, pressure gauge | `frame`, `body` gradients | Cold pressing / compaction |
| `muffle_furnace` | Box furnace, glowing door window, controller display | `body`, `accent`, `display` text | Sintering, heat treatment, annealing |
| `arrow_flow` | Slim right-pointing process arrow | `w`, `h`; `y` is the vertical center | Between process stages |
| `dashed_group_box` | Dashed rounded rectangle with optional title | `title`, `title_size` | Grouping raw materials or a sub-process |
| `label_text` | Text box, centered by default | `size`, `bold`, `color`, `font`, `align` | Captions, parameters, annotations |

Helpers in `scripts/style.py`: `add_shape`, `add_freeform`,
`set_gradient`, `set_shadow`, `set_line` (with `dash`),
`ground_shadow`, plus the palette and fonts.

Note: python-pptx freeform coordinates are integers. `add_freeform`
already converts inches to thousandths of an inch; always pass plain
inch tuples to it.

## Planned additions

- `ball_mill` — planetary / roller ball mill with jars
- `tube_furnace` — horizontal tube furnace with gas inlet
- `hot_press` / `sps` — hot pressing and spark plasma sintering
- `friction_tester` — pin-on-disc / brake dynamometer bench
- `balance` — analytical balance with weighing boat
- `sieve` — sieve stack for powder size classification
- `microscope` — optical microscope / SEM schematic
- `pipe` and `valve` — connectors for gas/liquid lines
- `thermocouple` and `gauge` — standalone sensor callouts
- `beaker`, `flask`, `crucible` — wet-chemistry glassware

When adding a component: keep the signature convention, reuse palette
gradients, add a row above, and extend `tests/test_components.py`.
