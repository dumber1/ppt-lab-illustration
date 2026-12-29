"""Trace the visible exterior of the CC0 benchtop reactor example."""

import json
import sys
from pathlib import Path

EXAMPLE = Path(__file__).resolve().parent
ROOT = EXAMPLE.parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from redraw_primitives import (
    callout, cylinder_3d, ellipse, freeform, label, named_group, rounded_panel, tubing,
)
from render_equipment_redraw import build, draw_png, load_node


def surface(name, fill, *segments):
    outlines = {"Rounded front wall": 1.9, "Side face": 1.9,
                "Upper module front": 1.65, "Red outer sleeve": 1.25}
    width = outlines.get(name)
    return freeform(name, segments, fill=fill, stroke="#536367" if width else None,
                    width=width or 1)


def tube(name, color, width, *segments):
    return tubing(name, segments, color=color, width=width)


def reactor_subject():
    navy, red, cream = "#394955", "#A9433C", "#DBE2DA"
    # Work from the photo's 500 x 667 coordinates. Rear tubing is under the main hardware.
    rear = named_group("Rear tubing and drive lead",
        tube("Dark drive lead", navy, 4, ("M",(162,163)),
             ("C",(238,174),(257,265),(297,434))),
        tube("Red rear loop", red, 3, ("M",(157,257)),
             ("C",(197,205),(238,244),(249,315)), ("C",(261,347),(238,404),(231,473))),
        tube("Left pale hose", "#A8B9B6", 4, ("M",(144,274)),
             ("C",(104,246),(76,323),(88,385)), ("C",(92,426),(111,460),(123,475))),
        tube("Low red hose", "#BB564E", 6, ("M",(225,451)),
             ("C",(228,478),(282,492),(308,463))),
        tube("Lower red loop", red, 6, ("M",(224,471)),
             ("C",(227,514),(279,516),(309,487))),
        tube("Lower dark loop", navy, 4, ("M",(196,477)),
             ("C",(236,523),(300,516),(307,495))))
    tray = named_group("Catch tray",
        surface("Rim and rear corner","#D9DFDC",("M",(84,410)),
                ("Q",(92,391),(112,395)),("L",(203,414)),("Q",(228,424),(231,444)),
                ("L",(247,514)),("Q",(249,530),(232,538)),("L",(82,567)),
                ("Q",(66,570),(65,551)),("L",(67,533)),("Z",)),
        surface("Tray interior","#A2AAA5",("M",(92,416)),("L",(197,427)),
                ("Q",(216,432),(222,449)),("L",(234,507)),("L",(80,539)),
                ("L",(84,434)),("Q",(85,422),(92,416)),("Z",)),
        surface("Rounded front wall","#C7D1D0",("M",(68,540)),("Q",(71,546),(86,546)),
                ("L",(241,514)),("L",(242,544)),("Q",(242,551),(230,554)),
                ("L",(88,580)),("Q",(74,583),(71,570)),("Z",)),
        surface("Rim highlight","#EDF0EA",("M",(71,532)),("L",(81,538)),
                ("L",(234,506)),("L",(246,511)),("Q",(246,520),(236,523)),
                ("L",(82,553)),("Q",(72,553),(68,547)),("Z",)))
    vessel = named_group("Cylindrical vessel and lid",
        cylinder_3d("Steel barrel",(110,343,106,160),28,("#DFE4DF","#B8C5C4","#768787")),
        surface("Red outer sleeve","#9C443A",("M",(117,409)),("C",(126,428),(191,435),(208,410)),
                ("L",(202,480)),("C",(197,506),(132,508),(121,487)),("Z",)),
        surface("Sleeve illuminated face","#B15C4C",("M",(121,417)),("Q",(147,436),(167,428)),
                ("L",(167,498)),("Q",(131,501),(123,484)),("Z",)),
        ellipse("Lid shadow",(104,334,117,30),"#77898A"),
        ellipse("Stainless lid",(107,332,111,25),"#CBD5D2"),
        ellipse("Inner lid",(117,335,92,16),"#AABAB9"))
    drive = named_group("Vertical drive and supports",
        rounded_panel("Left mounting strut",(119,249,13,98),4,fill="#A6B8B8"),
        rounded_panel("Right mounting strut",(177,257,15,88),4,fill="#879E9E"),
        cylinder_3d("Lower drive column",(141,264,34,87),10,("#CCD7D4","#889D9E","#6C8386")),
        cylinder_3d("Upper drive casing",(135,179,42,123),12,("#D5DFD9","#A5B6B6","#84999A")),
        rounded_panel("Drive highlight",(142,190,10,92),4,fill="#C6D2CF"),
        rounded_panel("Lead entry",(151,155,15,27),4,fill="#7A9091"))
    control = named_group("Controller stack",
        surface("Lower cabinet front","#AABBC1",("M",(277,270)),("L",(446,292)),
                ("Q",(468,293),(467,310)),("L",(459,505)),("Q",(458,524),(441,529)),
                ("L",(345,547)),("Q",(330,549),(319,537)),("L",(273,495)),
                ("L",(267,296)),("Q",(268,277),(277,270)),("Z",)),
        surface("Side face","#C5D0D1",("M",(333,319)),("L",(451,293)),
                ("Q",(469,292),(467,310)),("L",(459,505)),("Q",(459,522),(443,529)),
                ("L",(349,547)),("Q",(331,552),(330,535)),("Z",)),
        surface("Front edge","#95A9AE",("M",(273,294)),("L",(331,318)),
                ("L",(330,538)),("L",(274,492)),("Z",)),
        surface("Top face","#E0E5E2",("M",(274,272)),("L",(402,261)),
                ("L",(453,292)),("L",(332,320)),("L",(270,298)),
                ("Q",(266,282),(274,272)),("Z",)),
        surface("Upper module side","#AFC0C2",("M",(370,236)),("L",(445,235)),
                ("Q",(453,237),(450,248)),("L",(447,292)),("Q",(444,307),(431,306)),
                ("L",(370,305)),("Z",)),
        surface("Upper module front","#CAD5D4",("M",(299,231)),("L",(365,233)),
                ("Q",(375,234),(374,245)),("L",(374,297)),("Q",(374,308),(363,307)),
                ("L",(302,294)),("Q",(288,292),(289,279)),("L",(291,243)),
                ("Q",(292,232),(299,231)),("Z",)),
        rounded_panel("Observed face fitting",(310,257,27,20),3,fill="#B8C7C5"),
        *[rounded_panel(f"Socket {i+1}",(x,y,w,h),min(w,h)*.22,fill="#E2E7E2",stroke="#8C9C9D")
          for i,(x,y,w,h) in enumerate(((411,341,39,35),(403,395,37,32),(399,451,39,37)))],
        named_group("Side ports",
          *[rounded_panel(f"Visible port {i+1}",(x,y,w,h),3,fill="#455665")
            for i,(x,y,w,h) in enumerate(((287,321,32,11),(283,341,30,11),(280,359,29,12),
                                           (278,378,27,11),(274,396,26,10))) ]))
    bottle = named_group("Visible side bottle",
        cylinder_3d("Bottle",(211,349,40,51),12,("#E9EEEB","#B8C9C8","#8DA5A6")),
        cylinder_3d("Red cap",(214,338,32,19),8,("#C36A5A","#A94840","#88382F")))
    foreground = named_group("Foreground curved tubing",
        tube("Pale loop towards lid",cream,4,("M",(180,279)),
             ("C",(196,288),(196,339),(188,362)),("C",(166,422),(200,492),(207,435)),
             ("C",(213,387),(209,365),(197,348))),
        tube("Long pale foreground tube","#E2E7DC",4,("M",(151,302)),
             ("C",(117,331),(126,392),(139,450)),("C",(145,485),(142,535),(175,486)),
             ("C",(191,462),(207,448),(246,447)),("C",(333,447),(362,455),(417,411))),
        tube("Upper ports lead",red,3,("M",(233,341)),
             ("C",(251,335),(257,352),(283,334))),
        tube("Middle ports lead",navy,3,("M",(247,397)),
             ("C",(261,383),(266,383),(284,382))),
        tube("Right pale cable","#DCE3DB",3,("M",(430,435)),
             ("C",(419,474),(421,522),(456,552))))
    return [tray,rear,vessel,drive,control,bottle,foreground]


