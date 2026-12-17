#!/usr/bin/env python3
"""Generate ``raspberry_pi/boards.py`` from Raspberry Pi Ltd drawings.

Sources, all from Raspberry Pi Ltd and downloaded into ``tmp/rpi``:

============  ==========================================================
Pi 3B, 3B+    layered DXF (BOARD_OUTLINE / PARTS_TOP / SILK_TOP / ...)
Pi 4B         layered DXF, and the only one whose DXF carries the holes
Pi 5          1:1 vector PDF plot on A4
Zero W        vector PDF, a reduced plot on A4 (scale recovered, 0.70),
              its text drawn as outlines; no DXF is published
Zero 2 W      1:1 vector PDF plot on a 110 x 100 mm page; no DXF
============  ==========================================================

Fetch them with ``tools/fetch_raspberry_pi.sh``.

Identification is human: the ``PARTS`` table gives, for each connector, roughly
where it sits and roughly how big it is.  The script then finds the one outline
in the source that matches and emits *its* exact numbers.  If a source ever
changes, the selector stops matching and the script fails, rather than quietly
emitting a wrong dimension.

Run: uv run --no-project --with ezdxf --with pdfplumber python \\
         raspberry_pi/extract.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import ezdxf
import pdfplumber

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from raspberry_pi.orangepi_pc import (  # noqa: E402
    FEATURE_NUMBERS as OPI_FEATURE_NUMBERS)
from tools.dump_rpi_pdf import (HOLE_INSET, MODEL_B_SPACING,  # noqa: E402
                                circles, find_origin, outlines, points_mm,
                                rectangles)
RPI = ROOT / "tmp" / "rpi"

DOC = "https://datasheets.raspberrypi.com"

# Every Model B sized Raspberry Pi shares this hole pattern, dimensioned on each
# model's own drawing: 3.5 mm in from the edges on a 58 x 49 mm rectangle.
# The Zeros keep the 3.5 inset and the 58 across on a 30 mm board, so theirs
# is 58 x 23; ``hole_centres`` turns either spacing into the four centres.
STANDARD_HOLES = [(3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)]
ZERO_SPACING = (58.0, 23.0)


def hole_centres(spacing: tuple[float, float]) -> list[tuple[float, float]]:
    """The four mounting hole centres for a pattern *spacing* across and up,
    its lower-left hole HOLE_INSET in from the left and bottom edges."""
    across, up = spacing
    return [(HOLE_INSET, HOLE_INSET), (HOLE_INSET + across, HOLE_INSET),
            (HOLE_INSET, HOLE_INSET + up), (HOLE_INSET + across, HOLE_INSET + up)]


assert hole_centres(MODEL_B_SPACING) == STANDARD_HOLES

# Hole diameter and keep-out provenance differs per model and must not be
# blurred together, because only some of it is actually published:
#
#   Pi 3B    the drawing carries the note "4x M2.5 MOUNTING HOLES DRILLED TO
#            2.75 +/- 0.05mm".  No keep-out is given.
#   Pi 3B+   no hole note and no keep-out on its drawing.  Same outline, same
#            hole pattern, and a byte-identical BOARD_OUTLINE and hole geometry
#            in its DXF, so the Pi 3B figure is carried over and said to be.
#   Pi 4B    the DXF carries the holes on layer 0: 2.70 hole, 6.00 keep-out.
#   Pi 5     the drawing dimensions the hole as "o2.7"; the keep-out circle is
#            drawn and measures 5.80.
#   Zero W   the drawing's note reads "CORNER RADIUS 3mm, all holes M2.5"
#            (drawn as outlines, so read by eye off the plot, not extracted)
#            and gives no diameter; the hole and keep-out circles are read
#            off the plot, which is reduced, by ``pdf_holes``.
#   Zero 2 W no note; the hole and keep-out circles are read off its 1:1
#            plot by ``pdf_holes``.
#
# The Raspberry Pi HAT mechanical specification separately requires a 6.2 mm
# keep-out around each mounting hole on a board fitted to a Pi.  That is the
# figure to design a plate to, and it is quoted in the notes rather than being
# passed off as a dimension from the Pi's own drawing.
#: Said on every model, whatever that model's own drawing gives, so one plate
#: can be designed for all of them.
KEEPOUT_DESIGN_NOTE = (
    "Design keep-outs to 6.2 mm diameter around every mounting hole, per the "
    "Raspberry Pi HAT specification; KEEPOUT gives what this model's own "
    "drawing shows."
)

#: The number each feature carries, on every Raspberry Pi sheet.  Numbered
#: in table order instead, a reader comparing two sheets had to check the
#: schedule to see that balloon 2 meant the same connector on both.  A model
#: that lacks one of these simply skips it; the rest keep their places
#: relative to each other.
#:
#: 1 to 5 are the Model B schedule.  The Zeros carry a micro-USB OTG port, a
#: microSD slot and a camera connector that no Model B sheet draws, and the
#: Orange Pi PC's hand-curated sheet (orangepi_pc.py) already numbers its
#: own parts 6 to 11, two of which are these same parts: its 8 is the
#: micro-USB OTG and its 9 the microSD socket, so the Zeros take those two
#: numbers with the same meaning, and the camera connector takes 12, the
#: first number past the Orange Pi's.  ``main`` checks the two modules
#: against each other, so a number cannot come to mean two parts.
FEATURE_NUMBER = {
    "gpio40": 1, "usb_power": 2, "ethernet": 3, "usb_a_1": 4, "usb_a_2": 5,
    "usb_otg": 8, "sd": 9, "camera": 12,
}

#: What each number means, for the rows a board carries for parts it does not
#: have.  Generic, because the same number is a micro-USB power input on one
#: model and a USB-C one on another.
FEATURE_NAMES = {
    "gpio40": "40-pin GPIO header",
    "usb_power": "Power input connector",
    "ethernet": "Ethernet RJ45",
    "usb_a_1": "USB type A, upper pair",
    "usb_a_2": "USB type A, lower pair",
    "usb_otg": "Micro-USB OTG",
    "sd": "MicroSD socket",
    "camera": "Camera connector, CSI-2 FPC",
}

#: Which numbers each kind of sheet schedules: a Model B sheet lists 1 to 5
#: and a Zero sheet those it shares plus its own three.  Two schedules
#: rather than one, because a schedule row for a number a board lacks reads
#: "not on this board", and a Model B does carry a camera connector and an
#: SD slot: it is this family's choice not to draw them.
MODEL_B_SCHEDULE = ["gpio40", "usb_power", "ethernet", "usb_a_1", "usb_a_2"]
ZERO_SCHEDULE = ["gpio40", "usb_power", "usb_otg", "sd", "camera"]

#: Features whose position is fixed by the Raspberry Pi HAT specification and
#: so must be the same on every model.  Each model's own drawing is still read
#: and the readings compared; agreeing within SHARED_TOL they are snapped to
#: one value, and outside it the extraction stops.  The two DXF sources agree
#: exactly; the Pi 5's vector PDF reads a few hundredths out, which is plot
#: noise and not a different board.
#:
#: Compared against the upper edge, not in board Y: the specification puts
#: the header 3.5 mm in from that edge, and a Zero is 30 mm tall where a
#: Model B is 56, so in board Y the two could never agree.  Snapped, each
#: model's box is put back into its own frame from the same edge.
SHARED_FEATURES = {"gpio40": "fixed by the Raspberry Pi HAT specification"}
SHARED_TOL = 0.10

MODELS = [
    dict(
        key="rpi3b", title="Raspberry Pi 3 Model B and B+",
        subtitle="85 x 56 mm, both models",
        kind="dxf", file="raspberry-pi-3-b-mechanical-drawing.dxf",
        # One sheet for two models.  Not asserted: the 3B+ drawing is read
        # separately and its outline, holes and every feature position are
        # required to match, so the sheet only covers both while they agree.
        also=[("Raspberry Pi 3 Model B+",
               "raspberry-pi-3-b-plus-mechanical-drawing.dxf",
               f"{DOC}/rpi3/raspberry-pi-3-b-plus-mechanical-drawing.dxf")],
        width=85.0, height=56.0, corner_radius=3.0,
        hole_dia=2.75, hole_keepout=None, hole_tol=0.05,
        hole_note="Drawing note on the Model B drawing, quoted: 4x M2.5 "
                  "MOUNTING HOLES DRILLED TO 2.75 +/- 0.05mm. The B+ drawing "
                  "gives no hole size, but its geometry is identical.",
        hole_source=f"{DOC}/rpi3/raspberry-pi-3-b-mechanical-drawing.pdf",
        drawing=f"{DOC}/rpi3/raspberry-pi-3-b-mechanical-drawing.dxf",
        parts=[
            ("gpio40", "40-pin GPIO header", "header", (32.5, 52.5), (50.8, 5.0)),
            ("ethernet", "Ethernet RJ45", "ethernet", (76.3, 10.25), (21.35, 15.51)),
            ("usb_a_1", "USB 2.0 type A (upper pair)", "usb_a", (78.15, 46.61), (17.7, 13.92)),
            ("usb_a_2", "USB 2.0 type A (lower pair)", "usb_a", (78.15, 28.61), (17.7, 13.92)),
            ("usb_power", "micro-USB power input", "usb_power", (10.6, 2.05), (7.5, 5.31)),
        ],
    ),
    dict(
        key="rpi4b", title="Raspberry Pi 4 Model B", subtitle="85 x 56 mm",
        kind="dxf", file="raspberry-pi-4-mechanical-drawing.dxf",
        width=85.0, height=56.0, corner_radius=3.0,
        hole_dia=2.70, hole_keepout=6.00, hole_tol=None,
        hole_note="Read from the DXF: hole and keep-out circles on layer 0.", holes_from_source=True,
        hole_source=f"{DOC}/rpi4/raspberry-pi-4-mechanical-drawing.dxf",
        drawing=f"{DOC}/rpi4/raspberry-pi-4-mechanical-drawing.dxf",
        parts=[
            ("gpio40", "40-pin GPIO header", "header", (32.5, 52.5), (50.8, 5.0)),
            ("ethernet", "Ethernet RJ45", "ethernet", (77.3, 45.75), (21.35, 15.51)),
            ("usb_a_1", "USB 3.0 type A (upper pair)", "usb_a", (79.25, 27.34), (17.5, 13.82)),
            ("usb_a_2", "USB 2.0 type A (lower pair)", "usb_a", (79.15, 8.61), (17.7, 13.92)),
            ("usb_power", "USB-C power input", "usb_power", (11.2, 2.45), (8.65, 7.4)),
        ],
    ),
    dict(
        key="rpi5", title="Raspberry Pi 5", subtitle="85 x 56 mm",
        kind="pdf", file="raspberry-pi-5-mechanical-drawing.pdf",
        width=85.0, height=56.0, corner_radius=3.0,
        hole_dia=2.70, hole_keepout=5.80, hole_tol=None,
        hole_note="Hole diameter dimensioned on the drawing as \u00f82.7 mm; "
                  "the keep-out circle is drawn and measures 5.80 mm.",
        hole_source=f"{DOC}/rpi5/raspberry-pi-5-mechanical-drawing.pdf",
        drawing=f"{DOC}/rpi5/raspberry-pi-5-mechanical-drawing.pdf",
        # Snapped from the measured 3.482 / 61.480, which are within the
        # +/-0.02 mm noise the same extraction shows on the mounting holes
        # (3.500 / 61.497 / 52.501 against nominal 3.5 / 61.5 / 52.5).
        aux_holes=[(3.5, 9.497, 3.0), (61.5, 46.504, 3.0)],
        parts=[
            ("gpio40", "40-pin GPIO header", "header", (32.5, 52.5), (50.8, 5.0)),
            ("ethernet", "Ethernet RJ45", "ethernet", (77.3, 10.2), (21.24, 15.98)),
            ("usb_a_1", "USB 3.0 type A (upper pair)", "usb_a", (79.1, 47.0), (16.32, 12.31)),
            ("usb_a_2", "USB 3.0 type A (lower pair)", "usb_a", (79.1, 29.1), (16.32, 12.31)),
            ("usb_power", "USB-C power input", "usb_power", (11.2, 2.35), (6.72, 7.3)),
        ],
    ),
    # The Zeros: 65 x 30, the header along the upper edge as on a Model B,
    # the microSD slot in the left edge under pins 1 to 5, the camera
    # connector in the right edge, and on the lower edge the mini-HDMI and
    # two micro-USB.  Mini-HDMI is not drawn, as HDMI is not on any Pi sheet.
    # The camera connector is not a closed rectangle on either drawing (a
    # body outline open towards the edge, with its latch), so it is matched
    # against the connected-run boxes pdf_rects offers as a fallback.
    dict(
        key="rpizero_w", title="Raspberry Pi Zero W", subtitle="65 x 30 mm",
        kind="pdf", file="raspberry-pi-zero-w-mechanical-drawing.pdf",
        width=65.0, height=30.0, corner_radius=3.0, spacing=ZERO_SPACING,
        holes_from_pdf=True,
        hole_note="The drawing's note reads CORNER RADIUS 3mm, all holes "
                  "M2.5, and gives no diameter; DIA and KEEPOUT are the hole "
                  "and keep-out circles measured off the plot, which is "
                  "reduced (scale 0.70).",
        hole_source=f"{DOC}/rpizero/raspberry-pi-zero-w-mechanical-drawing.pdf",
        drawing=f"{DOC}/rpizero/raspberry-pi-zero-w-mechanical-drawing.pdf",
        parts=[
            ("gpio40", "40-pin GPIO header", "header", (32.5, 26.5), (50.8, 5.0)),
            ("usb_power", "micro-USB power input", "usb_power", (54.0, 2.04), (7.5, 5.3)),
            ("usb_otg", "micro-USB OTG data port", "connector", (41.4, 2.04), (7.5, 5.3)),
            ("sd", "microSD card slot", "connector", (7.4, 16.9), (11.45, 12.0)),
            ("camera", "Camera connector, 22-way CSI-2 FPC", "connector", (63.3, 15.0), (3.4, 16.1)),
        ],
    ),
    dict(
        key="rpizero_2w", title="Raspberry Pi Zero 2 W", subtitle="65 x 30 mm",
        kind="pdf", file="raspberry-pi-zero-2-w-mechanical-drawing.pdf",
        width=65.0, height=30.0, corner_radius=3.0, spacing=ZERO_SPACING,
        holes_from_pdf=True,
        hole_note="The drawing gives no hole size; DIA and KEEPOUT are the "
                  "hole and keep-out circles measured off its 1:1 plot.",
        hole_source=f"{DOC}/rpizero2/raspberry-pi-zero-2-w-mechanical-drawing.pdf",
        drawing=f"{DOC}/rpizero2/raspberry-pi-zero-2-w-mechanical-drawing.pdf",
        parts=[
            ("gpio40", "40-pin GPIO header", "header", (32.5, 26.5), (50.8, 5.0)),
            ("usb_power", "micro-USB power input", "usb_power", (54.0, 2.04), (7.5, 5.3)),
            ("usb_otg", "micro-USB OTG data port", "connector", (41.4, 2.04), (7.5, 5.3)),
            ("sd", "microSD card slot", "connector", (7.4, 16.9), (11.45, 12.0)),
            ("camera", "Camera connector, 22-way CSI-2 FPC", "connector", (63.3, 15.0), (3.4, 16.1)),
        ],
    ),
]


#: How far a recovered plot scale may sit from 1.000 and still be a 1:1 plot.
#: The Pi 5's PDF measures 1.00002; a fit-to-page reduction measures 1.068.
SCALE_TOLERANCE = 0.002


def is_reduced(scale: float) -> bool:
    """Whether a source plot was reduced to fit its sheet.

    Read from the measurement rather than from a per-model flag.  A flag has
    to be remembered: set from the scale, a reduced source added later cannot
    be described as a true 1:1 plot by a sheet that never noticed.
    """
    return abs(scale - 1.0) > SCALE_TOLERANCE


def dxf_rects(path: Path):
    doc = ezdxf.readfile(str(path))
    msp = doc.modelspace()
    out = []
    for layer in ("PARTS_TOP",):
        for e in list(msp.query(f'LWPOLYLINE[layer=="{layer}"]')) + \
                 list(msp.query(f'POLYLINE[layer=="{layer}"]')):
            if e.dxftype() == "LWPOLYLINE":
                pts = [(p[0], p[1]) for p in e.get_points("xy")]
            else:
                pts = [(v.dxf.location.x, v.dxf.location.y) for v in e.vertices]
            if len(pts) < 3:
                continue
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            out.append((min(xs), min(ys), max(xs), max(ys)))
    return out


def dxf_holes(path: Path):
    doc = ezdxf.readfile(str(path))
    found = {}
    for e in doc.modelspace().query('CIRCLE[layer=="0"]'):
        c = e.dxf.center
        found.setdefault((round(c.x, 3), round(c.y, 3)), []).append(2 * e.dxf.radius)
    return {k: sorted(v) for k, v in found.items()}


def pdf_rects(path: Path, width: float, height: float,
              spacing: tuple[float, float] = MODEL_B_SPACING):
    """The closed rectangles on a PDF drawing, the bounding box of every
    connected run of its segments, and the plot scale, in board millimetres.

    The runs are for a part no rectangle closes: a connector drawn open
    towards the board edge, as the Zeros' camera connector is, has no
    rectangle, and the run is the only outline of it there is.  They are
    kept apart from the rectangles rather than pooled with them, because
    ``pick`` takes the tightest candidate and a run can be tighter than the
    rectangle it repeats by a few thousandths: pooled, the Pi 5's Ethernet
    jack moved 0.03 mm and three issued sheets with it.
    """
    page = pdfplumber.open(str(path)).pages[0]
    ox, oy, scale = find_origin(page, spacing)
    segs = []
    for obj in page.lines + page.curves:
        pts = points_mm(page, obj)
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            p0 = ((ax - ox) * scale, (ay - oy) * scale)
            p1 = ((bx - ox) * scale, (by - oy) * scale)
            if all(-12 < p[0] < width + 12 and -12 < p[1] < height + 12
                   for p in (p0, p1)):
                segs.append((p0[0], p0[1], p1[0], p1[1]))
    return rectangles(segs), outlines(segs), scale


def pdf_holes(path: Path, spacing: tuple[float, float]):
    """The hole and keep-out circle at each mounting hole centre of a PDF
    drawing, as ``dxf_holes`` reads them off a DXF's layer 0.

    Keyed by the nominal centre, since a plot puts a circle a few hundredths
    off it.  The smallest circle within a millimetre of the centre is the
    hole and the largest the keep-out, and a centre with fewer than two
    stops the run: a drawing with one circle at a hole does not say which
    of the two it drew.
    """
    page = pdfplumber.open(str(path)).pages[0]
    ox, oy, scale = find_origin(page, spacing)
    found = []
    for cx, cy, dia in circles(page):
        found.append(((cx - ox) * scale, (cy - oy) * scale, dia * scale))
    out = {}
    for x, y in hole_centres(spacing):
        dias = sorted(d for cx, cy, d in found
                      if abs(cx - x) < 1.0 and abs(cy - y) < 1.0)
        if len(dias) < 2:
            raise SystemExit(f"{path.name}: {len(dias)} circle(s) at the "
                             f"mounting hole ({x}, {y}); expected a hole and "
                             "a keep-out")
        out[(x, y)] = dias
    return out


def pick(rects, key, centre, size, tol_pos=2.5, tol_size=1.2, fallback=()):
    """Choose the outline matching a selector, and complain if it is ambiguous.

    *fallback* is a second pool, tried only when the first holds nothing:
    the connected-run boxes of a PDF source, for a part its rectangles do
    not close.

    Several near-identical candidates can survive the filter, because the
    rectangle recovery offers both the raw segments and collinear merges of
    them.  The tightest fit is taken, since a merge can only over-extend an
    edge, never under-extend it.  A disagreement wider than a fifth of a
    millimetre is printed, because that means the selector is not pinning down
    one feature.
    """
    cx, cy = centre
    w, h = size
    hits = [r for r in rects
            if abs((r[0] + r[2]) / 2 - cx) < tol_pos
            and abs((r[1] + r[3]) / 2 - cy) < tol_pos
            and abs((r[2] - r[0]) - w) < tol_size
            and abs((r[3] - r[1]) - h) < tol_size]
    if not hits and fallback:
        return pick(fallback, key, centre, size, tol_pos, tol_size)
    if not hits:
        raise SystemExit(f"{key}: no outline near {centre} sized {size}")
    hits.sort(key=lambda r: ((r[2] - r[0]) * (r[3] - r[1]),
                             abs((r[0] + r[2]) / 2 - cx)
                             + abs((r[1] + r[3]) / 2 - cy)))
    best = hits[0]
    spread = max(max(abs(a - b) for a, b in zip(best, r)) for r in hits)
    if spread > 0.2:
        print(f"    note: {key} matched {len(hits)} outlines spanning "
              f"{spread:.3f} mm; took the tightest")
    return tuple(round(v, 3) for v in best)


def extract(model: dict) -> dict:
    path = RPI / model["file"]
    if not path.exists():
        raise SystemExit(f"missing source {path}; run tools/fetch_raspberry_pi.sh")

    scale = 1.0
    runs = []
    spacing = model.get("spacing", MODEL_B_SPACING)
    if model["kind"] == "dxf":
        rects = dxf_rects(path)
    else:
        rects, runs, scale = pdf_rects(path, model["width"], model["height"],
                                       spacing)

    features = []
    for key, label, kind, centre, size in model["parts"]:
        # A reduced plot carries a few tenths of residual error, so the
        # matcher has to be looser on it than on a 1:1 source.
        tol_pos, tol_size = (3.5, 2.0) if is_reduced(scale) else (2.5, 1.2)
        x0, y0, x1, y1 = pick(rects, key, centre, size, tol_pos, tol_size,
                              fallback=runs)
        features.append(dict(key=key, label=label, kind=kind,
                             x0=x0, y0=y0, x1=x1, y1=y1))

    # One numbering across the whole family.  Unknown keys fail rather than
    # sorting to the front, so adding a connector is a decision about where it
    # belongs in the sequence and not an accident of table order.
    unknown = [f["key"] for f in features if f["key"] not in FEATURE_NUMBER]
    if unknown:
        raise SystemExit(
            f"{model['key']}: {', '.join(unknown)} not in FEATURE_NUMBER; "
            "decide where they belong in the schedule")
    features.sort(key=lambda f: FEATURE_NUMBER[f["key"]])
    for f in features:
        f["number"] = FEATURE_NUMBER[f["key"]]

    holes = []
    if model.get("holes_from_source"):
        for (x, y), dias in dxf_holes(path).items():
            holes.append(dict(x=x, y=y, dia=round(min(dias), 3),
                              keepout_dia=round(max(dias), 3), kind="mount"))
        if len(holes) != 4:
            raise SystemExit(f"{model['key']}: expected 4 holes, got {len(holes)}")
    elif model.get("holes_from_pdf"):
        # Measured, so two decimals: a plot's third is noise, and on a
        # reduced plot so is some of the second, which the sheet's note says.
        for (x, y), dias in pdf_holes(path, spacing).items():
            holes.append(dict(x=x, y=y, dia=round(min(dias), 2),
                              keepout_dia=round(max(dias), 2), kind="mount"))
    else:
        for x, y in hole_centres(spacing):
            holes.append(dict(x=x, y=y, dia=model["hole_dia"],
                              keepout_dia=model["hole_keepout"], kind="mount"))
    # One ordering for every model, bottom row first then left to right, so a
    # hole ID means the same thing on every sheet.  The Pi 4B's come out of its
    # DXF in a different order, which had MT2 and MT3 swapped against the rest.
    holes.sort(key=lambda h: (h["y"], h["x"]))
    for i, h in enumerate(holes, 1):
        h["label"] = f"MT{i}"
    for i, (x, y, d) in enumerate(model.get("aux_holes", []), 1):
        holes.append(dict(x=round(x, 3), y=round(y, 3), dia=d,
                          keepout_dia=None, kind="aux", label=f"AUX{i}"))

    return dict(model=model, features=features, holes=holes, scale=scale)


HEADER = '''"""Raspberry Pi mechanical data, from Raspberry Pi Ltd drawings.

