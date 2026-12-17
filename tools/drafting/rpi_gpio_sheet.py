"""The 40-pin header and what surrounds it, on five Raspberry Pis at once.

``RPI-GPIO``.  Where ``RPI-ALL`` superimposes the three Model B sized Pis on
the outline they share, this superimposes five models -- the 3B+, 4B, 5,
Zero W and Zero 2 W -- on the one thing all five share, the 40-pin header,
and is drawn from its pin 1: X along the header from pin 1's column, Y from
pin 1's row towards the board edge.  Lined up there, the Zeros' 65 x 30
outline is the upper strip of the Model B's 85 x 56: the same upper edge,
the same MT3 and MT4, the same header, and a lower edge 26 mm nearer.

Its reader is designing a board that sits on the header -- a HAT, a pHAT,
an adapter like the direct Raspmod -- and needs, from the one datum that
board is built on: where the holes and edges are, and every part near the
header that the board has to clear, with its height.  The tables are the
deliverable; the view shows them.  A main view at 1:1 with every model on
it, and a 2:1 detail of the pin-40 end, where the PoE, fan and UART
connectors, the USB and Ethernet stacks and the Zeros' camera connector
crowd round MT4.

Line types as ``RPI-ALL``: continuous for what is shared, one broken type
per model for what is not, and the two Zeros share a type because they
share every part here but the SoC, which ``raspberry_pi/gpio_clearance.py``
checks before they are drawn once.  What the heights rest on is that
module's business too; this one draws and tabulates it.
"""

from __future__ import annotations

import math

from raspberry_pi import gpio_clearance as gc
from raspberry_pi.boards import BOARDS
from tools.layout import drawing_name, slug
from tools.schema import Hole, moved

from . import board_sheet as bs
from . import dims, style
from .board_sheet import (BALLOON_R, HARD, Obstacles, _Ballooned,
                          note_blocks, place_legend_and_notes)
from .canvas import Canvas
from .rpi_compare_sheet import MODEL_LINE as MODEL_B_LINE
from .sheet import Rect, Sheet, TitleBlock
from .view import View

STEM = "rpi-gpio-clearance"
TITLE = "Raspberry Pi 40-pin header: clearance on five models"
SUBTITLE = ("Pi 3B+, 4B, 5, Zero W and Zero 2 W on pin 1: holes, edges and "
            "what a board on the header must clear")

#: The models' own sheets, as the title block and notes cite them.
MODEL_SHEETS = {m: drawing_name("raspberry-pi", slug(gc.BOARD_OF[m]))
                for m in gc.MODELS}

#: Line type per model.  The three Model Bs keep RPI-ALL's, so a reader of
#: both sheets meets the same dash for the same model; the Zeros get a
#: dash-dot, which is none of the three and none of the library's two chain
#: types either (those are 3.2/1.2/0.6 and 6.0/1.4/0.7, grey or black thin).
ZERO_LINE = ("#005f5f", "4.0,1.5,0.8,1.5")
MODEL_LINE = {"rpi3bplus": MODEL_B_LINE["rpi3b"], "rpi4b": MODEL_B_LINE["rpi4b"],
              "rpi5": MODEL_B_LINE["rpi5"],
              "rpizero_w": ZERO_LINE, "rpizero_2w": ZERO_LINE}
#: The models a legend row stands for, in order, and the one key each row
#: takes its line from.
LEGEND_MODELS = (("rpi3bplus", "Pi 3B+"), ("rpi4b", "Pi 4B"), ("rpi5", "Pi 5"),
                 ("rpizero_w", "Zero W and Zero 2 W"))

#: Where the main view and the detail stand on the sheet: the main view
#: takes the top of the left MAIN_W of the drawing area, the detail the
#: bottom of what is right of it.  Side by side rather than one above the
#: other, because the drawing area is 217 wide and the main view at 1:1
#: needs 91 of it, where stacked the two took the height the notes band
#: needed; and the detail low rather than high so that the stacks' balloons,
#: out past the Model B's right edge, have the top right to themselves.
MAIN_W = 139.0
DETAIL_H = 82.0
#: What the detail shows, in the pin-1 frame: MT4 and everything that
#: crowds round it, out to where the stacks begin, and down to the Zeros'
#: MT2 with its keep-out whole: a circle cut by the frame is not clipped,
#: it is left out, so the frame reaches past it.
DETAIL_BBOX = (45.0, -25.5, 78.0, 10.0)
DETAIL_SCALE = 2.0
#: The main view's frame in the pin-1 frame: every model's outline and the
#: stacks past the Model B's right edge.
MAIN_BBOX = (-10.0, -52.0, 81.0, 6.0)
#: Room round the main view: the Y chain on the left, the X chain above,
#: whose labels stagger into lanes where the stack faces crowd.
MAIN_LEFT, MAIN_TOP, MAIN_RIGHT, MAIN_BOTTOM = 40.0, 40.0, 8.0, 5.0
#: How far off the board edge each ordinate chain's line runs.
CHAIN_OFF = 10.0