def annotate(name, points, box):
    route = [("M", points[0]), *(("L", point) for point in points[1:])]
    return callout(name, route, box, name, size=21, leader_width=.95)


def reactor():
    return {
        "version": 1, "canvas": [635, 667],
        "shapes": [
            *reactor_subject(),
            named_group("Figure annotations",
                annotate("Drive housing", [(145,211),(146,144),(155,125)], (16,96,150,28)),
                annotate("Tubing", [(95,322),(81,310),(73,310)], (6,294,66,29)),
                annotate("Controller", [(424,252),(462,218),(488,218)], (494,203,135,28)),
                annotate("Side ports", [(300,367),(360,385),(487,385)], (494,370,130,29)),
                annotate("Vessel", [(190,442),(208,507),(272,569),(286,569)], (292,554,108,28)),
                annotate("Catch tray", [(118,559),(96,582),(90,586)], (6,592,120,29)),
                label("Figure title",(270,618,345,35),"Benchtop reactor",size=28)),
        ],
    }


if __name__ == "__main__":
    out = ROOT / "build" / "benchtop-reactor"
    out.mkdir(parents=True, exist_ok=True)
    path = out / "scene.json"
    path.write_text(json.dumps(reactor(), ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    for artifact in build(path, out):
        print(artifact)

    # Keep the silhouette check on the original photo canvas, free of annotation marks.
    draw_png((500, 667), [load_node(node) for node in reactor_subject()], out / "subject.png")