GENERATED FILE -- do not edit by hand.
Regenerate with::

    uv run --no-project --with ezdxf --with pdfplumber python \\\\
        raspberry_pi/extract.py

Coordinates follow :mod:`tools.schema`: origin at the lower-left corner of the
board, X right, Y up, top view, millimetres.  This is the same way up as
Raspberry Pi Ltd draw their own plan views, with the 40-pin GPIO header along
the upper edge.

Note the Ethernet jack and the USB type A ports swap places between the Pi 3
and the Pi 4: on the Pi 3B/3B+ and on the Pi 5 the RJ45 sits in the lower right
corner with the USB ports above it, while on the Pi 4B the RJ45 is in the upper
right corner with the USB ports below.

The Zeros are 65 x 30 with the same header along the same upper edge and the
same 3.5 mm hole inset, so against that edge their upper two holes and the
header are where a Model B's are; their lower edge is 26 mm nearer.
"""

from __future__ import annotations

from tools.schema import BoardSpec, Feature, Hole, Outline, Source

BOARDS: dict[str, BoardSpec] = {}

#: Feature numbers are fixed across the family: a number means the same part on
#: every sheet.  A model that does not carry the part still gets a row, so a
#: gap in a schedule reads as "not on this board" rather than as an omission.
#: The Model B sheets schedule these:
FEATURE_NUMBERS = __NUMBERS__

#: And the Zero sheets these: the two they share with a Model B and their
#: own three, numbered as raspberry_pi/extract.py explains.
ZERO_FEATURE_NUMBERS = __ZERO_NUMBERS__

#: The Zeros, in the order their sheets are read.
ZERO_MODELS = __ZERO_MODELS__

'''


def render(rec: dict) -> str:
    m = rec["model"]

    def also_sources() -> str:
        return "".join(
            f'        Source(label="Mechanical drawing", ref={ref!r},\n'
            f'               note={f"Raspberry Pi Ltd, {name}"!r}),\n'
            for name, _, ref in m.get("also", ()))

    holes = ",\n".join(
        f"        Hole(x={h['x']}, y={h['y']}, dia={h['dia']}, "
        f"label={h['label']!r}, kind={h['kind']!r}, "
        f"keepout_dia={h['keepout_dia']}, tol={m.get('hole_tol')})"
        for h in rec["holes"])
    def pin_field(f) -> str:
        # The 40-pin header pin by pin: 2x20 on the 2.54 pitch filling its
        # 50.8 x 5.08 box, pin 1 the inner-row pin at the SD-card end --
        # the square pad on the Pi 5 drawing, and where the Orange Pi PC's
        # photographs put it too.
        if f["key"] != "gpio40":
            return ""
        return (f",\n                pins=(20, 2), "
                f"pin1=({round(f['x0'] + 1.27, 2)}, {round(f['y0'] + 1.27, 2)})")

    feats = ",\n".join(
        f"        Feature(key={f['key']!r}, label={f['label']!r}, kind={f['kind']!r},\n"
        f"                x0={f['x0']}, y0={f['y0']}, x1={f['x1']}, y1={f['y1']},\n"
        f"                number={f['number']}{pin_field(f)})"
        for f in rec["features"])

    # Only what the sheet cannot show.  Provenance is in SOURCES; the hole
    # schedule, the legend and the title block carry the rest.  Raspberry Pi
    # Ltd do not name their holes, so the IDs are this drawing's, and a
    # reader comparing two Pi sheets needs to know MT1 is the same hole on
    # both.
    notes = [repr("Hole IDs are assigned by this drawing and mean the same "
                  "hole on every Raspberry Pi sheet.")]
    for name, _, _ in m.get("also", ()):
        notes.append(repr(
            f"The {m['title'].split(' and ')[0]} and {name} drawings agree "
            "on every hole and connector position, so one sheet covers "
            "both."))
    for key in rec.get("shared_spreads", {}):
        label = next((f["label"] for f in rec["features"] if f["key"] == key),
                     key)
        note = (f"The {label} position is {SHARED_FEATURES[key]}, so it is "
                "the same on every Raspberry Pi sheet")
        if rec.get("odd_height"):
            note += (": against the upper edge and MT3 and MT4, which this "
                     f"{m['height']:g} mm tall board puts where a Model B "
                     "does; only the lower edge is nearer")
        notes.append(repr(note + "."))
    notes.append(repr(KEEPOUT_DESIGN_NOTE))
    # A hole tolerance in the schedule needs no note: the title block says
    # "hole dia per schedule" and the source quotes the drawing's figure.
    # Nor does a true 1:1 PDF source: it carries the general tolerance like
    # every DXF-derived sheet.  A reduced plot is different, because the
    # general tolerance would then overstate the sheet.
    if is_reduced(rec["scale"]):
        notes.append(repr(
            "The source drawing is a reduced plot; its scale was recovered "
            f"as {rec['scale']:.4f}. Treat every dimension on this sheet as "
            "+/-0.5, not the +/-0.20 the other models carry."))

    return f'''
BOARDS[{m["key"]!r}] = BoardSpec(
    key={m["key"]!r},
    title={m["title"]!r},
    subtitle={m["subtitle"]!r},
    family="raspberrypi",
    front_edge="top",
    outline=Outline(width={m["width"]}, height={m["height"]},
                    corner_radius={m["corner_radius"]}),
    holes=(
{holes},
    ),
    features=(
{feats},
    ),
    tolerance={m.get("tolerance", "")!r},
    sources=(
        Source(label="Mechanical drawing", ref={m["drawing"]!r},
               note="Raspberry Pi Ltd"),
{also_sources()}        Source(label="Mounting holes", ref={m["hole_source"]!r},
               note={m["hole_note"]!r}),
    ),
    notes=(
        {",\n        ".join(notes)},
    ),
)
'''


def cross_check(model: dict, rec: dict) -> None:
    """Re-read a second drawing and require identical geometry.

    A sheet that covers two models has to be able to say why.  Reading the
    other model's own drawing and comparing every number is the only thing
    that entitles it to; the alternative is a note asserting the two are the
    same, which is a claim rather than a check.
    """
    for name, filename, _ in model.get("also", ()):
        other = extract(dict(model, file=filename, also=()))
        # Only what is actually read out of the drawing is worth comparing.
        # The outline size is declared in the table above, so comparing it
        # would be comparing this file with itself.
        mine = sorted((h["x"], h["y"], h["dia"]) for h in rec["holes"])
        theirs = sorted((h["x"], h["y"], h["dia"]) for h in other["holes"])
        if mine != theirs:
            raise SystemExit(
                f"{model['key']}: {name} has a different hole pattern. "
                "It needs its own sheet.")
        mine = {f["key"]: (f["x0"], f["y0"], f["x1"], f["y1"])
                for f in rec["features"]}
        theirs = {f["key"]: (f["x0"], f["y0"], f["x1"], f["y1"])
                  for f in other["features"]}
        if mine != theirs:
            differ = sorted(k for k in set(mine) | set(theirs)
                            if mine.get(k) != theirs.get(k))
            raise SystemExit(
                f"{model['key']}: {name} differs at {', '.join(differ)}. "
                "It needs its own sheet.")


def snap_shared(records: list[dict]) -> dict[str, float]:
    """Give the HAT-specified features one position across every model.

    Returns the worst disagreement seen per feature, so the sheets can say how
    far the sources were apart before they were snapped rather than presenting
    a shared number as though every drawing had stated it.

    The boxes are compared as (x0, from the upper edge to y1, x1, from the
    upper edge to y0), which is the frame the specification fixes the header
    in, and the agreed box is put back into each model's own height.
    """
    spreads: dict[str, float] = {}
    for key in SHARED_FEATURES:
        boxes = {}
        for rec in records:
            h = rec["model"]["height"]
            for f in rec["features"]:
                if f["key"] == key:
                    boxes[rec["model"]["key"]] = (
                        float(f["x0"]), round(h - f["y1"], 3),
                        float(f["x1"]), round(h - f["y0"], 3))
        if len(boxes) < 2:
            continue
        # The value the most sources agree on, which is the DXF-derived one:
        # two independent DXFs give it exactly, each PDF a few hundredths
        # out.  The spread is the furthest any source sits from it, since
        # that is what each is snapped by: the Pi 5's plot reads 0.06 low
        # of it and the Zeros' 0.06 high, which pairwise would be 0.12 and
        # is not a disagreement about where the header is.
        ranked = sorted(set(boxes.values()), key=list(boxes.values()).count,
                        reverse=True)
        counts = [list(boxes.values()).count(v) for v in ranked]
        if len(counts) > 1 and counts[0] == counts[1]:
            raise SystemExit(
                f"{key} is {SHARED_FEATURES[key]} but no reading is the "
                f"most common: {counts[0]} sources each give {ranked[0]} and "
                f"{ranked[1]}. Check the sources before snapping them "
                "together.")
        common = ranked[0]
        spread = max(abs(a - b) for box in boxes.values()
                     for a, b in zip(box, common))
        if spread > SHARED_TOL:
            worst = ", ".join(f"{k} {v}" for k, v in sorted(boxes.items()))
            raise SystemExit(
                f"{key} is {SHARED_FEATURES[key]} but the drawings disagree "
                f"by {spread:.3f} mm, over the {SHARED_TOL} mm allowed: "
                f"{worst}. Check the sources before snapping them together.")
        for rec in records:
            h = rec["model"]["height"]
            for f in rec["features"]:
                if f["key"] == key:
                    f["x0"], f["y0"], f["x1"], f["y1"] = (
                        common[0], round(h - common[3], 3),
                        common[2], round(h - common[1], 3))
        spreads[key] = spread
    return spreads


def check_numbers_against_orangepi() -> None:
    """A number shared with the Orange Pi PC's schedule must mean the same
    part there, or a reader comparing the two sheets is misled by it."""
    for key, number in FEATURE_NUMBER.items():
        theirs = OPI_FEATURE_NUMBERS.get(number)
        if theirs is not None and theirs != FEATURE_NAMES[key]:
            raise SystemExit(
                f"feature number {number} is {FEATURE_NAMES[key]!r} here and "
                f"{theirs!r} in raspberry_pi/orangepi_pc.py; a number must "
                "mean one part across the family")


def schedule(keys: list[str]) -> str:
    return "{\n" + "".join(
        f"    {FEATURE_NUMBER[key]}: {FEATURE_NAMES[key]!r},\n"
        for key in keys) + "}"


def main() -> None:
    check_numbers_against_orangepi()
    records = []
    for model in MODELS:
        rec = extract(model)
        cross_check(model, rec)
        records.append(rec)
    spreads = snap_shared(records)
    # A model whose height is not the family's usual one gets its shared
    # note extended, to say against which edge the header is shared.
    heights = [rec["model"]["height"] for rec in records]
    usual = max(set(heights), key=heights.count)
    zeros = [rec["model"]["key"] for rec in records
             if rec["model"].get("spacing") == ZERO_SPACING]

    chunks = [HEADER.replace("__NUMBERS__", schedule(MODEL_B_SCHEDULE))
              .replace("__ZERO_NUMBERS__", schedule(ZERO_SCHEDULE))
              .replace("__ZERO_MODELS__", repr(zeros))]
    for rec in records:
        model = rec["model"]
        rec["shared_spreads"] = spreads
        rec["odd_height"] = model["height"] != usual
        chunks.append(render(rec))
        print(f"{model['key']:11s} {model['width']:5.1f} x {model['height']:4.1f} mm  "
              f"{len(rec['holes'])} holes  {len(rec['features'])} features  "
              f"scale={rec['scale']:.4f}")
    for key, spread in spreads.items():
        print(f"  {key}: snapped across {len(records)} models, "
              f"sources agreed to {spread:.3f} mm")
    out = ROOT / "raspberry_pi" / "boards.py"
    out.write_text("".join(chunks))
    print(f"wrote {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
