"""Annotate projected photo proportions and compare a redraw against its source."""

import argparse
import json
from pathlib import Path
from statistics import median

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

from sample_equipment_palette import box, read_photo


def mask_for(image, path=None, threshold=24):
    if path:
        with Image.open(path) as supplied:
            if supplied.size != image.size:
                raise ValueError("Mask dimensions must match the EXIF-oriented image")
            return supplied.convert("L").point(lambda value: 255 if value >= 128 else 0)
    alpha = image.getchannel("A")
    if alpha.getextrema()[0] < 128:
        return alpha.point(lambda value: 255 if value >= 128 else 0)
    rgb = image.convert("RGB")
    corners = (rgb.getpixel((0,0)), rgb.getpixel((rgb.width-1,0)),
               rgb.getpixel((0,rgb.height-1)), rgb.getpixel((rgb.width-1,rgb.height-1)))
    if any(max(c)-min(c) > 32 for c in zip(*corners)):
        raise ValueError("Uneven background corners; provide a foreground mask or a manual measurement box")
    background = tuple(round(median(c)) for c in zip(*corners))
    r,g,b = ImageChops.difference(rgb, Image.new("RGB", rgb.size, background)).split()
    return ImageChops.lighter(ImageChops.lighter(r,g),b).point(
        lambda value: 255 if value >= threshold else 0)


def white_background(image):
    surface = Image.new("RGB", image.size, "white")
    surface.paste(image, mask=image.getchannel("A"))
    return surface


def grid_preview(image, annotations, mask_path, threshold, divisions):
    bounds = (box(annotations["bounds"], image.size) if "bounds" in annotations
              else mask_for(image, mask_path, threshold).getbbox())
    if bounds is None:
        raise ValueError("No measurable foreground")
    x1,y1,x2,y2 = bounds
    w,h = x2-x1,y2-y1
    surface = white_background(image)
    draw = ImageDraw.Draw(surface, "RGBA")
    for i in range(divisions+1):
        x,y = x1+w*i/divisions,y1+h*i/divisions
        draw.line((x,y1,x,y2-1), fill=(39,122,156,130))
        draw.line((x1,y,x2-1,y), fill=(39,122,156,130))
    draw.rectangle((x1,y1,x2-1,y2-1), outline="#236783", width=2)
    parts = {}
    for index,(name,value) in enumerate(annotations.get("parts", {}).items(),1):
        a,b,c,d = box(value, image.size)
        if a < x1 or b < y1 or c > x2 or d > y2:
            raise ValueError(f"Part outside the equipment box: {name}")
        draw.rectangle((a,b,c-1,d-1), outline="#E17825", width=2)
        draw.rectangle((a,b,a+19,b+16), fill="#E17825")
        draw.text((a+2,b+1), str(index), fill="white")
        parts[name] = {
            "label": index, "box_px": [a,b,c,d],
            "offset_fraction": [round((a-x1)/w,4), round((b-y1)/h,4)],
            "size_fraction": [round((c-a)/w,4), round((d-b)/h,4)],
        }
    report = {"source_px": list(image.size), "equipment_box_px": list(bounds),
              "aspect_width_over_height": round(w/h,4), "parts": parts,
              "box_source": "manual" if "bounds" in annotations else "foreground mask"}
    draw.text((x1,max(0,y1-16)), f"W/H {w/h:.2f}", fill="#236783",
              stroke_width=1, stroke_fill="white")
    return surface, report


def contain(image, target, color, resample=Image.Resampling.LANCZOS):
    fitted = ImageOps.contain(image, target, resample)
    canvas = Image.new(image.mode, target, color)
    canvas.paste(fitted, ((target[0]-fitted.width)//2,(target[1]-fitted.height)//2))
    return canvas


def outline(mask):
    return ImageChops.subtract(mask, mask.filter(ImageFilter.MinFilter(5)))


def comparison(source, redraw, source_mask, redraw_mask, threshold, panel_size):
    target = (panel_size,panel_size)
    first = contain(white_background(source), target, "white")
    second = contain(white_background(redraw), target, "white")
    gap, header = 12, 28
    joined = Image.new("RGB", (panel_size*2+gap, panel_size+header), "#EAF0F2")
    joined.paste(first,(0,header))
    joined.paste(second,(panel_size+gap,header))
    draw = ImageDraw.Draw(joined)
    draw.text((10,7), "Reference", fill="#23434F")
    draw.text((panel_size+gap+10,7), "Redraw", fill="#23434F")
    report = {"alignment":"same canvas, centered fit", "panel_px": list(target)}
    try:
        a = contain(mask_for(source,source_mask,threshold),target,0,Image.Resampling.NEAREST)
        b = contain(mask_for(redraw,redraw_mask,threshold),target,0,Image.Resampling.NEAREST)
    except ValueError as error:
        if source_mask or redraw_mask:
            raise
        report["overlay_unavailable"] = str(error)
        return joined, None, report
    union = ImageChops.lighter(a,b).histogram()[255]
    if not union or not a.getbbox() or not b.getbbox():
        report["overlay_unavailable"] = "Empty foreground mask"
        return joined, None, report
    overlap = ImageChops.darker(a,b).histogram()[255]
    overlay = Image.blend(first, Image.new("RGB", target, "white"), .62)
    reference_outline, redraw_outline = outline(a), outline(b)
    overlay.paste("#0076C0", mask=reference_outline)
    overlay.paste("#DB6A25", mask=redraw_outline)
    overlay.paste("#674D8E", mask=ImageChops.darker(reference_outline, redraw_outline))
    report.update(source_box_px=a.getbbox(), redraw_box_px=b.getbbox(),
                  silhouette_iou=round(overlap/union,4),
                  source_mask="supplied" if source_mask else "estimated",
                  redraw_mask="supplied" if redraw_mask else "estimated")
    return joined, overlay, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    measure = commands.add_parser("measure")
    measure.add_argument("source", type=Path)
    measure.add_argument("--regions", type=Path)
    measure.add_argument("--mask", type=Path)
    measure.add_argument("--grid", type=int, default=10)
    compare = commands.add_parser("compare")
    compare.add_argument("source", type=Path)
    compare.add_argument("redraw", type=Path)
    compare.add_argument("--source-mask", type=Path)
    compare.add_argument("--redraw-mask", type=Path)
    compare.add_argument("--panel-size", type=int, default=600)
    for command in (measure,compare):
        command.add_argument("--threshold", type=int, default=24)
        command.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()
    if not 1 <= args.threshold <= 255:
        parser.error("--threshold must be between 1 and 255")
    args.out_dir.mkdir(parents=True, exist_ok=True)
    source = read_photo(args.source)
    if args.command == "measure":
        if not 2 <= args.grid <= 50:
            parser.error("--grid must be between 2 and 50")
        regions = json.loads(args.regions.read_text(encoding="utf-8")) if args.regions else {}
        preview, report = grid_preview(source,regions,args.mask,args.threshold,args.grid)
        preview.save(args.out_dir/"grid.png")
        report_path = args.out_dir/"measurements.json"
    else:
        if args.panel_size < 64:
            parser.error("--panel-size must be at least 64")
        preview, overlay, report = comparison(source,read_photo(args.redraw),args.source_mask,
                                             args.redraw_mask,args.threshold,args.panel_size)
        preview.save(args.out_dir/"comparison.png")
        if overlay is not None:
            overlay.save(args.out_dir/"silhouette.png")
        else:
            (args.out_dir/"silhouette.png").unlink(missing_ok=True)
        report_path = args.out_dir/"comparison.json"
    report_path.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(report_path)


if __name__ == "__main__":
    main()
