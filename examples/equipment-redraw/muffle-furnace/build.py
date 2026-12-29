"""Rebuild the reviewed muffle-furnace example from its traced shape data."""

from pathlib import Path
import sys

EXAMPLE = Path(__file__).resolve().parent
ROOT = EXAMPLE.parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from render_equipment_redraw import build

if __name__ == "__main__":
    for output in build(EXAMPLE / "scene.json", ROOT / "build" / "muffle-furnace"):
        print(output)