SHARED_LINE = (style.C_LINE, None)


# --- the geometry, in the pin-1 frame ---------------------------------------

def _spec(model: str):
    """*model*'s board, moved so that its pin 1 is the origin."""
    px, py = gc.pin1(model)
    return moved(BOARDS[gc.BOARD_OF[model]], -px, -py)


def _box(model: str, box) -> tuple[float, float, float, float]:
    return gc.from_pin1(model, box)


def _clip(x0, y0, x1, y1, bbox):
    """A segment clipped to an axis-aligned box, or None."""
    bx0, by0, bx1, by1 = bbox
    t0, t1 = 0.0, 1.0
    dx, dy = x1 - x0, y1 - y0
    for p, q in ((-dx, x0 - bx0), (dx, bx1 - x0), (-dy, y0 - by0), (dy, by1 - y0)):
        if p == 0:
            if q < 0:
                return None
            continue
        r = q / p
        if p < 0:
            if r > t1:
                return None
            t0 = max(t0, r)
        else:
            if r < t0:
                return None
            t1 = min(t1, r)
    if t0 > t1:
        return None
    return (x0 + t0 * dx, y0 + t0 * dy, x0 + t1 * dx, y0 + t1 * dy)


def _rect(c: Canvas, view: View, box, colour: str, dash: str | None,
          bbox=None, weight: float = style.W_COMPONENT) -> None:
    """A part's box, or the part of it inside *bbox*, edge by edge.

    Clipped edge by edge rather than as a smaller rectangle, so a box cut
    by the detail's frame shows no edge where the frame is.
    """
    x0, y0, x1, y1 = box
    if bbox is None or (bbox[0] <= x0 and bbox[1] <= y0
                        and x1 <= bbox[2] and y1 <= bbox[3]):
        sx0, sy0 = view.pt(x0, y0)
        sx1, sy1 = view.pt(x1, y1)
        c.rect(min(sx0, sx1), min(sy0, sy1), abs(sx1 - sx0), abs(sy1 - sy0),
               weight=weight, colour=colour, dash=dash)
        return
    for seg in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)):
        cut = _clip(*seg, bbox)
        if cut is None:
            continue
        c.line(*view.pt(cut[0], cut[1]), *view.pt(cut[2], cut[3]),
               w=weight, colour=colour, dash=dash)


def _outline(c: Canvas, view: View, model: str, colour: str, dash: str | None,
             bbox=None) -> None:
    """A board's outline in the pin-1 frame, clipped to *bbox* if given.

    A corner arc is drawn whole or not at all: the detail's frame is chosen
    so that no arc straddles it.
    """
    for edge in _spec(model).outline.edges:
        if edge[0] == "line":
            _, x0, y0, x1, y1 = edge
            seg = (x0, y0, x1, y1) if bbox is None else _clip(x0, y0, x1, y1, bbox)
            if seg is None:
                continue
            c.line(*view.pt(seg[0], seg[1]), *view.pt(seg[2], seg[3]),
                   w=style.W_OUTLINE, colour=colour, dash=dash)
        else:
            _, x0, y0, x1, y1, r, large, ccw = edge
            if bbox is not None and not all(
                    bbox[0] <= x <= bbox[2] and bbox[1] <= y <= bbox[3]
                    for x, y in ((x0, y0), (x1, y1))):
                continue
            p1, p2 = view.pt(x0, y0), view.pt(x1, y1)
            c.arc(p1[0], p1[1], p2[0], p2[1], view.d(r), large=large,
                  sweep=ccw, w=style.W_OUTLINE, colour=colour)


def _hole(c: Canvas, view: View, x: float, y: float, dia: float,
          colour: str, dash: str | None, keepout: float | None) -> None:
    px, py = view.pt(x, y)
    if keepout:
        c.circle(px, py, view.d(keepout / 2), w=style.W_PHANTOM,
                 colour=style.C_PHANTOM, dash=style.D_PHANTOM)
    c.circle(px, py, view.d(dia / 2), w=style.W_OUTLINE, colour=colour,
             dash=dash, fill=style.C_FILL_HOLE)
    dims.centre_mark(c, px, py, view.d(dia / 2), colour=colour)


def _inside(box, bbox) -> bool:
    return box[0] < bbox[2] and box[2] > bbox[0] and box[1] < bbox[3] and box[3] > bbox[1]


