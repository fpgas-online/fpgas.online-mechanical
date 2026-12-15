#!/usr/bin/env python3
"""Derive the Arty A7 Ethernet light pipe adapter and write ``adapter.py``.

The Arty A7's Ethernet LEDs face forwards, out of two windows in the front
face of its RJ45.  Looking down at the board you cannot see them at all.  This
part clips over the front of that jack and carries two catalogue light pipes
from those windows up to a face you can see from above, leaving the cable
opening and the latch alone.

Four drawings and one chain between them, read by machine except for the
figures Bel's drawing states in words: its text is drawn as outlines, so
those are typed, and the block of constants for them says which they are.

``tmp/src/arty_a7/arty_a7_sch.pdf``
    Digilent's schematic.  The Ethernet jack is J9 and its part number is
    printed beside it: Bel ``08B0-1X1T-36-F``.  Read here only to confirm that
    string is on the sheet, because everything below hangs off it.

``tmp/src/bel_magjack/dr-mag-08b0-1x1t-36-f.pdf``
    Bel's drawing of that jack.  Its front view is a vector drawing, so the
    LED windows, the plug aperture and the latch keyway can be measured off
    it once the plot scale is recovered -- per axis, from the two overall
    dimensions the drawing states, exactly as ``fpga/extract.py`` recovers the
    scale of Digilent's Arty plot.  Its side view gives 0.305 [7.75] from the
    front face back to the board-lock pegs, which is the link to the board.

``tmp/src/arty_a7/mechanical_drawing/Arty A7/Arty_A7_DXF.DXF``
    Digilent's drawing of the board.  The two 1.575 mm pads are the jack's
    board locks, and they put the jack's centre line and, through Bel's 7.75,
    its front face in board coordinates.  The DXF's peg spacing and Bel's
    0.635 [16.13] have to agree, or the two drawings are not of the same
    part; they agree to 0.03 mm.

``tmp/src/bivar/PLP2-XXX.pdf``
    Bivar's drawing of the light pipe the adapter carries, rev Y, whose text
    is real text.  Read for the pipe's diameters, its flange, the length of
    the part chosen, its recommended mounting hole and the panel thickness
    the press fit is designed for, which is what the bore is built from; each
    figure Bivar gives in inches and millimetres is checked to be one figure.

Run: uv run --no-project --with ezdxf --with pdfplumber \\
         python fpga/light_pipe/design.py
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from fpga.boards import BOARDS  # noqa: E402
from tools.dump_rpi_pdf import rectangles  # noqa: E402

SRC = ROOT / "tmp" / "src"
OUT = Path(__file__).resolve().parent / "adapter.py"

BEL_PDF = SRC / "bel_magjack" / "dr-mag-08b0-1x1t-36-f.pdf"
BIVAR_PDF = SRC / "bivar" / "PLP2-XXX.pdf"
ARTY_SCH = SRC / "arty_a7" / "arty_a7_sch.pdf"
ARTY_DXF = SRC / "arty_a7" / "mechanical_drawing" / "Arty A7" / "Arty_A7_DXF.DXF"

BEL_URL = ("https://www.belfuse.com/media/drawings/products/"
           "magjack%20ICMs/dr-mag-08b0-1x1t-36-f.pdf")
BIVAR_URL = "https://www.bivar.com/parts_content/Datasheets/PLP2-XXX.pdf"
ARTY_SCH_URL = ("https://digilent.com/reference/_media/reference/"
                "programmable-logic/arty-a7/arty_a7_sch.pdf")
ARTY_ZIP = ("https://digilent.com/reference/_media/reference/"
            "programmable-logic/arty-a7/arty_a7.zip")

#: The part number as Digilent's schematic prints it beside J9, and the same
#: number as Bel writes it.  Both are checked against the files.
JACK_PART = "08B0-1X1T-36-F"
JACK_DESIGNATOR = "J9"

# -- what Bel's drawing states in words --------------------------------------
#
# These are the numbers the drawing dimensions, in the [mm] reference figures
# it prints beside its inch dimensions, TYPED here from Bel's drawing
# dr-mag-08b0-1x1t-36-f.pdf, drawing 08B01X1T36-F, rev E: SHIELD_W, SHIELD_H,
# BODY_D, SPRING_PROUD, SPRING_PROUD_TOL, SPRING_TOP_LEN, WINDOW_PROUD,
# FACE_TO_PEG and the .XXX tolerance behind BEL_TOL from its page 3,
# MECHANICAL SPECIFICATION; PEG_SPACING_BEL and PEG_DIA_BEL from its page 4,
# RECOMMENDED PCB FOOTPRINT.  They cannot be read out of the file: every
# letter and digit on page 3 is drawn as outlines and pdfplumber finds no
# text on it at all, which read_jack checks, so that this stops being true
# loudly.  Everything else about the jack is measured off the drawn geometry.

SHIELD_W = 16.31            # 0.642, overall width of the shield
SHIELD_H = 13.49            # 0.531, overall height above the seating plane
BODY_D = 25.53              # 1.005, front face to the back of the body
SPRING_PROUD = 1.40         # 0.055 +/-0.020, EMI spring height above a face
SPRING_PROUD_TOL = 0.51
SPRING_TOP_LEN = 6.35       # 0.250, how far back the top springs run

#: 0.025: how far the LED windows stand proud of the front face.  Bel's side
#: view draws the front face over z 0.51..10.46 and 13.20..13.49 and, between
#: those, a block from -0.69 to -0.06 over z 10.63..13.20 -- the window band,
#: standing in front of the face rather than flush with it.  So the front of
#: this jack is two planes, and what the adapter's pipes have to clear is the
#: nearer one.
WINDOW_PROUD = 0.64
#: 0.305, front face to the board-lock pegs.  Both ends are in the side view's
#: vector geometry: the face line at x = 523.92 pt, which the 1.005 [25.53]
#: also starts from, and the peg's extension line 32.88 pt behind it, which is
#: 7.786 mm at the front view's own scale against a stated 7.75.  It does NOT
#: run to the frontmost point of the jack; the 0.025 [0.64] above dimensions
#: what is in front of that face.
FACE_TO_PEG = 7.75
PEG_SPACING_BEL = 16.13     # 0.635, between the two Ø1.57 peg holes
PEG_DIA_BEL = 1.57          # Ø0.062, 2 places

#: Digilent's plot bodies are good to about +/-0.3 mm, which fpga/extract.py
#: says on the Arty sheet.  The plot's rectangle for this jack does not agree
#: with Bel's drawing to anything like that -- see read_board -- so it is
#: recorded as a second opinion rather than used, and this is how far apart
#: the two have to be before the sheet says so.
PLOT_TOL = 0.3

#: Bel's title block: ``.XXX  +/-0.010`` inch on a three-decimal inch
#: dimension.  Every figure above is a three-decimal inch dimension, so this
#: is the tolerance on all of them.
BEL_TOL = round(0.010 * 25.4, 3)

# -- what Bivar's drawing states ---------------------------------------------
#
# Chosen, not read: the series and the length in it.  Every figure of that
# pipe is read off Bivar's drawing by read_pipe, whose text is real text.

PIPE_SERIES = "PLP2"
PIPE_PART = "PLP2-4MM"

# -- design decisions, as clearances ------------------------------------------
#
# The geometry below is derived from the jack and the pipe; these are the only
# numbers chosen rather than read.  Each is a clearance or a wall, and
# verify.py checks the finished part against every one of them.

APERTURE_CLEAR = 0.45   # cheek underside above the jack's plug aperture
#: Pipe tip to the LED window's own face, with that window standing as far
#: proud of the shield as Bel's tolerance allows.  The cheeks land on the
#: shield's face, so a window that stands further out eats this gap directly.
FACE_GAP = 0.30
WALL = 0.80             # material between a bore and the cheek's inner face
OUTER_WALL = 1.80       # and its outer face: the skirt's thickness lands here
#: Skirt inner face outside the shield at maximum material.  This and the
#: grip trade against each other one for one: the spring stands
#: SPRING_PROUD +/-SPRING_PROUD_TOL beyond the shield, so whatever is left
#: over is what deflects it at minimum material.  0.52 here left 0.11 mm of
#: deflection, which is no grip at all, and the grip is the only retention.
SKIRT_CLEAR = 0.30
#: And the deflection that leaves at minimum material, which is what the
#: spring has to give to hold the part on.  Not a free choice either: it is
#: whatever SKIRT_CLEAR does not take.
SPRING_GRIP = 0.30
SKIRT_T = 1.40          # skirt wall
ROOF_CLEAR = 0.86       # roof underside above the shield, at max material
ROOF_T = 1.90
SKIRT_DROP = 1.00       # skirt bottom below the side springs' lower end
DEPTH_BACK = 10.00      # how far the skirts and roof reach back over the jack
SLOT_CLEAR = 0.28       # around a top EMI spring in the roof's slot
POCKET_CLEAR = 0.05     # pocket walls outside the bore
POCKET_TOP = 0.15       # pocket ceiling above the LED window
PRESS_LEN = 2.00        # length of bore at the pipe's press-fit diameter
FACET_EDGE = 0.35       # flange rim to the nearest edge of its seat
#: The tolerance the sheet puts on a figure measured off Bel's front view.  A
#: choice, not a measurement: read_jack works out how far a reading can be
#: off -- the drawing's own error of scale, which is how far its two axes
#: disagree, over the widest thing read, plus the width of a drawn line --
#: and stops if that comes to more than this.
READ_TOL = 0.20

#: Where the pipe sits in the bore: the bore is exactly the pipe's body long,
#: so the flange seats on the facet when the tip is on the entry plane.
BORE_ANGLE = 45.0


def _fmt(v: float) -> str:
    return f"{v:.3f}".rstrip("0").rstrip(".")


# ---------------------------------------------------------------------------
# Digilent's schematic: which jack this is
# ---------------------------------------------------------------------------

def read_schematic() -> str:
    """Confirm the jack's part number is printed on the Ethernet sheet.

    The whole chain hangs off this one string, so it is read rather than
    remembered.  The schematic's text is searchable; the sheet that carries
    J9 is the one titled ETHERNET.
    """
    import pdfplumber

    with pdfplumber.open(str(ARTY_SCH)) as pdf:
        for n, page in enumerate(pdf.pages, 1):
            text = page.extract_text() or ""
            if "ETHERNET" not in text:
                continue
            flat = text.replace("\n", " ")
            if JACK_PART in flat and JACK_DESIGNATOR in flat:
                return (f"sheet {n} of {len(pdf.pages)} (ETHERNET): "
                        f"{JACK_DESIGNATOR} is {JACK_PART}")
    raise SystemExit(
        f"{ARTY_SCH}: no sheet carries both {JACK_DESIGNATOR} and "
        f"{JACK_PART}; the jack this adapter is built around is not the jack "
        "on this board")


# ---------------------------------------------------------------------------
# Bel's drawing: the jack's front face
# ---------------------------------------------------------------------------

#: Page of Bel's PDF carrying the mechanical specification.  The file has
#: four pages, numbered 2 to 5 in their own title blocks -- schematic, this
#: one, the recommended footprint and the suggested panel opening -- with a
#: disclaimer line the web wrapper puts at the foot of each.  This is the one
#: headed MECHANICAL SPECIFICATION.
BEL_MECH_PAGE = 1


def _segments(page) -> list[tuple[float, float, float, float]]:
    """Every straight segment on *page*, in points, Y up."""
    out = []
    for obj in page.lines:
        pts = obj["pts"]
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            out.append((ax, page.height - ay, bx, page.height - by))
    return out


def _runs(segs, horizontal: bool):
    """Total drawn length at each distinct line position, longest first."""
    totals: dict[float, float] = {}
    for x0, y0, x1, y1 in segs:
        if horizontal and abs(y1 - y0) < 0.05 and abs(x1 - x0) > 0.05:
            totals[round(y0, 2)] = totals.get(round(y0, 2), 0.0) + abs(x1 - x0)
        elif not horizontal and abs(x1 - x0) < 0.05 and abs(y1 - y0) > 0.05:
            totals[round(x0, 2)] = totals.get(round(x0, 2), 0.0) + abs(y1 - y0)
    return sorted(totals.items(), key=lambda kv: -kv[1])


class Face:
    """Bel's front view, in jack millimetres.

    Datum: the jack's centre plane for Y, the seating plane -- the bottom of
    the housing, which is the board's top surface -- for Z.
    """

    def __init__(self, page):
        segs = _segments(page)
        # The front view is the left-hand half of the sheet; the side view,
        # the top view and the notes are all to the right of it.
        view = [s for s in segs if max(s[0], s[2]) < 400 and
                min(s[1], s[3]) > 300]
        # The housing is the tallest pair of verticals and the longest pair of
        # horizontals in that view: nothing else on it is 16 mm long.
        vert = _runs(view, horizontal=False)
        horiz = _runs(view, horizontal=True)
        x_left, x_right = sorted(p for p, _ in vert[:2])
        y_top, y_bot = sorted((p for p, _ in horiz[:2]), reverse=True)
        self.sx = SHIELD_W / (x_right - x_left)
        self.sy = SHIELD_H / (y_top - y_bot)
        self.aniso = self.sx / self.sy
        if abs(self.aniso - 1.0) > 0.01:
            raise SystemExit(
                f"{BEL_PDF.name}: the front view's axes disagree by "
                f"{(self.aniso - 1) * 100:.2f} %, so it is not the housing "
                "that was found")
        self._cx = (x_left + x_right) / 2
        self._y0 = y_bot
        self.segs = view
        # The widest stroke in the view, in millimetres: where in its width
        # an edge is cannot be told, so a reading is good to no better.
        strokes = [o["linewidth"] for o in page.lines
                   if all(x < 400 and page.height - y > 300
                          for x, y in o["pts"])]
        self.stroke_mm = max(strokes) * max(self.sx, self.sy)
        self.rects = rectangles(
            [(self.y(s[0]), self.z(s[1]), self.y(s[2]), self.z(s[3]))
             for s in view])
        # A drawn line is rarely one segment: the front view's longest line,
        # the one the LED windows sit on, comes in eight pieces.  Collect
        # each line's whole extent before asking how long it is, or a search
        # for the longest line finds the longest piece.
        self.hlines = self._collect(horizontal=True)
        self.vlines = self._collect(horizontal=False)
        # Dimension lines reach far above the housing and would otherwise be
        # the longest verticals on the view.
        self.vlines = {k: v for k, v in self.vlines.items()
                       if v[0] < SHIELD_H + 3.0}

    def _collect(self, horizontal: bool) -> dict:
        """Each drawn line, as position -> (from, to, drawn length) in mm.

        Both are needed and they are not the same thing.  The extent is what
        an edge of the housing spans; the drawn length is how much of it is
        ink.  A line that appears as two short pieces at either end of the
        view -- the drawing has several -- spans twelve millimetres and draws
        three, and a search for "the line at least twelve long" has to
        reject it.
        """
        spans: dict[float, list[tuple[float, float]]] = {}
        for x0, y0, x1, y1 in self.segs:
            if horizontal:
                if abs(y1 - y0) > 0.05 or abs(x1 - x0) < 0.05:
                    continue
                pos, a, b = self.z(y0), self.y(x0), self.y(x1)
            else:
                if abs(x1 - x0) > 0.05 or abs(y1 - y0) < 0.05:
                    continue
                pos, a, b = self.y(x0), self.z(y0), self.z(y1)
            # 0.02 mm is a twelfth of the thinnest line on the drawing: two
            # pieces of one line land in one bucket, two different lines do
            # not.
            key = round(pos / 0.02) * 0.02
            spans.setdefault(key, []).append(tuple(sorted((a, b))))
        out = {}
        for key, pieces in spans.items():
            pieces.sort()
            drawn = 0.0
            lo, hi = pieces[0]
            for a, b in pieces[1:]:
                if a > hi:
                    drawn += hi - lo
                    lo, hi = a, b
                else:
                    hi = max(hi, b)
            drawn += hi - lo
            out[key] = (pieces[0][0], max(p[1] for p in pieces), drawn)
        return out

    # -- transforms, page points to jack millimetres ------------------------

    def y(self, px: float) -> float:
        return (px - self._cx) * self.sx

    def z(self, py: float) -> float:
        return (py - self._y0) * self.sy

    # -- features -----------------------------------------------------------

    def pick(self, what: str, centre, size, tol_pos=0.6, tol_size=0.5):
        """The drawn rectangle near *centre* and about *size*, in mm.

        Identification by hand, measurement by machine: the same bargain
        ``fpga/extract.py`` strikes with Digilent's plot.  A hint that finds
        nothing is an error rather than a guess.
        """
        cy, cz = centre
        w, h = size
        hits = [r for r in self.rects
                if abs((r[0] + r[2]) / 2 - cy) < tol_pos
                and abs((r[1] + r[3]) / 2 - cz) < tol_pos
                and abs((r[2] - r[0]) - w) < tol_size
                and abs((r[3] - r[1]) - h) < tol_size]
        if not hits:
            raise SystemExit(
                f"{BEL_PDF.name}: no rectangle near {centre} sized {size} "
                f"for the {what}")
        hits.sort(key=lambda r: -((r[2] - r[0]) * (r[3] - r[1])))
        return tuple(round(v, 3) for v in hits[0])

    def line_y(self, what: str, lo: float, hi: float, min_len: float,
               z_above: float | None = None, z_below: float | None = None,
               ends_above: float | None = None) -> float:
        """The outermost vertical line in |y| in [lo, hi], as a distance.

        Outermost, because every line this is asked for bounds an opening the
        adapter has to stay out of, and the wider reading of an opening is
        the safe one.
        """
        best = None
        for pos, (z0, z1, drawn) in self.vlines.items():
            if drawn < min_len:
                continue
            if z_above is not None and z0 < z_above:
                continue
            if z_below is not None and z1 > z_below:
                continue
            if ends_above is not None and z1 < ends_above:
                continue
            a = abs(pos)
            if lo <= a <= hi and (best is None or a > best):
                best = a
        if best is None:
            raise SystemExit(f"{BEL_PDF.name}: no vertical line for the {what}")
        return round(best, 3)

    def line_z(self, what: str, lo: float, hi: float, min_len: float) -> float:
        """The longest horizontal line with z in [lo, hi]."""
        best, best_len = None, 0.0
        for pos, (y0, y1, drawn) in self.hlines.items():
            if not lo <= pos <= hi:
                continue
            if drawn >= min_len and drawn > best_len:
                best, best_len = pos, drawn
        if best is None:
            raise SystemExit(f"{BEL_PDF.name}: no horizontal line for the {what}")
        return round(best, 3)

    def spring_z(self) -> tuple[float, float]:
        """Top and bottom of the side EMI springs.

        Only the pieces on the spring's own line, and only those between the
        seating plane and the top of the housing: the shield's ground tabs
        reach as far out at the bottom of the view, and a dimension's
        extension line runs up the same X as the spring.
        """
        zs = []
        for x0, y0, x1, y1 in self.segs:
            if abs(x1 - x0) > 0.05 or abs(y1 - y0) < 0.05:
                continue
            if abs(abs(self.y(x0)) - self.spring_y) > 0.15:
                continue
            z0, z1 = sorted((self.z(y0), self.z(y1)))
            if z0 < -0.2 or z1 > SHIELD_H:
                continue
            zs += [z0, z1]
        if not zs:
            raise SystemExit(f"{BEL_PDF.name}: the side EMI springs are not drawn")
        return round(min(zs), 3), round(max(zs), 3)


def read_jack() -> dict:
    import pdfplumber

    if not BEL_PDF.exists():
        raise SystemExit(f"missing {BEL_PDF}; run tools/fetch_fpga.sh")
    with pdfplumber.open(str(BEL_PDF)) as pdf:
        page = pdf.pages[BEL_MECH_PAGE]
        if page.chars:
            raise SystemExit(
                f"{BEL_PDF.name}: the mechanical page now carries "
                f"{len(page.chars)} characters of real text; read the STATED "
                "figures from it instead of typing them")
        face = Face(page)
    # How far a reading off this view can be wrong: the error of scale the
    # two axes' disagreement shows, over the widest thing on the view, and
    # half a line's width -- a reading is taken on the stroke's centre, and
    # the edge it stands for is somewhere within the stroke, so at most half
    # of it away.  READ_TOL is what the sheet allows; this is what it has to
    # cover.
    read_err = round(abs(face.aniso - 1.0) * max(SHIELD_W, SHIELD_H)
                     + face.stroke_mm / 2, 3)
    if read_err > READ_TOL:
        raise SystemExit(
            f"{BEL_PDF.name}: a reading off the front view can be {read_err} "
            f"mm out, more than the +/-{READ_TOL} the sheet allows")

    # The two LED windows: hatched squares in the top corners of the front
    # face.  Bel labels them on the drawing -- LED 2 bi-colour green/orange on
    # the left, LED 1 yellow on the right, looking into the jack.
    left = face.pick("left LED window", (-6.5, 11.9), (2.8, 2.6))
    right = face.pick("right LED window", (6.5, 11.9), (2.8, 2.6))
    if abs(abs(left[0]) - right[2]) > 0.2 or abs(abs(left[2]) - right[0]) > 0.2:
        raise SystemExit(
            "the two LED windows are not symmetric about the jack's centre: "
            f"{left} against {right}")
    # One window, as distances from the centre plane: the mean of the pair.
    win_y0 = round((abs(left[2]) + right[0]) / 2, 3)
    win_y1 = round((abs(left[0]) + right[2]) / 2, 3)
    win_z0 = round((left[1] + right[1]) / 2, 3)
    win_z1 = round((left[3] + right[3]) / 2, 3)

    # The plug aperture.  Its top edge is the longest line on the front face
    # after the housing's own: the LED windows sit on it.
    ap_z1 = face.line_z("plug aperture top", 9.5, 11.5, 12.0)
    ap_z0 = face.line_z("plug aperture bottom", 2.0, 5.0, 10.0)
    ap_y = face.line_y("plug aperture side", 5.5, 7.5, 0.6 * (ap_z1 - ap_z0))

    # The latch keyway, the slot above the aperture that the plug's latch
    # enters: the outermost line that starts at the aperture's top edge and
    # stops short of the top of the shield, which is what tells it from the
    # LED window's frame beside it and from the narrower slot above it.
    key_y = face.line_y("latch keyway side", 2.5, 4.5, 1.0,
                        ends_above=ap_z1 + 1.0, z_below=SHIELD_H - 0.5)
    # How far up that side of the keyway goes.  Above it the keyway carries
    # on as a narrower slot to the top of the shield, but it is the widest
    # part the adapter's channel has to clear, so it is the part recorded.
    key_z1 = round(max(z1 for pos, (z0, z1, _d) in face.vlines.items()
                       if abs(abs(pos) - key_y) < 0.03
                       and z1 <= SHIELD_H - 0.5), 3)

    spring_y = face.line_y("side EMI spring", SHIELD_W / 2, SHIELD_W / 2 + 2.5,
                           0.5)
    face.spring_y = spring_y
    spring_z0, spring_z1 = face.spring_z()
    top_spring_y0 = face.line_y("inner edge of a top EMI spring", 2.0, 3.0,
                                0.03, z_above=SHIELD_H - 0.1)
    top_spring_y1 = face.line_y("outer edge of a top EMI spring", 3.5, 4.5,
                                0.03, z_above=SHIELD_H - 0.1)
    top_spring_z = max(
        z1 for pos, (z0, z1, _d) in face.vlines.items()
        if 3.0 < abs(pos) < 4.5
        and z1 < SHIELD_H + SPRING_PROUD + SPRING_PROUD_TOL)

    return dict(
        aniso=face.aniso, read_err=read_err,
        window=(win_y0, win_y1, win_z0, win_z1),
        aperture=(ap_y, ap_z0, ap_z1),
        keyway=(key_y, ap_z1, key_z1),
        side_spring=(spring_y, spring_z0, spring_z1),
        top_spring=(top_spring_y0, top_spring_y1, round(top_spring_z, 3)),
    )


# ---------------------------------------------------------------------------
# Bivar's drawing: the light pipe
# ---------------------------------------------------------------------------

#: Page of Bivar's PDF with the pipe drawn and dimensioned; the second page
#: is the colour options.
BIVAR_PAGE = 0

#: A figure Bivar gives in both units has to be the same figure twice: the
#: inch value converted and rounded to the places the millimetre one is
#: printed to.  0.030 in is 0.762 mm and is printed [0.8mm], so the check is
#: the rounding, not a tolerance.
INCH = 25.4

_INCH_RE = r"(\d*\.\d+)"


def _bivar_words(page) -> list[dict]:
    return page.extract_words(keep_blank_chars=False)


def _same_line(a: dict, b: dict, reach: float) -> bool:
    return abs(a["top"] - b["top"]) < 2.0 and 0 < b["x0"] - a["x1"] < reach


def _dual(inch: float, mm_text: str, what: str) -> float:
    places = len(mm_text.split(".")[1]) if "." in mm_text else 0
    mm = float(mm_text)
    if round(inch * INCH, places) != mm:
        raise SystemExit(
            f"{BIVAR_PDF.name}: the {what} is {inch} in and [{mm_text}mm], "
            f"and {inch} in is {inch * INCH:.3f} mm; the two figures read "
            "are not one dimension")
    return mm


def read_pipe() -> dict:
    """Every figure of the pipe, read off Bivar's drawing.

    The drawing is real text: its dimensions, the ordering table, the
    material note and the title block all come out of pdfplumber as words
    with their positions.  So, as with Bel's front view, identification is by
    hand and the reading by machine -- what says which dimension is which is
    the label Bivar writes under it, and a label that is missing, or a figure
    that turns up twice, stops the build.
    """
    import re

    import pdfplumber

    if not BIVAR_PDF.exists():
        raise SystemExit(f"missing {BIVAR_PDF}; run tools/fetch_fpga.sh")
    with pdfplumber.open(str(BIVAR_PDF)) as pdf:
        page = pdf.pages[BIVAR_PAGE]
        words = _bivar_words(page)
        text = "\n".join((p.extract_text() or "") for p in pdf.pages)
    flat = " ".join(text.split())
    if "Recommended Mounting Hole".lower() not in flat.lower():
        raise SystemExit(f"{BIVAR_PDF.name} does not carry a recommended "
                         "mounting hole; it is not the drawing the bore is "
                         "built from")

    def one(found: list, what: str):
        if len(found) != 1:
            raise SystemExit(f"{BIVAR_PDF.name}: {len(found)} readings of the "
                             f"{what}, not one")
        return found[0]

    # The three diameters, each an inch figure with its millimetre figure in
    # brackets beside it, and Bivar's word for it under the pair.
    diameters = {}
    for w in words:
        m = re.fullmatch("Ø" + _INCH_RE, w["text"])
        if not m:
            continue
        mm = [b for b in words if _same_line(w, b, 15.0)
              and re.fullmatch(r"\[Ø([\d.]+)mm\]", b["text"])]
        if not mm:
            continue
        label = [b["text"] for b in words
                 if 10.0 < b["top"] - w["top"] < 25.0
                 and 0.0 <= b["x0"] - w["x0"] < 45.0]
        mm_text = re.fullmatch(r"\[Ø([\d.]+)mm\]", mm[0]["text"]).group(1)
        for key in ("LIGHT", "REF.", "FLANGE"):
            if key in label:
                diameters.setdefault(key, []).append(
                    _dual(float(m.group(1)), mm_text, f"Ø over {key}"))
    pipe_dia = one(diameters.get("LIGHT", []), "pipe's diameter (LIGHT PIPE)")
    rib_dia = one(diameters.get("REF.", []), "diameter over the ribs (REF.)")
    flange_dia = one(diameters.get("FLANGE", []), "flange's diameter (FLANGE)")

    # The flange's thickness: the one figure in both units that is not a
    # diameter.
    thick = []
    for w in words:
        m = re.fullmatch(_INCH_RE, w["text"])
        if not m:
            continue
        for b in words:
            mm = re.fullmatch(r"\[([\d.]+)mm\]", b["text"])
            if mm and _same_line(w, b, 15.0):
                thick.append(_dual(float(m.group(1)), mm.group(1),
                                   "flange thickness"))
    flange_t = one(thick, "flange's thickness")
    if flange_t >= flange_dia / 2:
        raise SystemExit(f"{BIVAR_PDF.name}: a flange {flange_t} thick on a "
                         f"Ø{flange_dia} is not a flange; the wrong figure "
                         "was read")

    # The recommended mounting hole: the one diameter with no millimetre
    # figure, its limits written beside it, and the panel range under it.
    hole = []
    for w in words:
        m = re.fullmatch("Ø" + _INCH_RE, w["text"])
        if not m or any(_same_line(w, b, 15.0) and b["text"].startswith("[")
                        for b in words):
            continue
        # Stacked against the figure's right-hand end, a little above and
        # below it; Bivar's stack starts a fraction of a point inside it.
        near = [b["text"] for b in words
                if abs(b["top"] - w["top"]) < 10.0
                and -2.0 < b["x0"] - w["x1"] < 15.0]
        plus = [re.fullmatch(r"\+(\.\d+)", t) for t in near]
        minus = [re.fullmatch(r"-(\.\d+)", t) for t in near]
        plus = [float(x.group(1)) for x in plus if x]
        minus = [float(x.group(1)) for x in minus if x]
        if len(plus) == 1 and len(minus) == 1:
            hole.append((float(m.group(1)), plus[0], minus[0], w))
    hole_in, plus_in, minus_in, hole_w = one(hole, "recommended mounting hole")
    label = [b for b in words if b["text"] == "Mounting"
             and 0 < b["top"] - hole_w["top"] < 100.0
             and abs(b["x0"] - hole_w["x0"]) < 30.0]
    one(label, "'Mounting Hole' label under the hole's diameter")
    panel = []
    for w in words:
        m = re.fullmatch(_INCH_RE + '"-', w["text"])
        if not m:
            continue
        for b in words:
            n = re.fullmatch(_INCH_RE + '"', b["text"])
            if n and _same_line(w, b, 10.0):
                panel.append((float(m.group(1)), float(n.group(1))))
    panel_min_in, panel_max_in = one(panel, "panel thickness range")

    # The body length of the part chosen, from the ordering table: the row
    # that starts with the part number, in millimetres and in inches.
    row = one([w for w in words if w["text"] == PIPE_PART],
              f"ordering table row for {PIPE_PART}")
    cells = sorted((b for b in words if abs(b["top"] - row["top"]) < 2.0
                    and b["x0"] > row["x1"]), key=lambda b: b["x0"])
    texts = [c["text"] for c in cells]
    length_mm = one([float(t[:-2]) for t in texts
                     if re.fullmatch(r"[\d.]+mm", t)], f"{PIPE_PART} length")
    length_in = one([float(t[:-1]) for t in texts
                     if re.fullmatch(_INCH_RE + '"', t)],
                    f"{PIPE_PART} length in inches")
    if abs(length_in * INCH - length_mm) > 0.05:
        raise SystemExit(f"{BIVAR_PDF.name}: {PIPE_PART} is {length_mm} mm and "
                         f"{length_in} in, which are not one length")

    # The material note, and the revision in the title block.
    mat = one([w for w in words if w["text"] == "MATERIAL:"], "material note")
    tokens = [b["text"] for b in sorted(
        (b for b in words if abs(b["top"] - mat["top"]) < 2.0
         and b["x0"] > mat["x1"] and b["x0"] < 500.0), key=lambda b: b["x0"])]
    material = " ".join(t if any(ch.isdigit() for ch in t) else t.lower()
                        for t in tokens).rstrip(".")
    rev_label = one([w for w in words if w["text"] == "REVISION:"],
                    "title block's REVISION")
    rev = one([b["text"] for b in words
               if 2.0 < b["top"] - rev_label["top"] < 12.0
               and abs(b["x0"] - rev_label["x0"]) < 15.0], "revision")

    return dict(
        dia=pipe_dia, rib_dia=rib_dia, flange_dia=flange_dia,
        flange_t=flange_t, length=length_mm,
        hole=round(hole_in * INCH, 2), hole_plus=round(plus_in * INCH, 2),
        hole_minus=round(minus_in * INCH, 2),
        hole_in=(hole_in, plus_in, minus_in),
        panel=(round(panel_min_in * INCH, 2), round(panel_max_in * INCH, 2)),
        panel_in=(panel_min_in, panel_max_in),
        material=material, rev=rev,
        on_sheet=(f"{PIPE_PART} is on the offering list, {length_mm:g} mm "
                  f"({length_in}\"); Bivar PLP2-XXX rev {rev}; material "
                  f"{material}"),
    )


# ---------------------------------------------------------------------------
# Digilent's DXF: where the jack sits on the board
# ---------------------------------------------------------------------------

def read_board() -> dict:
    """Where the jack sits on the Arty A7, and how well that is known.

    The DXF's two board-lock pads are exact and they give the centre plane
    and, through Bel's stated 0.305 [7.75] from those pads to the front face,
    the face itself.  That is the reading the sheet uses, and it is good to
    Bel's own +/-0.254 on the 7.75.

    Digilent's plot of the jack is an independent second opinion and it does
    not agree.  Read as the body plus what stands in front of it, the plot
    puts the same face further back, by the ``plot_disagreement`` returned
    here (design.py prints it; 0.628 mm when this was written), which is
    outside both the plot's +/-0.3 and Bel's tolerance.  So the plot's rectangle is
    not the jack's envelope -- a courtyard, or a footprint drawn with
    clearance -- and the honest figure for the board placement is the DXF
    reading with that disagreement on it as its tolerance.  Nothing about the part depends on
    it: the adapter butts against the face, wherever the face is.
    """
    import ezdxf

    if not ARTY_DXF.exists():
        raise SystemExit(f"missing {ARTY_DXF}; run tools/fetch_fpga.sh")
    doc = ezdxf.readfile(str(ARTY_DXF))
    msp = doc.modelspace()
    keep = [(e.dxf.start.x, e.dxf.start.y, e.dxf.end.x, e.dxf.end.y)
            for e in msp if e.dxftype() == "LINE"
            and e.dxf.layer == "KeepOutLayer"]
    x0 = min(c for s in keep for c in (s[0], s[2]))
    y0 = min(c for s in keep for c in (s[1], s[3]))
    pegs = [(round(e.dxf.center.x - x0, 3), round(e.dxf.center.y - y0, 3))
            for e in msp if e.dxftype() == "CIRCLE"
            and e.dxf.layer == "PadHoleLayer"
            and abs(2 * e.dxf.radius - PEG_DIA_BEL) < 0.05]
    if len(pegs) != 2:
        raise SystemExit(
            f"{ARTY_DXF.name}: {len(pegs)} pads of Ø{PEG_DIA_BEL}, not 2; the "
            "jack's board locks are what fix its position")
    (px0, py0), (px1, py1) = sorted(pegs, key=lambda p: p[1])
    if abs(px0 - px1) > 0.05:
        raise SystemExit("the two board-lock pads are not on one line across "
                         "the board")
    spacing = round(py1 - py0, 3)
    if abs(spacing - PEG_SPACING_BEL) > 0.2:
        raise SystemExit(
            f"the board's board-lock pads are {spacing} mm apart and Bel's "
            f"drawing says {PEG_SPACING_BEL}; these are not the same jack")

    face_x = round(px0 - FACE_TO_PEG, 3)
    jack = next(f for f in BOARDS["arty-a7"].features if f.key == "ethernet")
    # What the plot would have to be for it to be the jack's envelope.
    from_front = round(jack.x0 + WINDOW_PROUD, 3)
    from_back = round(jack.x1 - BODY_D, 3)
    disagree = round(max(abs(from_front - face_x), abs(from_back - face_x)), 3)
    return dict(peg_x=px0, centre_y=round((py0 + py1) / 2, 3),
                spacing=spacing, face_x=face_x,
                face_tol=BEL_TOL, face_from_front=from_front,
                face_from_back=from_back, plot_disagreement=disagree,
                plot_agrees=disagree <= PLOT_TOL)


# ---------------------------------------------------------------------------
# The adapter
# ---------------------------------------------------------------------------

def design(jack: dict, pipe: dict) -> dict:
    """Every dimension of the part, from the jack and the pipe.

    Jack frame: X back into the board from the jack's front face, Y across
    from the jack's centre plane, Z up from the board's top surface.  The
    part is symmetric about Y = 0, so one cheek, one bore, one pocket, one
    skirt and one roof slot are given and the other is their mirror.
    """
    win_y0, win_y1, win_z0, win_z1 = jack["window"]
    ap_y, ap_z0, ap_z1 = jack["aperture"]
    key_y = jack["keyway"][0]
    spring_y, spring_z0, spring_z1 = jack["side_spring"]
    top_y0, top_y1, top_z = jack["top_spring"]

    half = math.sqrt(0.5)
    # The width is symmetric about the jack's centre plane, so its tolerance
    # splits between the two sides.  The height is measured up from the
    # seating plane, which is where the jack sits whatever its size, so all
    # of its tolerance is at the top.
    shield_half_max = SHIELD_W / 2 + BEL_TOL / 2
    shield_top_max = SHIELD_H + BEL_TOL

    # The bore is centred on the LED window, so the pipe's aperture -- a
    # circle seen from the window at 45 degrees, which projects to an
    # ellipse PIPE_DIA wide and PIPE_DIA / sqrt(2) high -- lands inside it.
    bore_y = round((win_y0 + win_y1) / 2, 3)
    # The tip's lowest point sits on the cheek's underside, which is the
    # clearance above the plug aperture: that is what decides the height.
    cheek_z0 = round(ap_z1 + APERTURE_CLEAR, 3)
    bore_z = round(cheek_z0 + pipe["dia"] / 2 * half, 3)
    # And its rearmost point clears the LED window, which stands proud of the
    # face the cheeks land on -- at maximum material, because the tolerance on
    # that 0.025 is a quarter of a millimetre and the gap is only 0.30.
    window_face = WINDOW_PROUD + BEL_TOL
    bore_x = round(-(window_face + FACE_GAP + pipe["dia"] / 2 * half), 3)

    bore_dia = round(pipe["rib_dia"] + 0.1, 2)
    # z - x is constant along the bore's axis, so the two planes across it --
    # where the pipe's tip sits and where its flange seats -- are two values
    # of it, PIPE_LEN apart along the axis.
    entry_k = round(bore_z - bore_x, 3)
    facet_k = round(entry_k + pipe["length"] / half, 3)
    facet = (round(bore_x - pipe["length"] * half, 3),
             round(bore_z + pipe["length"] * half, 3))

    # The skirt is what fixes the part's width: it has to pass the shield at
    # maximum material and meet the side EMI spring inside that.  The cheek
    # ends on the same plane, so the two are one face and not a 0.02 mm step.
    # Rounded outwards, not to nearest: a clearance rounded down is a
    # clearance the part no longer has.
    skirt_y0 = math.ceil((shield_half_max + SKIRT_CLEAR) * 100) / 100
    skirt_y1 = round(skirt_y0 + SKIRT_T, 2)
    grip = (round((SHIELD_W / 2 - BEL_TOL / 2 + SPRING_PROUD
                   - SPRING_PROUD_TOL) - skirt_y0, 2),
            round((shield_half_max + SPRING_PROUD + SPRING_PROUD_TOL)
                  - skirt_y0, 2))
    cheek_y0 = round(bore_y - bore_dia / 2 - WALL, 3)
    cheek_y1 = skirt_y1
    outer = cheek_y1 - (bore_y + bore_dia / 2)
    if outer < OUTER_WALL:
        raise SystemExit(
            f"only {outer:.2f} mm of material outboard of the bore, against "
            f"the {OUTER_WALL} mm the design asks for; the skirt has to move "
            "out or the bore in")
    cheek_z1 = round(shield_top_max + ROOF_CLEAR + ROOF_T, 3)
    # Far enough forward that the flange's seat is a full flange wide: the
    # facet crosses the cheek's front face FACET_EDGE clear of the flange's
    # rim.  Both coordinates of that crossing move together, so the distance
    # along the facet is the step in X over sqrt(1/2).
    cheek_x0 = math.floor(
        (facet[0] - (pipe["flange_dia"] / 2 + FACET_EDGE) * half) * 1000) / 1000

    # The pocket: the window's own size plus the bore's, so that the bore's
    # mouth is open to the window and nothing of the adapter lands on the
    # window itself.
    pocket_y0 = round(min(win_y0, bore_y - bore_dia / 2) - POCKET_CLEAR, 3)
    pocket_y1 = round(max(win_y1, bore_y + bore_dia / 2) + POCKET_CLEAR, 3)
    pocket_z1 = round(win_z1 + POCKET_TOP, 3)
    pocket_x0 = round(bore_x - bore_dia / 2 * half - POCKET_CLEAR, 3)

    roof_z0 = round(shield_top_max + ROOF_CLEAR, 3)

    return dict(
        window_face=round(window_face, 3), grip=grip,
        bore=dict(y=bore_y, x=bore_x, z=bore_z, dia=bore_dia,
                  press_dia=pipe["hole"], press_len=PRESS_LEN,
                  entry_k=entry_k, facet_k=facet_k, facet=facet,
                  length=pipe["length"]),
        cheek=dict(x0=cheek_x0, x1=0.0, y0=cheek_y0, y1=cheek_y1,
                   z0=cheek_z0, z1=cheek_z1),
        pocket=dict(x0=pocket_x0, x1=0.0, y0=pocket_y0, y1=pocket_y1,
                    z0=cheek_z0, z1=pocket_z1),
        roof=dict(x0=0.0, x1=DEPTH_BACK, y1=cheek_y1, z0=roof_z0,
                  z1=cheek_z1),
        slot=dict(x0=0.0, x1=round(SPRING_TOP_LEN + 0.95, 2),
                  y0=round(top_y0 - SLOT_CLEAR, 2),
                  y1=round(top_y1 + SLOT_CLEAR, 2)),
        skirt=dict(x0=0.0, x1=DEPTH_BACK, y0=skirt_y0, y1=skirt_y1,
                   z0=round(spring_z0 - SKIRT_DROP, 2), z1=cheek_z1),
    )


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------

HEADER = '''"""Arty A7 Ethernet LED light pipe adapter.

