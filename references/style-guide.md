# Style Guide

One visual language for every figure this skill produces. Constants
live in `scripts/style.py`; change them there, not per figure.

## Canvas

- Slide size 13.33 x 7.5 in (16:9). White background.
- Title centered at the top, 24 pt bold. Keep at least 0.35 in margin
  on the left and right edges.
- Process stages run left to right on a shared baseline. Instruments
  in one row should have similar visual height (2.5 to 3.2 in).

## Palette

Gradient triples are (light, mid, dark).

| Role | Colors |
| --- | --- |
| Metal body | `E8EDF2` / `B9C4D0` / `7E8FA3` |
| Dark metal, legs, frames | `C7D0DB` / `8FA0B3` / `5C6E82` |
| Machine blue (accents, press frame) | `7FB2E5` / `3E7CB1` / `24507A` |
| Heat orange (furnace window, valves) | `FFD9A0` / `F59E42` / `C25E10` |
| Furnace body | `F2E9DC` / `D8C6A8` / `A68B62` |
| Dark glass / display | `4A4A55` / `26262E` / `101014` |
| Copper sample | `F3B27A` / `C87533` / `8A4A1C` |
| Label ink / muted text | `1F2A37` / `5B6B7B` |
| Outlines, dashed boxes | `8A97A5` |

Powder colors: Cu copper red-brown, Sn silver gray, Si dark gray,
C near black, Al pale silver, Fe warm gray (see `POWDER_COLORS`).

## Pseudo-3D techniques

- One light source, upper left. Cylinder and body gradients run
  horizontally, light on the left edge to dark on the right
  (`angle_deg=0` in `set_gradient`).
- Flat panels (furnace body, press beams) use a vertical gradient,
  light on top (`angle_deg=90`).
- Top faces and openings get a lighter ellipse; openings that are
  hollow get a dark ellipse with a lighter inner ellipse.
- Every instrument sits on a flat translucent ground ellipse plus a
  soft drop shadow on the main body. Never float an instrument.
- Side faces of boxes are one step darker than the front face.
- Outlines are 0.75 to 1.25 pt in a darker shade of the fill, never
  pure black.

## Typography and labels

- English labels: Times New Roman. Numbers on displays: Arial.
  Chinese labels: Microsoft YaHei.
- Stage caption: 14 pt bold, centered under the instrument.
- Parameters: 11.5 pt muted, one line under the caption, always with
  units (`650 MPa`, `950 °C, 2 h`, `8 h, 30 rpm`).
- Element labels under powder piles: 13 pt bold (`Cu`, `Sn`, `Si`).
- Arrows between stages: slim blue gradient arrows at mid height of
  the instruments, pointing in process direction.
- Dashed rounded boxes group raw materials or sub-processes; the
  caption still goes below the box.

## QA checklist (inspect the rendered PNG)

- [ ] No instrument overlaps its neighbor or the arrows.
- [ ] Nothing runs off the slide or touches the margins.
- [ ] All labels are readable, not clipped, not colliding.
- [ ] Instruments look grounded (shadow present, legs touch ground).
- [ ] Gradient direction is consistent; no part looks lit from the
      opposite side.
- [ ] Parameters match what the user gave, with units.
- [ ] The PPTX opens and each part is a separate editable shape
      (no single pasted picture).