def _within(box, bbox) -> bool:
    """Wholly inside: what a hole's circle has to be to be drawn on a
    clipped view, since a circle is drawn whole or not at all."""
    return (bbox[0] <= box[0] and box[2] <= bbox[2]
            and bbox[1] <= box[1] and box[3] <= bbox[3])


def _holes(model: str):
    """(hole, X, Y) of every hole on *model*, in the pin-1 frame."""
    return [(h, *gc.to_pin1(model, h.x, h.y)) for h in BOARDS[gc.BOARD_OF[model]].holes]


def _shared_holes() -> list[tuple[str, float, float]]:
    """MT3 and MT4, which every model has in the same place from pin 1."""
    out = {}
    for m in gc.MODELS:
        for h, x, y in _holes(model=m):
            if h.label in ("MT3", "MT4"):
                out.setdefault(h.label, set()).add((x, y))
    for label, places in out.items():
        if len(places) != 1:
            raise SystemExit(f"{STEM}: {label} is not at one place from pin 1 "
                             f"on every model: {sorted(places)}")
    return [(label, *next(iter(places))) for label, places in sorted(out.items())]


def _draw(c: Canvas, view: View, bbox=None) -> list[tuple]:
    """Everything on a view.  Returns the boxes drawn, in the pin-1 frame,
    with the model each belongs to, for the balloon placer's obstacles."""
    drawn: list[tuple] = []

    def part_box(model, box, colour, dash):
        if bbox is not None and not _inside(box, bbox):
            return
        _rect(c, view, box, colour, dash, bbox)
        drawn.append((model, box))

    # The parts first, the outlines over them, as RPI-ALL draws them.
    for p in gc.PARTS:
        models = p.models
        if set(models) == set(gc.ZEROS):
            part_box("zero", _box(models[0], p.box), *ZERO_LINE)
            continue
        for m in models:
            # A part the models put a few tenths apart is drawn as each
            # drawing has it, not as one union box three times over.
            box = p.per_model[m] if p.per_model else p.box
            part_box(m, _box(m, box), *MODEL_LINE[m])
    for m in gc.MODEL_BS:
        for f, _, _ in gc.stacks(m):
            part_box(m, _box(m, (f.x0, f.y0, f.x1, f.y1)), *MODEL_LINE[m])

    # The HAT envelope, in phantom, on the Model B's frame (every model's
    # is the same from pin 1, which hat_box is built to make true).
    hx0, hy0, hx1, hy1 = _box("rpi4b", gc.hat_box("rpi4b"))
    if bbox is None:
        sx0, sy0 = view.pt(hx0, hy0)
        sx1, sy1 = view.pt(hx1, hy1)
        c.rect(sx0, sy0, sx1 - sx0, sy1 - sy0, weight=style.W_PHANTOM,
               colour=style.C_PHANTOM, dash=style.D_PHANTOM,
               radius=view.d(BOARDS["rpi4b"].outline.corner_radius))
    else:
        _rect(c, view, (hx0, hy0, hx1, hy1), style.C_PHANTOM, style.D_PHANTOM,
              bbox, weight=style.W_PHANTOM)

    # Outlines: the Model B's in continuous line, the Zeros' in theirs.
    _outline(c, view, "rpi4b", *SHARED_LINE, bbox=bbox)
    _outline(c, view, "rpizero_2w", *ZERO_LINE, bbox=bbox)

    # Holes: MT3 and MT4 shared; MT1 and MT2 per outline; the Pi 5's AUX.
    for label, x, y in _shared_holes():
        if bbox is None or _within((x - 3.1, y - 3.1, x + 3.1, y + 3.1), bbox):
            _hole(c, view, x, y, BOARDS["rpi4b"].holes[0].dia, *SHARED_LINE, gc.HAT_KEEPOUT)
    for m, line in (("rpi4b", SHARED_LINE), ("rpizero_2w", ZERO_LINE)):
        for h, x, y in _holes(m):
            if h.label in ("MT1", "MT2"):
                if bbox is None or _within((x - 3.1, y - 3.1, x + 3.1, y + 3.1), bbox):
                    _hole(c, view, x, y, h.dia, *line, gc.HAT_KEEPOUT)
    for h, x, y in _holes("rpi5"):
        if h.kind == "aux" and (bbox is None or _within((x - 2, y - 2, x + 2, y + 2), bbox)):
            _hole(c, view, x, y, h.dia, *MODEL_LINE["rpi5"], None)

    # The header, pin by pin, pin 1 filled; shared by all five.
    f = next(f for f in _spec("rpi4b").features if f.key == "gpio40")
    _rect(c, view, (f.x0, f.y0, f.x1, f.y1), *SHARED_LINE, bbox)
    for x, y in f.pin_centres():
        if bbox is None or _inside((x - 0.5, y - 0.5, x + 0.5, y + 0.5), bbox):
            px, py = view.pt(x, y)
            c.circle(px, py, view.d(0.5), w=style.W_COMPONENT, colour=style.C_LINE,
                     fill="#ffffff")
    if bbox is None:
        px, py = view.pt(0.0, 0.0)
        c.circle(px, py, view.d(0.5), w=0.05, colour=style.C_LINE, fill=style.C_LINE)
    return drawn


