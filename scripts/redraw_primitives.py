"""Reusable geometry for the equipment-redraw scene format.

Coordinates are scene pixels. Each assembly is a named group of editable leaves.
"""

from math import cos, radians, sin


def named_group(name, *children):
    if not name.strip() or not children:
        raise ValueError("An equipment group requires a name and at least one child")
    return {"name": name, "children": list(children)}


def freeform(name, segments, *, fill=None, stroke=None, width=1, opacity=1):
    path = " ".join(
        " ".join([command, *(f"{value:.5f}".rstrip("0").rstrip(".") or "0"
                             for point in points for value in point)])
        for command, *points in segments
    )
    result = {"name": name, "d": path}
    if fill:
        result["fill"] = fill
        if opacity != 1:
            result["opacity"] = opacity
    if stroke:
        result.update(stroke=stroke, width=width)
    return result


def polygon(name, points, fill):
    return freeform(name, [("M", points[0]), *(("L", p) for p in points[1:]), ("Z",)], fill=fill)


def ellipse(name, box, fill):
    return {"name": name, "ellipse": list(box), "fill": fill}


def rounded_panel(name, box, radius, *, angle=0, fill, stroke=None, opacity=1):
    x, y, w, h = box
    r = min(max(radius, 0), w/2, h/2)
    right, bottom = x + w, y + h
    segments = [
        ("M", (x+r, y)), ("L", (right-r, y)), ("Q", (right,y), (right,y+r)),
        ("L", (right,bottom-r)), ("Q", (right,bottom), (right-r,bottom)),
        ("L", (x+r,bottom)), ("Q", (x,bottom), (x,bottom-r)),
        ("L", (x,y+r)), ("Q", (x,y), (x+r,y)), ("Z",),
    ]
    if angle:
        cx, cy = x+w/2, y+h/2
        c, s = cos(radians(angle)), sin(radians(angle))
        segments = [(command, *((cx+c*(px-cx)-s*(py-cy), cy+s*(px-cx)+c*(py-cy))
                                for px, py in points)) for command, *points in segments]
    return freeform(name, segments, fill=fill, stroke=stroke, opacity=opacity)


def box_3d(name, box, depth, colors, *, radius=0):
    x, y, w, h = box
    dx, dy = depth
    top, front, side = colors
    a, b, c, d = (x,y), (x+w,y), (x+w,y+h), (x,y+h)
    a2, b2, c2, d2 = [(px+dx,py+dy) for px,py in (a,b,c,d)]
    lid = polygon("Top" if dy <= 0 else "Bottom", (a,b,b2,a2) if dy <= 0 else (d,c,c2,d2), top)
    flank = polygon("Right side" if dx >= 0 else "Left side",
                    (b,b2,c2,c) if dx >= 0 else (a,a2,d2,d), side)
    return named_group(name, lid, flank, rounded_panel("Front", box, radius, fill=front))


def cylinder_3d(name, box, cap_height, colors):
    x, y, w, h = box
    if not 0 < cap_height <= h:
        raise ValueError("Cylinder cap height must be positive and no taller than the cylinder")
    cap, body, foot = colors
    r, b = x+w, y+h
    mid, low = y+cap_height/2, b-cap_height/2
    wall = freeform("Wall", [
        ("M", (x,mid)), ("L",(r,mid)), ("L",(r,low)),
        ("C",(r, b+cap_height/6),(x,b+cap_height/6),(x,low)), ("Z",),
    ], fill=body)
    return named_group(name, ellipse("Bottom", (x,b-cap_height,w,cap_height),foot),
                       wall, ellipse("Top", (x,y,w,cap_height),cap))


def control_panel(name, box, *controls, fill="#C7D9E2", radius=5):
    return named_group(name, rounded_panel("Fascia", box, radius, fill=fill), *controls)


def label(name, box, value, *, size=12, color="#334D59", font="Arial"):
    return {"name":name,"text":value,"box":list(box),"size":size,"fill":color,"font":font}


def screen(name, box, *, value=None, fill="#334D59", color="#F5AA94", size=12):
    parts = [rounded_panel("Display window", box, 3, fill=fill)]
    if value:
        x,y,w,h = box
        parts.append(label("Readout", (x+3,y+2,w-6,h-4), value, size=size, color=color))
    return named_group(name, *parts)


def button(name, x, y, diameter, *, fill, bezel="#54737F"):
    inset = diameter * 0.13
    return named_group(name, ellipse("Bezel", (x,y,diameter,diameter), bezel),
                       ellipse("Button cap", (x+inset,y+inset,diameter-2*inset,diameter-2*inset), fill))


def knob(name, x, y, diameter, *, fill="#6D8695"):
    assembly = button(name, x, y, diameter, fill=fill)
    assembly["children"][-1]["name"] = "Knob cap"
    assembly["children"].append(
        rounded_panel("Index mark", (x+diameter*.46,y+diameter*.24,diameter*.08,diameter*.24),
                      diameter*.04, fill="#ECF1F3"))
    return assembly


def tubing(name, route, *, color="#6D8695", width=3):
    return freeform(name, route, stroke=color, width=width)


def handle(name, route, *, color="#6D8695", width=5):
    mounts = [route[0][1], route[-1][-1]]
    return named_group(name, *(ellipse(f"Mount {i}", (x-width,y-width,2*width,2*width), color)
                               for i,(x,y) in enumerate(mounts,1)),
                       tubing("Grip", route, color=color, width=width))


def caster(name, x, y, diameter, *, tire="#586B76", hub="#A4B4BE", swivel="#CCD7DB"):
    d = diameter
    return named_group(name, ellipse("Wheel", (x,y+d*.35,d,d), tire),
                       ellipse("Hub", (x+d*.22,y+d*.58,d*.52,d*.52), hub),
                       rounded_panel("Swivel", (x+d*.42,y,d*1.06,d*1.13), d*.21, fill=swivel),
                       rounded_panel("Brake tab", (x+d*1.03,y+d*.55,d*.39,d*.19), d*.04, fill="#C57166"))


def glass(name, box, *, opacity=.28, fill="#CEDFE6", outline="#7897A6"):
    return rounded_panel(name, box, 6, fill=fill, stroke=outline, opacity=opacity)


def callout(name, route, text_box, value, *, color="#334D59", size=12, leader_width=1):
    x,y = route[0][1]
    return named_group(name, ellipse("Anchor", (x-1.8,y-1.8,3.6,3.6), color),
                       tubing("Leader",route,color=color,width=leader_width),
                       label("Label",text_box,value,color=color,size=size))