GENERATED FILE -- do not edit by hand.
Regenerate with::

    uv run --no-project --with ezdxf --with pdfplumber \\\\
        python fpga/light_pipe/design.py

Jack frame, used by every dimension here: origin on the jack's centre plane,
in its front face, at the board's top surface.  X runs back into the board,
Y across it and Z up.  ``JACK_FACE_X`` and ``JACK_CENTRE_Y`` put that frame on
the Arty A7 of ``fpga/boards.py``.

The part is symmetric about Y = 0.  One cheek, bore, pocket, roof slot and
skirt are given; the other of each is its mirror image.
"""

from __future__ import annotations

from tools.schema import BoardSpec, Outline, Source
'''


def emit(jack, board, adapter, pipe, provenance) -> str:
    b = adapter["bore"]
    ch = adapter["cheek"]
    po = adapter["pocket"]
    rf = adapter["roof"]
    sl = adapter["slot"]
    sk = adapter["skirt"]
    win_y0, win_y1, win_z0, win_z1 = jack["window"]
    ap_y, ap_z0, ap_z1 = jack["aperture"]
    key_y, key_z0, key_z1 = jack["keyway"]
    sp_y, sp_z0, sp_z1 = jack["side_spring"]
    ts_y0, ts_y1, ts_z = jack["top_spring"]

    width = 2 * ch["y1"]
    depth = rf["x1"] - ch["x0"]
    height = ch["z1"] - sk["z0"]

    out = [HEADER, ""]
    out += [
        "#: The jack the adapter clips onto, and where it is.",
        f"JACK_PART = {JACK_PART!r}",
        f"JACK_DESIGNATOR = {JACK_DESIGNATOR!r}",
        f"JACK_ON_SHEET = {provenance['schematic']!r}",
        f"SHIELD_W = {SHIELD_W}",
        f"SHIELD_H = {SHIELD_H}",
        f"BODY_D = {BODY_D}",
        f"SPRING_PROUD = {SPRING_PROUD}",
        f"SPRING_PROUD_TOL = {SPRING_PROUD_TOL}",
        "#: How far the LED windows stand in front of the face the cheeks",
        "#: land on, and the plane the pipe tips are set from: that figure at",
        "#: maximum material.",
        f"WINDOW_PROUD = {WINDOW_PROUD}",
        f"WINDOW_FACE_X = {-adapter['window_face']}",
        f"SPRING_TOP_LEN = {SPRING_TOP_LEN}",
        f"FACE_TO_PEG = {FACE_TO_PEG}",
        "#: Bel's title block, on a three-decimal inch dimension.",
        f"BEL_TOL = {BEL_TOL}",
        "",
        "#: Measured off Bel's front view, whose plot scale is recovered per",
        "#: axis from the two overall dimensions it states.  The axes agree",
        f"#: to {abs(provenance['aniso'] - 1) * 100:.2f} %; figures from this",
        "#: may be off by the first figure below (the axes' disagreement over",
        "#: the housing, plus a line's width), and are given the second.",
        f"READ_ERR = {jack['read_err']}",
        f"READ_TOL = {READ_TOL}",
        f"PLOT_ANISO = {provenance['aniso']:.5f}",
        "",
        "#: One LED window, as distances from the jack's centre plane and the",
        "#: board's top surface.  The other is its mirror.",
        f"WINDOW_Y0, WINDOW_Y1 = {win_y0}, {win_y1}",
        f"WINDOW_Z0, WINDOW_Z1 = {win_z0}, {win_z1}",
        "",
        "#: The opening a plug goes through, and the keyway its latch enters.",
        f"APERTURE_Y, APERTURE_Z0, APERTURE_Z1 = {ap_y}, {ap_z0}, {ap_z1}",
        f"KEYWAY_Y, KEYWAY_Z0, KEYWAY_Z1 = {key_y}, {key_z0}, {key_z1}",
        "",
        "#: The EMI springs: the side pair is what grips the skirts, the top",
        "#: pair is what the roof's slots clear.",
        f"SIDE_SPRING_Y, SIDE_SPRING_Z0, SIDE_SPRING_Z1 = {sp_y}, {sp_z0}, {sp_z1}",
        f"TOP_SPRING_Y0, TOP_SPRING_Y1, TOP_SPRING_Z = {ts_y0}, {ts_y1}, {ts_z}",
        "",
        "#: The jack on the Arty A7, from Digilent's DXF: the centre line and",
        "#: front face of the frame above, in board coordinates.",
        "BOARD_KEY = 'arty-a7'",
        f"JACK_CENTRE_Y = {board['centre_y']}",
        "#: From the DXF's board locks and Bel's stated 7.75, so good to",
        "#: Bel's own +/-0.254 -- except that Digilent's own plot of the same",
        "#: jack disagrees by the figure below, which is what JACK_FACE_TOL",
        "#: is widened to.",
        f"JACK_FACE_X = {board['face_x']}",
        f"JACK_FACE_TOL = {max(board['face_tol'], board['plot_disagreement'])}",
        f"JACK_FACE_FROM_PLOT = {board['face_from_front']}, {board['face_from_back']}",
        f"PLOT_DISAGREEMENT = {board['plot_disagreement']}",
        f"PEG_X = {board['peg_x']}",
        f"PEG_SPACING_DXF = {board['spacing']}",
        f"PEG_SPACING_BEL = {PEG_SPACING_BEL}",
        "",
        "#: The light pipe, every figure read off Bivar's drawing.",
        f"PIPE_PART = {PIPE_PART!r}",
        f"PIPE_SERIES = {PIPE_SERIES!r}",
        f"PIPE_LEN = {pipe['length']}",
        f"PIPE_DIA = {pipe['dia']}",
        f"PIPE_RIB_DIA = {pipe['rib_dia']}",
        f"FLANGE_DIA = {pipe['flange_dia']}",
        f"FLANGE_T = {pipe['flange_t']}",
        f"PIPE_HOLE = {pipe['hole']}",
        f"PIPE_HOLE_PLUS, PIPE_HOLE_MINUS = {pipe['hole_plus']}, {pipe['hole_minus']}",
        f"PANEL_MIN, PANEL_MAX = {pipe['panel'][0]}, {pipe['panel'][1]}",
        f"PIPE_MATERIAL = {pipe['material']!r}",
        f"PIPE_ON_SHEET = {pipe['on_sheet']!r}",
        "",
        "#: The bore: a cylinder at 45 degrees in the X-Z plane, rising",
        "#: forwards.  Along its axis z - x does not change, so the plane the",
        "#: pipe's tip lies on and the plane its flange seats on are two",
        "#: values of z - x.  (BORE_X, BORE_Z) is the tip's centre.",
        f"BORE_ANGLE = {BORE_ANGLE}",
        f"BORE_Y = {b['y']}",
        f"BORE_X, BORE_Z = {b['x']}, {b['z']}",
        f"BORE_DIA = {b['dia']}",
        f"PRESS_DIA, PRESS_LEN = {b['press_dia']}, {b['press_len']}",
        f"ENTRY_K = {b['entry_k']}",
        f"FACET_K = {b['facet_k']}",
        f"FACET_X, FACET_Z = {b['facet'][0]}, {b['facet'][1]}",
        "",
        "#: The cheek: the block the bore runs through, cut off at the facet.",
        f"CHEEK_X0, CHEEK_X1 = {ch['x0']}, {ch['x1']}",
        f"CHEEK_Y0, CHEEK_Y1 = {ch['y0']}, {ch['y1']}",
        f"CHEEK_Z0, CHEEK_Z1 = {ch['z0']}, {ch['z1']}",
        "",
        "#: The light pocket in the cheek's back face, open at the bottom: it",
        "#: keeps the adapter off the LED window and lets the window see the",
        "#: end of the pipe.",
        f"POCKET_X0, POCKET_X1 = {po['x0']}, {po['x1']}",
        f"POCKET_Y0, POCKET_Y1 = {po['y0']}, {po['y1']}",
        f"POCKET_Z0, POCKET_Z1 = {po['z0']}, {po['z1']}",
        "",
        "#: The roof over the jack, which joins the two cheeks and the two",
        "#: skirts, and the slot in it that clears a top EMI spring.",
        f"ROOF_X0, ROOF_X1 = {rf['x0']}, {rf['x1']}",
        f"ROOF_Y1 = {rf['y1']}",
        f"ROOF_Z0, ROOF_Z1 = {rf['z0']}, {rf['z1']}",
        f"SLOT_X0, SLOT_X1 = {sl['x0']}, {sl['x1']}",
        f"SLOT_Y0, SLOT_Y1 = {sl['y0']}, {sl['y1']}",
        "",
        "#: The skirt down the side of the jack: the jack's own side EMI",
        "#: spring bears on it, and that is what holds the adapter on.",
        f"SKIRT_X0, SKIRT_X1 = {sk['x0']}, {sk['x1']}",
        f"SKIRT_Y0, SKIRT_Y1 = {sk['y0']}, {sk['y1']}",
        f"SKIRT_Z0, SKIRT_Z1 = {sk['z0']}, {sk['z1']}",
        "",
        "#: The envelope, for the sheet's views and for anything designing a",
        "#: box around the board.",
        f"WIDTH, DEPTH, HEIGHT = {round(width, 3)}, {round(depth, 3)}, {round(height, 3)}",
        "",
        "#: The clearances the design was built to, which verify.py checks the",
        "#: finished geometry against.",
        "CLEARANCES = {",
        f"    'plug aperture': {APERTURE_CLEAR},",
        f"    'pipe tip to the LED window at maximum material': {FACE_GAP},",
        f"    'bore to cheek inner face': {WALL},",
        f"    'bore to cheek outer face': {OUTER_WALL},",
        f"    'skirt to shield': {SKIRT_CLEAR},",
        f"    'side EMI spring deflection': {SPRING_GRIP},",
        f"    'roof to shield': {ROOF_CLEAR},",
        f"    'roof slot to top EMI spring': {SLOT_CLEAR},",
        f"    'flange rim to the edge of its seat': {FACET_EDGE},",
        "}",
        "",
    ]
    out.append(SPEC_TEMPLATE.format(
        window_proud=WINDOW_PROUD, spring_proud=SPRING_PROUD,
        spring_tol=SPRING_PROUD_TOL, shield_w=SHIELD_W, bel_tol=BEL_TOL,
        grip_min=adapter["grip"][0], grip_max=adapter["grip"][1],
        width=round(depth, 3), height=round(width, 3),
        z_height=round(height, 3),
        bel_url=BEL_URL, bivar_url=BIVAR_URL,
        arty_sch_url=ARTY_SCH_URL, arty_zip=ARTY_ZIP,
        schematic=provenance["schematic"],
        read_tol=f"{READ_TOL:.2f}", read_err=f"{jack['read_err']:.2f}",
        pipe_rev=pipe["rev"], pipe_dia=pipe["dia"], rib_dia=pipe["rib_dia"],
        flange_dia=pipe["flange_dia"], flange_t=pipe["flange_t"],
        hole=f"{pipe['hole']:.2f}", hole_plus=f"{pipe['hole_plus']:.2f}",
        hole_minus=f"{pipe['hole_minus']:.2f}",
        hole_in=f"{pipe['hole_in'][0]:.3f}",
        panel_min=f"{pipe['panel_in'][0]:.3f}",
        panel_max=f"{pipe['panel_in'][1]:.3f}",
        aniso=f"{abs(provenance['aniso'] - 1) * 100:.2f}",
        spacing=board["spacing"], face_x=board["face_x"],
        face_front=board["face_from_front"], face_back=board["face_from_back"],
        face_tol=max(board["face_tol"], board["plot_disagreement"]),
        centre_y=board["centre_y"], peg_x=board["peg_x"],
    ))
    return "\n".join(out)


#: The sheet reads its title, its sources and its notes off this, exactly as
#: every other sheet in the repository does.  ``outline`` is the plan
#: envelope: X back into the board along the sheet's width, Y across it.
SPEC_TEMPLATE = '''
ADAPTER = BoardSpec(
    key="arty-ethernet-light-pipe",
    title="Arty A7 Ethernet Light Pipe",
    subtitle="Clips over J9 and carries its two LEDs to a face you can see from above",
    family="lightpipe",
    body="enclosure",
    front_edge="left",
    outline=Outline(width={width}, height={height}, z_height={z_height}),
    tolerance="printed +/-0.20   bores: see note on the press fit",
    sources=(
        Source(label="Board schematic",
               ref="{arty_sch_url}",
               note="Digilent, Arty A7 rev E.0, {schematic}."),
        Source(label="Jack drawing",
               ref="{bel_url}",
               note="Bel 08B01X1T36-F rev E: STATED figures typed, its text being outlines; MEASURED ones scaled off its views."),
        Source(label="Board drawing",
               ref="{arty_zip}",
               note="Digilent, Arty_A7_DXF.DXF: board locks {spacing} apart against Bel's 16.13; centre plane y = {centre_y}; through Bel's 7.75 the front face x = {face_x} +/-{face_tol}, the plot's disagreement."),
        Source(label="Light pipe drawing",
               ref="{bivar_url}",
               note="Bivar PLP2-XXX rev {pipe_rev}, read as text: Ø{pipe_dia} on Ø{rib_dia} ribs, Ø{flange_dia} x {flange_t} flange, Ø{hole_in} in hole, {panel_min}-{panel_max} in panel."),
    ),
    notes=(
        "J9's LED windows stand {window_proud} mm proud of the face the cheeks land on, so the pipe tips are set from the window, at maximum material.",
        "Only J9's own side EMI springs hold it on, bearing on the skirts: {spring_proud} +/-{spring_tol} proud of a {shield_w} +/-{bel_tol} shield, they deflect {grip_min} mm at minimum material and {grip_max} at maximum.",
        "Print upside down, on the top face: its 45 degree facets and bores then need no support.",
        "The press fit is Bivar's Ø{hole} +{hole_plus}/-{hole_minus}, not the general tolerance; ream a hole printed undersize.",
        "A plug and a plain boot pass under the cheeks; a snagless boot proud of the plug's top face within 7 mm of the jack fouls them.",
        "STATED is Bel's own dimension, +/-{bel_tol}; MEASURED is read off its geometry, +/-{read_tol} (read to {read_err}); DERIVED is worked out from those and Bivar's pipe.",
    ),
)
'''

def main() -> None:
    provenance = dict(schematic=read_schematic())
    pipe = read_pipe()
    jack = read_jack()
    provenance["aniso"] = jack["aniso"]
    board = read_board()
    adapter = design(jack, pipe)
    OUT.write_text(emit(jack, board, adapter, pipe, provenance))

    print(f"schematic : {provenance['schematic']}")
    print(f"pipe      : {pipe['on_sheet']}: Ø{pipe['dia']} on Ø"
          f"{pipe['rib_dia']} ribs, flange Ø{pipe['flange_dia']} x "
          f"{pipe['flange_t']}, hole Ø{pipe['hole']} +{pipe['hole_plus']}/"
          f"-{pipe['hole_minus']}, panel {pipe['panel'][0]}..{pipe['panel'][1]}")
    print(f"read error: {jack['read_err']} mm off Bel's front view, against "
          f"the +/-{READ_TOL} allowed")
    print(f"jack      : LED window y {jack['window'][0]}..{jack['window'][1]}, "
          f"z {jack['window'][2]}..{jack['window'][3]} mm; aperture "
          f"|y| <= {jack['aperture'][0]}, z <= {jack['aperture'][2]}; keyway "
          f"|y| <= {jack['keyway'][0]}")
    print(f"board     : pegs {board['spacing']} mm apart (Bel "
          f"{PEG_SPACING_BEL}), centre line y = {board['centre_y']}")
    print(f"front face: x = {board['face_x']} from the board locks and Bel's "
          f"7.75; Digilent's plot would put it at {board['face_from_front']} "
          f"or {board['face_from_back']}, "
          f"{'agreeing' if board['plot_agrees'] else 'disagreeing'} by "
          f"{board['plot_disagreement']} mm")
    print(f"adapter   : bore at y = {adapter['bore']['y']}, tip at "
          f"({adapter['bore']['x']}, {adapter['bore']['z']}), "
          f"Ø{adapter['bore']['dia']} at {BORE_ANGLE:g} degrees")
    print(f"retention : spring deflection {adapter['grip'][0]} mm at minimum "
          f"material, {adapter['grip'][1]} at maximum")
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