# --- tables ------------------------------------------------------------------

def _f(v: float) -> str:
    return f"{v:.2f}"


def _edges(model: str) -> tuple[float, float, float, float]:
    return _spec(model).outline.extent()


def _header_rows() -> list[list[str]]:
    f = next(f for f in _spec("rpi4b").features if f.key == "gpio40")
    pins = f.pin_centres()
    p39 = max(x for x, y in pins if abs(y) < 0.01)
    p40 = max(y for x, y in pins)
    b, z = _edges("rpi4b"), _edges("rpizero_2w")
    mt = dict((label, (x, y)) for label, x, y in _shared_holes())
    low_b = {h.label: (x, y) for h, x, y in _holes("rpi4b") if h.label in ("MT1", "MT2")}
    low_z = {h.label: (x, y) for h, x, y in _holes("rpizero_2w") if h.label in ("MT1", "MT2")}
    aux = {h.label: (x, y) for h, x, y in _holes("rpi5") if h.kind == "aux"}
    hat = _box("rpi4b", gc.hat_box("rpi4b"))
    return [
        ["Pin 1, the datum", "0", "0", "inner row, SD card end"],
        ["Pin 39 / pin 40", _f(p39), f"0 / {_f(p40)}", f"tips Z {gc.HEADER_Z:g}"],
        ["Header body", f"{_f(f.x0)} to {_f(f.x1)}", f"{_f(f.y0)} to {_f(f.y1)}",
         f"{f.width:g} x {f.height:g}"],
        ["Upper / left edge", _f(b[0]), _f(b[3]), "all five"],
        ["MT3 / MT4", f"{_f(mt['MT3'][0])} / {_f(mt['MT4'][0])}", _f(mt["MT3"][1]),
         "all five"],
        ["Right / lower edge", f"{_f(b[2])} B, {_f(z[2])} Zero",
         f"{_f(b[1])} B, {_f(z[1])} Zero", ""],
        ["MT1 / MT2", f"{_f(low_b['MT1'][0])} / {_f(low_b['MT2'][0])}",
         f"{_f(low_b['MT1'][1])} B, {_f(low_z['MT1'][1])} Zero", ""],
        ["AUX1 / AUX2, Pi 5", f"{_f(aux['AUX1'][0])} / {_f(aux['AUX2'][0])}",
         f"{_f(aux['AUX1'][1])} / {_f(aux['AUX2'][1])}", "3.00 dia"],
        ["HAT envelope", f"{_f(hat[0])} to {_f(hat[2])}",
         f"{_f(hat[3])} to {_f(hat[1])}",
         f"{gc.HAT_WIDTH:g} x {gc.HAT_HEIGHT_SMT:g} SMT, {gc.HAT_HEIGHT:g} TH"],
    ]


def _ids() -> dict[str, str]:
    return {p.key: f"C{i}" for i, p in enumerate(gc.PARTS, 1)}


def _on(p: gc.Part) -> str:
    if set(p.models) == set(gc.ZEROS):
        return "Zeros"
    return ", ".join(gc.MODEL_NAME[m].removeprefix("Pi ") for m in p.models)


def _clearance_rows() -> list[list[str]]:
    ids = _ids()
    rows = []
    for p in gc.PARTS:
        x0, y0, x1, y1 = _box(p.models[0], p.box)
        z = f"{p.z:g}" + (f" / {p.plugged:g}" if p.plugged else "")
        rows.append([ids[p.key], p.label, _on(p), _f(x0), _f(x1), _f(y0), _f(y1),
                     z, p.basis[0]])
    return rows


# --- text ----------------------------------------------------------------------

def _past_hat() -> list[str]:
    """How far each part beyond the HAT's pin-40 end starts past it."""
    hat_end = _box("rpi4b", gc.hat_box("rpi4b"))[2]
    out = []
    ids = _ids()
    for p in gc.PARTS:
        x0 = _box(p.models[0], p.box)[0]
        if x0 > hat_end - 1.0 and p.key != "camera":
            out.append(f"{ids[p.key]} ({_on(p)}) {x0 - hat_end:+.2f}")
    return out


