"""Render a .pptx to PNG previews with LibreOffice headless.

Usage:
    python scripts/render_preview.py figure.pptx [output_dir]

Converts to PDF via soffice, then to PNG via pdftoppm if available,
otherwise via Pillow is not possible for PDF, so it falls back to
LibreOffice's direct PNG export (first slide only). Prints the PNG
path(s). If LibreOffice is missing, prints how to install it and
exits with code 2 without raising.
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def render(pptx_path, out_dir=None):
    pptx_path = Path(pptx_path).resolve()
    out_dir = Path(out_dir).resolve() if out_dir else pptx_path.parent
    out_dir.mkdir(parents=True, exist_ok=True)

    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        print("LibreOffice not found (soffice). Install it to render "
              "previews, e.g. `sudo apt install libreoffice` or download "
              "from https://www.libreoffice.org/download/. "
              "The .pptx itself is unaffected.")
        return []

    pngs = []
    pdftoppm = shutil.which("pdftoppm")
    with tempfile.TemporaryDirectory() as tmp:
        if pdftoppm:
            subprocess.run(
                [soffice, "--headless", "--convert-to", "pdf",
                 "--outdir", tmp, str(pptx_path)],
                check=True, capture_output=True, text=True, timeout=180,
            )
            pdf = Path(tmp) / (pptx_path.stem + ".pdf")
            prefix = out_dir / pptx_path.stem
            subprocess.run(
                [pdftoppm, "-png", "-r", "150", str(pdf), str(prefix)],
                check=True, capture_output=True, text=True, timeout=180,
            )
            pngs = sorted(out_dir.glob(pptx_path.stem + "-*.png"))
            # Normalize single-slide name to <stem>.png
            if len(pngs) == 1:
                target = out_dir / (pptx_path.stem + ".png")
                pngs[0].replace(target)
                pngs = [target]
        else:
            subprocess.run(
                [soffice, "--headless", "--convert-to", "png",
                 "--outdir", str(out_dir), str(pptx_path)],
                check=True, capture_output=True, text=True, timeout=180,
            )
            png = out_dir / (pptx_path.stem + ".png")
            pngs = [png] if png.exists() else []
    for png in pngs:
        print(png)
    return pngs


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    result = render(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    sys.exit(0 if result else 2)