def _notes() -> list[str]:
    ids = _ids()
    cam = next(p for p in gc.PARTS if p.key == "camera")
    cam_end = _box(cam.models[0], cam.box)[2]
    hat_end = _box("rpi4b", gc.hat_box("rpi4b"))[2]
    poe = next(p for p in gc.PARTS if p.key == "poe")
    return [
        "Viewed from the component side. X runs along the header from pin "
        "1's column, Y from pin 1's row towards the upper edge; pin 1 is the "
        "inner row's pin at the SD card end, the square pad on the Pi 5 and "
        "Zero 2 W drawings. Pins on 2.54.",
        "Continuous line: what all five share against the upper edge (the "
        "edge, MT3, MT4, the header) and the three Model Bs' outline. Each "
        "model's parts are in its own type; the two Zeros agree to "
        f"{gc.ZERO_AGREE} mm on every part but the SoC and are one type.",
        "Z is above the board's upper face; a second figure is with the "
        "plug in. Z IS says how it is known: L, labelled on the model's own "
        "drawing; M, measured off the Pi 5 drawing's 1:1 side view (pin "
        f"tips {gc.PI5_PIN_TIPS:g}); A, assumed, no drawing giving one, and "
        "raspberry_pi/gpio_clearance.py says what each rests on. The Zero "
        "drawings give no heights.",
        f"Phantom: the HAT specification's {gc.HAT_WIDTH:g} x "
        f"{gc.HAT_HEIGHT_SMT:g} envelope ({gc.HAT_HEIGHT:g} through-hole) on "
        f"MT1 to MT4, and its {gc.HAT_KEEPOUT} land. Past its pin-40 end, X "
        f"{hat_end:.2f}: " + "; ".join(_past_hat())
        + f"; the Zeros' camera connector ends at {cam_end - hat_end:+.2f}.",
        f"{ids['poe']}, the PoE header, stands {poe.z:g} tall inside the "
        f"envelope on the 3B+ and 4B; the Pi 5 has it at {ids['poe5']}, by the "
        "Ethernet jack. The 3B has no PoE header and is otherwise the 3B+. "
        "The Zero drawings show the header unpopulated.",
        "Outlines under 3.2 on a side that the drawings give no height are "
        "not listed; the Zero W's pad pairs under pins 37 to 40 are flat.",
    ]


def _assumed() -> str:
    """Every assumed height, by table ID, so the note names them all and
    cannot drift from the table."""
    ids = _ids()
    out = []
    for p in gc.PARTS:
        if p.basis != gc.ASSUMED:
            continue
        z = f"{p.z:g}" + (f" ({p.plugged:g} plugged)" if p.plugged else "")
        out.append(f"{ids[p.key]} {z}")
    return ", ".join(out)


def _sources() -> list[str]:
    """The drawings, the side view, the specification, and where the
    per-part provenance is.  Fifteen parts' worth of it is a notes band on
    its own; it lives in gpio_clearance.py beside the figures it explains,
    and the two parts shared with the direct Raspmod's sheet are on
    ACC-FIT-DRMOD as well."""
    base = gc.DOC + "/"
    paths = ", ".join(gc.DRAWING[m].removeprefix(base) for m in gc.MODELS)
    return [
        f"Raspberry Pi Ltd, {base}: {paths}; the 3B+ Z labels are on the "
        ".pdf beside its .dxf",
        "Pi 5 drawing's side view, 1:1, measured: pin tips 8.57, USB stack "
        "15.80, Ethernet 13.89 above the PCB's upper face",
        f"{gc.HAT_SPEC_SOURCE.label}, {gc.HAT_SPEC_SOURCE.ref}: 65 x 56 or "
        "56.5, holes 2.75 +/-0.05 on 58 x 49, land 6.2 minimum",
        "Parts: raspberry_pi/gpio_clearance.py, box, Z and basis; the PoE "
        "header and fan connector as ACC-FIT-DRMOD, accessories/pi_under.py",
    ]


def _legend() -> list[tuple[object, str]]:
    entries: list[tuple[object, str]] = [
        ("outline", "All five: upper edge, MT3, MT4, header; "
                    "the Model Bs: outline, MT1, MT2"),
    ]
    for key, name in LEGEND_MODELS:
        colour, dash = MODEL_LINE[key]
        what = "outline, holes and parts" if key in gc.ZEROS else "parts and connectors"
        entries.append((("line", style.W_COMPONENT, colour, dash), f"{name}: {what}"))
    entries.append(("phantom", f"HAT envelope and {gc.HAT_KEEPOUT} hole land, "
                               "per the HAT specification"))
    entries.append((("balloons", style.W_THIN,
                     tuple(MODEL_LINE[k][0] for k, _ in LEGEND_MODELS),
                     tuple(MODEL_LINE[k][1] for k, _ in LEGEND_MODELS)),
                    "Balloon: CLEARANCE ID, a ring per model in its type"))
    entries.append(("dimension", "Ordinate dimension from pin 1, and leader"))
    return entries


# --- the sheet -------------------------------------------------------------------

def _chains(sheet: Sheet, view: View, c: Canvas, obstacles: Obstacles,
            edge_only: Obstacles, blockers) -> None:
    """The X chain above the upper edge and the Y chain left of the left
    edge, both from pin 1, and their labels held against the balloons."""
    b, z = _edges("rpi4b"), _edges("rpizero_2w")
    mt = dict((label, (x, y)) for label, x, y in _shared_holes())
    # The edges, the two shared holes and pin 39.  Not the stack faces,
    # three values within 4 mm that took three lanes each: they are in the
    # CLEARANCE table and in the note that measures them from the HAT's end.
    f = next(f for f in _spec("rpi4b").features if f.key == "gpio40")
    p39 = max(x for x, y in f.pin_centres() if abs(y) < 0.01)
    xs = [(b[0], b[3]), (mt["MT3"][0], mt["MT3"][1]), (p39, 0.0),
          (mt["MT4"][0], mt["MT4"][1]), (z[2], z[3]), (b[2], b[3])]
    values = [(view.x(x), _f(x), view.y(y)) for x, y in xs]
    base = view.y(b[3])
    line = base + CHAIN_OFF
    plan = dims.ordinate_plan(values, base, line, horizontal=True,
                              zero_pos=view.x(0.0), zero_from=view.y(0.0),
                              blockers=blockers)
    dims.ordinate_chain(c, values, base, line, horizontal=True,
                        zero_pos=view.x(0.0), zero_from=view.y(0.0),
                        blockers=blockers)
    for pos, label, start, end, box, reach in plan:
        obstacles.add_rect(*box, weight=HARD)
        edge_only.add_segment(pos, start, pos, end, weight=HARD)
    c.line(view.x(b[0]) - 2.0, line, view.x(max(x for x, _ in xs)) + 2.0, line,
           w=style.W_THIN, colour=style.C_DIM)

    low_b = next((x, y) for h, x, y in _holes("rpi4b") if h.label == "MT1")
    low_z = next((x, y) for h, x, y in _holes("rpizero_2w") if h.label == "MT1")
    # The edges and the lower holes.  Not MT3's 1.27, which with the datum
    # and the edge put three labels in 4.77 mm and the edge's in a third
    # lane against the sheet frame; the table has it.
    ys = [(b[3], b[0]), (z[1], z[0]), (low_z[1], low_z[0]),
          (low_b[1], low_b[0]), (b[1], b[0])]
    values = [(view.y(y), _f(y), view.x(x)) for y, x in ys]
    base = view.x(b[0])
    line = base - CHAIN_OFF
    plan = dims.ordinate_plan(values, base, line, horizontal=False,
                              zero_pos=view.y(0.0), zero_from=view.x(0.0),
                              blockers=blockers)
    dims.ordinate_chain(c, values, base, line, horizontal=False,
                        zero_pos=view.y(0.0), zero_from=view.x(0.0),
                        blockers=blockers)
    for pos, label, start, end, box, reach in plan:
        obstacles.add_rect(*box, weight=HARD)
        edge_only.add_segment(start, pos, end, pos, weight=HARD)
    c.line(line, view.y(b[1]) - 2.0, line, view.y(b[3]) + 2.0,
           w=style.W_THIN, colour=style.C_DIM)


#: Where every balloon goes, by part key: which view, the leader's dot and
#: the ring's centre, both in the pin-1 frame, and which way further rings
#: run.  Placed by hand, as RPI-ALL places its rows: the views are full of
#: overlapping parts, and a placer that may land anywhere clear sent four
#: leaders across the board to the far margin.  Each dot is checked to lie
#: inside its part before anything is drawn.  The main view's Zero parts
#: have a row of rings inside the Model B outline, below the Zero's lower
#: edge, where no model has anything; the wireless can and the SD slot go
#: out past the left edge, between it and the Y chain; the three stacks
#: share one leader, ring against ring, out past the right edge.
BALLOONS = {
    "poe": ("detail", (51.5, -3.5), (47.3, -4.6), (0.0, -1.0)),
    "fan": ("detail", None, (58.4, 7.0), (1.0, 0.0)),
    # Below the UART, not beside it: the Zeros' camera connector stands
    # between it and anything to its left, a leader's whole length tall.
    "uart": ("detail", None, (59.1, -15.5), (1.0, 0.0)),
    "camera": ("detail", (54.9, -15.0), (49.5, -16.5), (1.0, 0.0)),
    "wireless": ("main", (-0.5, -13.0), (-13.4, -30.0), (0.0, -1.0)),
    "sd": ("main", (-1.0, -8.3), (-13.4, -14.0), (1.0, 0.0)),
    "hdmi": ("main", None, (4.0, -32.0), (1.0, 0.0)),
    "soc_w": ("main", None, (17.0, -32.0), (1.0, 0.0)),
    "usb_otg": ("main", None, (32.0, -32.0), (1.0, 0.0)),
    "soc_2w": ("main", (40.0, -11.6), (40.0, -32.0), (1.0, 0.0)),
    "usb_power": ("main", None, (48.0, -32.0), (1.0, 0.0)),
    "poe5": ("main", None, (44.0, -41.7), (1.0, 0.0)),
}
#: The three stacks nearest the header, one leader to where all three
#: overlap and a ring for each, in model order.
STACK_KEYS = ("usb_a_1_rpi3bplus", "ethernet_rpi4b", "usb_a_1_rpi5")
STACK_RING = (88.0, -4.2)


def _balloon_items(view: View, detail: View, obstacles: Obstacles
                   ) -> list[_Ballooned]:
    ids = _ids()
    parts = {p.key: p for p in gc.PARTS}
    items = []

    def check_dot(key, dot, box):
        if not (box[0] + 0.3 <= dot[0] <= box[2] - 0.3
                and box[1] + 0.3 <= dot[1] <= box[3] - 0.3):
            raise SystemExit(f"{STEM}: the leader dot for {key} at {dot} is not "
                             f"inside its part {box}")

    for key, (where, dot, ring, row) in BALLOONS.items():
        p = parts[key]
        box = _box(p.models[0], p.box)
        v = detail if where == "detail" else view
        if dot is None:
            dot = ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2)
        check_dot(key, dot, box)
        models = ("rpizero_w",) if set(p.models) == set(gc.ZEROS) else p.models
        rings = [(ids[key], *MODEL_LINE[m]) for m in models]
        first, rest = rings[0], tuple(rings[1:])
        obstacles.add_rect(*v.pt(box[0], box[1]), *v.pt(box[2], box[3]), pad=0.8)
        items.append(_Ballooned(first[0], v.pt(*dot), (v.pt(*dot),),
                                own=len(obstacles.rects) - 1, colour=first[1],
                                dash=first[2], at=v.pt(*ring), also=rest, row=row,
                                leader_colour=SHARED_LINE[0]))

    boxes = [_box(parts[k].models[0], parts[k].box) for k in STACK_KEYS]
    common = (max(b[0] for b in boxes), max(b[1] for b in boxes),
              min(b[2] for b in boxes), min(b[3] for b in boxes))
    dot = ((common[0] + common[2]) / 2, (common[1] + common[3]) / 2)
    for k, b in zip(STACK_KEYS, boxes):
        check_dot(k, dot, b)
    rings = [(ids[k], *MODEL_LINE[parts[k].models[0]]) for k in STACK_KEYS]
    union = (min(b[0] for b in boxes), min(b[1] for b in boxes),
             max(b[2] for b in boxes), max(b[3] for b in boxes))
    obstacles.add_rect(*view.pt(union[0], union[1]), *view.pt(union[2], union[3]), pad=0.8)
    items.append(_Ballooned(rings[0][0], view.pt(*dot), (view.pt(*dot),),
                            own=len(obstacles.rects) - 1, colour=rings[0][1],
                            dash=rings[0][2], at=view.pt(*STACK_RING),
                            also=tuple(rings[1:]), leader_colour=SHARED_LINE[0]))
    missing = set(parts) - set(BALLOONS) - set(STACK_KEYS)
    if missing:
        raise SystemExit(f"{STEM}: no balloon placed for {sorted(missing)}")
    return items


def render_rpi_gpio(*, drawing_no: str, version: str,
                    sheet_size: str = "A3") -> Sheet:
    notes, src_lines = _notes(), _sources()
    main_h = ((MAIN_BBOX[3] - MAIN_BBOX[1]) + MAIN_TOP + MAIN_BOTTOM)
    band_h, band_cols = Sheet.plan_notes_band(
        sheet_size, note_blocks(notes, src_lines),
        max_height=style.SHEET_SIZES[sheet_size][1] - 2 * style.FRAME_MARGIN
        - main_h - 6.0)
    sheet = Sheet(sheet_size, TitleBlock(
        title=TITLE.upper(), subtitle=SUBTITLE, drawing_no=drawing_no, rev="A",
        version=version, drawn_by="generated", units="mm",
        material="-  not a made part",
        tolerance="reference only - the five models' own sheets govern",
    ), notes_band_height=band_h)
    sheet.draw_frame()
    c = sheet.canvas
    area = sheet.area

    main_rect = Rect(area.x, area.y1 - main_h, MAIN_W, main_h)
    view = View.fit(main_rect, MAIN_BBOX, margin=MAIN_LEFT, force_scale=1.0,
                    margin_top=MAIN_TOP, margin_bottom=MAIN_BOTTOM,
                    margin_right=MAIN_RIGHT)
    detail_rect = Rect(area.x + MAIN_W, area.y, area.w - MAIN_W, DETAIL_H)
    detail = View.fit(detail_rect, DETAIL_BBOX, margin=4.0,
                      force_scale=DETAIL_SCALE, margin_top=8.0,
                      margin_bottom=2.0, margin_right=4.0)
    sheet.title.scale = f"{view.scale_label}, detail {detail.scale_label}"

    # --- geometry -----------------------------------------------------------
    drawn = _draw(c, view)
    _draw(c, detail, DETAIL_BBOX)

    # The detail's frame on both views: on the main view a thin phantom box
    # saying what the detail is of, and round the detail itself.
    for v, label in ((view, "A"), (detail, f"DETAIL A ({detail.scale_label})")):
        x0, y0 = v.pt(DETAIL_BBOX[0], DETAIL_BBOX[1])
        x1, y1 = v.pt(DETAIL_BBOX[2], DETAIL_BBOX[3])
        c.rect(x0, y0, x1 - x0, y1 - y0, weight=style.W_THIN, colour=style.C_DIM,
               dash=style.D_CENTRE if v is view else None)
        c.text(x0, y1 + 1.2, label, size=style.T_LABEL, colour=style.C_DIM, bold=True)

    # --- annotation on the views -----------------------------------------------
    obstacles = Obstacles()
    edge_only = Obstacles()
    blockers = [(*view.pt(b[0], b[1]), *view.pt(b[2], b[3])) for _, b in drawn]
    _chains(sheet, view, c, obstacles, edge_only, blockers)
    for v in (view, detail):
        bbox = MAIN_BBOX if v is view else DETAIL_BBOX
        for m in ("rpi4b", "rpizero_2w"):
            x0, y0, x1, y1 = _edges(m)
            for seg in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)):
                cut = _clip(*seg, bbox)
                if cut:
                    edge_only.add_segment(*v.pt(cut[0], cut[1]), *v.pt(cut[2], cut[3]),
                                          weight=HARD)
        for label, x, y in _shared_holes():
            if _inside((x - 3.1, y - 3.1, x + 3.1, y + 3.1), bbox):
                obstacles.add_circle(*v.pt(x, y), v.d(gc.HAT_KEEPOUT / 2) + 1.0)
        x0, y0 = v.pt(DETAIL_BBOX[0], DETAIL_BBOX[1])
        x1, y1 = v.pt(DETAIL_BBOX[2], DETAIL_BBOX[3])
        for seg in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)):
            edge_only.add_segment(*seg, weight=HARD)
        obstacles.add_rect(x0, y1, x0 + 30.0, y1 + 4.0, weight=HARD)
    # The parts drawn on the main view but ballooned in the detail still
    # stand in the main view, where no balloon may land on them.
    for m, b in drawn:
        obstacles.add_rect(*view.pt(b[0], b[1]), *view.pt(b[2], b[3]), pad=0.8)
    # The header: a balloon on the pin field hides what the sheet is about.
    # Clipped to each view's frame: a view's transform is not, and the
    # detail's put the header's rectangle across the main view.
    f = next(f for f in _spec("rpi4b").features if f.key == "gpio40")
    for v, bbox in ((view, MAIN_BBOX), (detail, DETAIL_BBOX)):
        hx0, hy0 = max(f.x0, bbox[0]), max(f.y0, bbox[1])
        hx1, hy1 = min(f.x1, bbox[2]), min(f.y1, bbox[3])
        obstacles.add_rect(*v.pt(hx0, hy0), *v.pt(hx1, hy1), pad=1.0, weight=HARD)

    items = _balloon_items(view, detail, obstacles)
    bounds = sheet.area.inset(4.0)
    bs.place_balloons(items, obstacles, bounds, c, position_only=edge_only)

    # --- annotation column ------------------------------------------------------
    rows = _header_rows()
    title = "HEADER AND HOLES, from pin 1"
    block = sheet.column_block(sheet.table_height(title, len(rows)))
    sheet.table(block, title, ["", "X mm", "Y mm", ""], rows,
                ["start", "end", "end", "start"])

    rows = _clearance_rows()
    title = "CLEARANCE, from pin 1"
    block = sheet.column_block(sheet.table_height(title, len(rows)))
    sheet.table(block, title,
                ["ID", "PART", "ON", "X0", "X1", "Y0", "Y1", "Z", "Z IS"], rows,
                ["start", "start", "start", "end", "end", "end", "end", "end", "start"])

    place_legend_and_notes(sheet, _legend(), notes, src_lines, band_cols, STEM)
    sheet.draw_title_block()
    return sheet
