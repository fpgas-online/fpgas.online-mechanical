#!/usr/bin/env python3
"""Check generated sheets for text collisions and out-of-frame content.

Three failure modes are easy to introduce and easy to miss when a sheet is
only eyeballed at screen size: two pieces of text landing on top of each
other, something drifting outside the drawing frame, and a balloon circle
coming down on a piece of text -- which is not a text-to-text overlap, so the
first test never saw it, and is not a ruled line either, so the line test
never saw it.  All three are cheap to test for, because the SVG carries every
text element's position and size, every balloon's centre and radius, and the
font metrics are the same ones the layout code used.

A line through text is looked for in the shapes as well as the ruled lines:
a part's outline drawn as a rectangle or a polyline, and a phantom adjacent
part, are as easy to letter across as a dimension line is.

Reports rather than asserts: some overlaps are deliberate (a dimension value
sitting on its own dimension line, say), so the output is for a human to read.

Run: uv run --no-project --with pillow python tools/check_sheets.py
"""

from __future__ import annotations

import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tools.drafting import style  # noqa: E402
from tools.drafting.board_sheet import BALLOON_R  # noqa: E402
from tools.drafting.sheet import Sheet  # noqa: E402
from tools.layout import drawing_name_for, preview_for, rel, sheets  # noqa: E402

TEXT_RE = re.compile(
    r'<text x="([-\d.]+)" y="([-\d.]+)"[^>]*?font-size="([\d.]+)"[^>]*?'
    r'text-anchor="(\w+)"([^>]*)>(.*?)</text>')
ROTATE_RE = re.compile(r'rotate\(([-\d.]+) ([-\d.]+) ([-\d.]+)\)')

#: Cap height below which text on a sheet is a defect.  ISO 3098 puts the floor
#: at 2.5 mm; the slack is for floating point, not for smaller text.
MIN_TEXT_MM = 2.45

#: Overlaps smaller than this are touching, not colliding.
OVERLAP_TOL = 0.35

#: Two pieces of text on the same line, closer than this, read as one word.
#: ISO 3098 puts the minimum word gap at 0.6 of the character height, which is
#: 1.5 mm at the 2.5 mm cap height used here.  A slightly smaller figure is
#: used so that ordinary table cells, whose padding is deliberate, are not
#: reported: what this is for is a label that has drifted up against its
#: neighbour, which is how "H3" and "PMOD 1" came to print as "H3PMOD 1".
MIN_WORD_GAP = 1.2


def unescape(s: str) -> str:
    return (s.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
            .replace("&quot;", '"').replace("&#x27;", "'"))


def boxes(svg: str) -> list[tuple[float, float, float, float, str, float]]:
    out = []
    for m in TEXT_RE.finditer(svg):
        x, y = float(m.group(1)), float(m.group(2))
        # The SVG carries an em; the layout works in cap heights.
        size = float(m.group(3)) * style.CAP_RATIO
        anchor, rest, text = m.group(4), m.group(5), unescape(m.group(6))
        if not text.strip():
            continue
        bold = "font-weight=" in rest
        w = style.text_width(text, size, bold=bold)
        asc, desc = style.text_height(size), style.descender(size)
        x0 = {"start": x, "middle": x - w / 2, "end": x - w}[anchor]
        box = (x0, y - asc, x0 + w, y + desc)
        rot = ROTATE_RE.search(rest)
        if rot:
            ang = math.radians(float(rot.group(1)))
            cx, cy = float(rot.group(2)), float(rot.group(3))
            corners = [(box[0], box[1]), (box[2], box[1]),
                       (box[2], box[3]), (box[0], box[3])]
            pts = []
            for px, py in corners:
                dx, dy = px - cx, py - cy
                pts.append((cx + dx * math.cos(ang) - dy * math.sin(ang),
                            cy + dx * math.sin(ang) + dy * math.cos(ang)))
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            box = (min(xs), min(ys), max(xs), max(ys))
        out.append((*box, text, size))
    return out


LINE_RE = re.compile(
    r'<line x1="([-\d.]+)" y1="([-\d.]+)" x2="([-\d.]+)" y2="([-\d.]+)" '
    r'stroke="([#\w]+)"([^>]*)>')

#: Lines a label must not sit on.  Table rules and heading underlines are drawn
#: deliberately close to their text, so only annotation and geometry lines are
#: checked: dimension and leader lines, feature outlines, and phantom parts.
CHECKED_STROKES = {style.C_DIM, style.C_HIGHLIGHT, style.C_PHANTOM,
                   style.C_COMPONENT}

#: A centre line, which is the one black line this checks.  Black was left out
#: above for the table rules, and that let every centre line through as well --
#: which is wrong, because a centre line is annotation and is run past the part
#: by eye, so it is exactly the kind of line that ends up ruled through a
#: caption or a dimension's text.  It is told from a rule by its dash pattern:
#: nothing else on a sheet is drawn with D_CENTRE.
CENTRE_DASH = f'stroke-dasharray="{style.D_CENTRE}"'


def lines(svg: str):
    for _, segs, _ in _placed_lines(svg):
        yield from segs


def _half_width(attrs: dict[str, str]) -> float:
    """Half an element's stroke: how far its ink reaches past its geometry."""
    return float(attrs.get("stroke-width", "0")) / 2


def _placed_lines(svg: str):
    """:func:`lines`, each as (where in the document it is drawn, its
    segments, half its stroke width)."""
    for m in LINE_RE.finditer(svg):
        x1, y1, x2, y2 = (float(v) for v in m.groups()[:4])
        if (m.group(5) in CHECKED_STROKES
                or (m.group(5) == style.C_LINE and CENTRE_DASH in m.group(6))):
            # LINE_RE now ends at the element's ">" (main's centre-line rule), so its match is the whole element
            attrs = dict(ATTR_RE.findall(m.group(0)))
            yield m.start(), [(x1, y1, x2, y2)], _half_width(attrs)


#: The shapes a drawing is made of: rectangles, polylines and polygons.  The
#: line test above read ``<line>`` elements only, and every part outline on
#: the Arty light pipe's sheet (fpgas.online-mechanical PR 29) is one of
#: these, so a dimension's value written across a skirt's outline and
#: another written on the jack's phantom outline both passed it.
#: Circles and ellipses as well, and paths: the datum marker's ring is a
#: circle, and PR 29's "17.18" passed with it cutting into the digits.
SHAPE_RE = re.compile(r'<(rect|polyline|polygon|circle|ellipse|path) ([^>]*)>')

#: How finely a circle, an ellipse or an arc is cut into chords: at 64 a
#: chord stands at most r(1 - cos(pi/64)), 0.12 % of the radius, inside
#: the true curve.
ARC_STEPS = 64
ATTR_RE = re.compile(r'([\w-]+)="([^"]*)"')

#: A solid part outline: black, at the visible-edge weight.  Table borders
#: and the frame are black too, at their own weights, and are drawn close to
#: their text on purpose, so the weight is what tells an outline from them.
#: Arrowheads are filled polygons stroked at a hair's width and fail both
#: tests, which is right: a dimension's arrowhead beside its own value is not
#: a line through it.
OUTLINE_WEIGHT = style.W_OUTLINE

#: An adjacent part, in whatever colour it is drawn: a sheet may draw two
#: adjacent parts in two colours, both phantom.
PHANTOM_DASH = style.D_PHANTOM


def _ring(cx: float, cy: float, rx: float, ry: float):
    pts = [(cx + rx * math.cos(2 * math.pi * i / ARC_STEPS),
            cy + ry * math.sin(2 * math.pi * i / ARC_STEPS))
           for i in range(ARC_STEPS + 1)]
    return [(a[0], a[1], b[0], b[1]) for a, b in zip(pts, pts[1:])]


def _arc_points(x1, y1, rx, ry, phi, large, sweep, x2, y2):
    """An SVG elliptical arc as points, by the SVG spec's conversion from
    end points to centre (SVG 1.1, F.6.5 and F.6.6)."""
    if rx == 0 or ry == 0:
        return [(x2, y2)]
    rx, ry = abs(rx), abs(ry)
    c, s = math.cos(math.radians(phi)), math.sin(math.radians(phi))
    dx, dy = (x1 - x2) / 2, (y1 - y2) / 2
    xp, yp = c * dx + s * dy, -s * dx + c * dy
    lam = xp * xp / (rx * rx) + yp * yp / (ry * ry)
    if lam > 1:
        rx, ry = rx * math.sqrt(lam), ry * math.sqrt(lam)
    num = rx * rx * ry * ry - rx * rx * yp * yp - ry * ry * xp * xp
    den = rx * rx * yp * yp + ry * ry * xp * xp
    k = math.sqrt(max(0.0, num / den)) * (-1 if large == sweep else 1)
    cxp, cyp = k * rx * yp / ry, -k * ry * xp / rx
    cx = c * cxp - s * cyp + (x1 + x2) / 2
    cy = s * cxp + c * cyp + (y1 + y2) / 2

    def angle(ux, uy, vx, vy):
        return math.atan2(ux * vy - uy * vx, ux * vx + uy * vy)
    t1 = angle(1, 0, (xp - cxp) / rx, (yp - cyp) / ry)
    dt = angle((xp - cxp) / rx, (yp - cyp) / ry,
               (-xp - cxp) / rx, (-yp - cyp) / ry)
    if not sweep and dt > 0:
        dt -= 2 * math.pi
    elif sweep and dt < 0:
        dt += 2 * math.pi
    n = max(2, math.ceil(abs(dt) / (2 * math.pi) * ARC_STEPS))
    out = []
    for i in range(1, n + 1):
        t = t1 + dt * i / n
        ex, ey = rx * math.cos(t), ry * math.sin(t)
        out.append((c * ex - s * ey + cx, s * ex + c * ey + cy))
    return out


PATH_TOKEN_RE = re.compile(r'-?[\d.]+(?:e-?\d+)?|[A-Za-z]')


def _path_segments(d: str):
    """A path's outline as segments.  Absolute M, L, H, V, A and Z, which is
    every command the drafting code writes; anything else stops the check
    rather than be read wrongly."""
    tokens = PATH_TOKEN_RE.findall(d)
    pts: list[list[tuple[float, float]]] = []
    x = y = sx = sy = 0.0
    i, cmd = 0, None
    while i < len(tokens):
        if tokens[i].isalpha():
            cmd = tokens[i]
            i += 1
            if cmd == "Z":
                pts[-1].append((sx, sy))
                x, y = sx, sy
                continue
        if cmd not in ("M", "L", "H", "V", "A"):
            raise ValueError(f"path command {cmd!r} is not one the line test "
                             f"reads: {d[:60]}")
        n = {"M": 2, "L": 2, "H": 1, "V": 1, "A": 7}[cmd]
        v = [float(t) for t in tokens[i:i + n]]
        i += n
        if cmd == "M":
            x, y = sx, sy = v
            pts.append([(x, y)])
            cmd = "L"           # further pairs after M are line-tos
        elif cmd == "L":
            x, y = v
            pts[-1].append((x, y))
        elif cmd == "H":
            x = v[0]
            pts[-1].append((x, y))
        elif cmd == "V":
            y = v[0]
            pts[-1].append((x, y))
        else:
            arc = _arc_points(x, y, *v[:3], int(v[3]), int(v[4]), v[5], v[6])
            pts[-1].extend(arc)
            x, y = v[5], v[6]
    return [(a[0], a[1], b[0], b[1])
            for run in pts for a, b in zip(run, run[1:])]


def _shape_segments(kind: str, attrs: dict[str, str]):
    if "transform" in attrs:
        raise ValueError(f"a {kind} with a transform, which the line test "
                         "does not apply")
    if kind == "circle":
        r = float(attrs["r"])
        return _ring(float(attrs["cx"]), float(attrs["cy"]), r, r)
    if kind == "ellipse":
        return _ring(float(attrs["cx"]), float(attrs["cy"]),
                     float(attrs["rx"]), float(attrs["ry"]))
    if kind == "path":
        return _path_segments(attrs["d"])
    # A rectangle's corner radius, rx, is left out: its corners are drawn as
    # sharp, which puts them a little outside the ink, never inside it.
    if kind == "rect":
        if "x" not in attrs:          # the sheet's white page, width="100%"
            return []
        x, y = float(attrs["x"]), float(attrs["y"])
        w, h = float(attrs["width"]), float(attrs["height"])
        pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)]
    else:
        pts = [tuple(float(v) for v in p.split(","))
               for p in attrs["points"].split()]
        if kind == "polygon":
            pts.append(pts[0])
    return [(a[0], a[1], b[0], b[1]) for a, b in zip(pts, pts[1:])]


def outlines(svg: str):
    for _, segs, _ in _placed_outlines(svg):
        yield from segs


def _placed_outlines(svg: str):
    """Every edge of a solid part outline or a phantom shape, as segments,
    one element at a time: (where it is drawn, its segments, half its stroke
    width).

    The same stroke rules as :func:`lines`, so an annotation drawn as a
    shape is held to what an annotation drawn as a line is, plus the two
    kinds of shape the line test could not see: the part's own outline and
    a phantom adjacent part.
    """
    for m in SHAPE_RE.finditer(svg):
        attrs = dict(ATTR_RE.findall(m.group(2)))
        stroke = attrs.get("stroke", "none")
        width = float(attrs.get("stroke-width", "0"))
        dash = attrs.get("stroke-dasharray")
        if width < style.W_THIN - 1e-6:
            continue                  # an arrowhead or a filled marker
        if not (stroke in CHECKED_STROKES
                or dash == PHANTOM_DASH
                or (stroke == style.C_LINE
                    and (abs(width - OUTLINE_WEIGHT) < 1e-6
                         or dash == style.D_CENTRE))):
            continue
        yield m.start(), _shape_segments(m.group(1), attrs), width / 2


#: A white disc: a balloon, or a lettered ring such as a camera frame's.
#: Whatever was drawn before it is painted over where it lies, so a line
#: running under a ring to the letter in it does not run through the letter
#: on paper.  The first run of the shape test reported five such letters --
#: the frame labels A and B on three RPICAM-OVER sheets, each ring sitting
#: on its frame's corner -- and on the rendered sheets every one of those
#: lines stops at the ring.
DISC_RE = re.compile(
    r'<circle cx="([-\d.]+)" cy="([-\d.]+)" r="([\d.]+)" fill="#ffffff"')


def discs(svg: str) -> list[tuple[int, float, float, float]]:
    """Every white disc, as (where it is drawn, cx, cy, r)."""
    return [(m.start(), *(float(v) for v in m.groups()))
            for m in DISC_RE.finditer(svg)]


def all_lines(svg: str):
    """Every ruled line, whatever its colour.

    The stroke filter above is right for "is a line running through this
    text", where a table rule beside its own text is not a fault.  It is wrong
    for "do these two words run together", where a table rule between them is
    exactly what keeps them apart.
    """
    for m in LINE_RE.finditer(svg):
        yield tuple(float(v) for v in m.groups()[:4])


def box_hits_line(box, seg, tol: float, covers=()) -> float:
    """How far a segment reaches inside a text box, 0 if it stays clear.

    *covers* are white discs, (cx, cy, r), drawn over the segment: a point of
    it under one of them is not on paper.
    """
    x0, y0, x1, y1 = box[0] + tol, box[1] + tol, box[2] - tol, box[3] - tol
    if x1 <= x0 or y1 <= y0:
        return 0.0
    ax, ay, bx, by = seg
    # Sample rather than clip: a few points is enough to say whether a line
    # runs through a word, and the maths stays obvious.
    inside = 0
    steps = 40
    for i in range(steps + 1):
        t = i / steps
        px, py = ax + (bx - ax) * t, ay + (by - ay) * t
        if x0 <= px <= x1 and y0 <= py <= y1 and not any(
                math.hypot(px - cx, py - cy) < r for cx, cy, r in covers):
            inside += 1
    if not inside:
        return 0.0
    return math.hypot(bx - ax, by - ay) * inside / steps


def overlap(a, b) -> float:
    dx = min(a[2], b[2]) - max(a[0], b[0])
    dy = min(a[3], b[3]) - max(a[1], b[1])
    return min(dx, dy) if dx > 0 and dy > 0 else 0.0


def side_gap(a, b, rules) -> float | None:
    """Horizontal gap between two pieces of text that share a line.

    None when they do not share a line, when they overlap (which the overlap
    test already reports), or when a ruled line runs between them: a table
    column rule separates two cells perfectly well however narrow the gutter,
    and every table on these sheets is ruled.
    """
    share = min(a[3], b[3]) - max(a[1], b[1])
    if share <= 0.4:
        return None
    lo, hi = (a[2], b[0]) if b[0] >= a[2] else (b[2], a[0])
    gap = hi - lo
    if gap < 0:
        return None
    top, bottom = max(a[1], b[1]), min(a[3], b[3])
    for rx, ry0, ry1 in rules:
        if lo - 0.2 <= rx <= hi + 0.2 and ry0 <= top + 0.2 and ry1 >= bottom - 0.2:
            return None
    return gap


#: A balloon: a circle of the balloon radius, drawn in the highlight colour
#: on a white core.  The radius and the colour are the drawing's own, imported
#: rather than written out again, so a change to either cannot leave this
#: looking for circles nothing draws any more.
CIRCLE_RE = re.compile(
    r'<circle cx="([-\d.]+)" cy="([-\d.]+)" r="([\d.]+)" fill="([#\w]+)" '
    r'stroke="([#\w]+)"')


def balloons(svg: str) -> list[tuple[float, float, float]]:
    """Every balloon circle on the sheet, as (cx, cy, r)."""
    out = []
    for m in CIRCLE_RE.finditer(svg):
        cx, cy, r = (float(v) for v in m.groups()[:3])
        if abs(r - BALLOON_R) < 0.01 and m.group(5) == style.C_HIGHLIGHT:
            out.append((cx, cy, r))
    return out


def circle_bites_box(circle, box) -> float:
    """How far a circle reaches inside a box, 0 if it stays clear."""
    cx, cy, r = circle
    nx = min(max(cx, box[0]), box[2])
    ny = min(max(cy, box[1]), box[3])
    d = math.hypot(cx - nx, cy - ny)
    return r - d if d < r else 0.0


def vertical_rules(svg_lines) -> list[tuple[float, float, float]]:
    """Vertical ruled lines, as (x, y0, y1), for the word-gap test."""
    out = []
    for x1, y1, x2, y2 in svg_lines:
        if abs(x2 - x1) < 0.05 and abs(y2 - y1) > 0.5:
            out.append((x1, min(y1, y2), max(y1, y2)))
    return out


def check_readme_previews() -> list[str]:
    """Every generated preview is shown in the root README's grid.

    The grid is written by ``tools/update_readme.py``, so a sheet added or
    renamed without rerunning it leaves the README showing the wrong set.
    Whether the paths in it resolve is ``check_doc_links``'s question, asked
    of every document rather than only this one.
    """
    readme = ROOT / "README.md"
    if not readme.exists():
        return ["README.md is missing"]
    refs = {target for _, target in doc_links(readme)}
    problems: list[str] = []
    previews = set()
    for svg in sheets():
        preview = preview_for(svg)
        if not preview.exists():
            problems.append(f"{svg.stem} has no preview; run generate_diagrams")
            continue
        previews.add(rel(preview))
    for missing in sorted(previews - refs):
        problems.append(f"{missing} is generated but not shown in README.md")
    return problems


#: How far below its label a title block value sits, at most.  The label is
#: drawn at the top of the cell and the value at the bottom, so the two are
#: less than a row apart; the next row's label is a whole row further down.
CELL_LABEL_DROP = 8.0


def drawing_no_cell(items, rules) -> tuple[str, float] | None:
    """The DRAWING NO cell's value and its room, read off the sheet itself.

    Found by the cell's own label rather than by position, and measured
    between the rules that were actually drawn rather than from the layout
    constants, so this cannot agree with a title block it is not looking at.
    That is the same rule the drafting library learned the hard way: reserve
    from the drawn geometry, not from a second calculation of it.

    None for a sheet with no title block at all -- the A4 drill templates,
    which carry their name in a header line instead.
    """
    labels = [b for b in items if b[4] == "DRAWING NO"]
    if not labels:
        return None
    label = labels[0]
    below = [b for b in items if abs(b[0] - label[0]) < 0.2
             and 0 < b[1] - label[1] < CELL_LABEL_DROP]
    if not below:
        return None
    value = min(below, key=lambda b: b[1])
    # The cell is bounded by the nearest vertical rule each side that spans
    # both the label and the value, which is to say the rules of its own row.
    spanning = [x for x, y0, y1 in rules if y0 <= label[1] and y1 >= value[3]]
    left = [x for x in spanning if x <= label[0]]
    right = [x for x in spanning if x >= value[2]]
    if not left or not right:
        return None
    return value[4], min(right) - max(left) - Sheet.CELL_PAD


def check_drawing_names() -> list[str]:
    """Every sheet's name is its own, fits its cell, and is on the sheet.

    The name is derived from the sheet's own file stem, which very nearly
    makes a collision impossible -- but ``slug`` is not injective, since
    ``rpi5``, ``rpi-5`` and ``rpi_5`` all give ``RPI-5``, so uniqueness is
    checked rather than assumed.  It is checked harder than that now that a
    family may have a name rule in ``FAMILY_NAME_RULES``, because a rule
    throws away more of the stem than ``slug`` does on purpose: a demo board
    sheet is named for the first revision it covers, so two sheets starting
    at one revision would take one name, and two rows of ``ACC_NAMES`` could
    be given the same value.  The set is small enough to answer outright, so
    it is answered rather than reasoned about.

    A name that is a *prefix* of another sheet's is reported the same way.
    Two such names are distinct strings, so the test above passes them, but
    nothing that quotes the shorter one can be read unambiguously: "work from
    the coordinates on TT-MP" points at a family rather than at a drawing
    when ``TT-MP-FIT`` is one of its sheets, and searching a set of
    documents for the shorter name returns every mention of the longer.  It
    was worse than ambiguous while the carry test below was a substring
    search: handing the bare family prefix back was ``drawing_name``'s first
    answer for the mounting plate, and deleting the title block from the
    plate's SVG left the check passing on the plate's *note* citing the
    fitting guide.  That hole is closed -- the cell is found by its label and
    compared exactly -- but the rule it taught is general, and the next name
    of that shape will not arrive from a bare prefix: ``tt_name`` strips the
    ``p`` separators, so a ``v3p2`` sheet is ``V32`` and a future ``v3p2p1``
    sheet would be ``V321``, which begins with it.  ``drawing_name``'s
    docstring makes producing no such name a rule; this is where the rule is
    enforced rather than asserted.

    Nor does derivation say the result fits.  The title block is a fixed
    165 mm wide whatever a family chooses to call its sheets, and the
    families with no rule are named for stems nobody is keeping short for
    this: ``FPGA-BUTTERSTICK`` is 34.33 mm of lettering at the ISO 3098
    minimum, the widest of those; the light pipe's sheet would
    have been ``FPGA-ARTY-ETHERNET-LIGHT-PIPE`` at 58.03 mm had it not
    been given a rule of its own, and is ``FPGA-LP-ARTY`` at 24.97 mm.
    Every name on a sheet with a title block fits the
    79.30 mm that cell leaves, and clears the 38.05 mm a quarter-width one
    would have left as well -- the closest, ``RPICAM-OVER-ACORN``, by
    0.35 mm, where before the
    mounting plate had a rule of its own the closest was 0.49 mm.
    ``Sheet._title_cell``
    refuses to draw a value that overruns its cell, so an overflow cannot
    reach paper -- but that refusal happens one sheet at a time, partway
    through a render, with the rest of the set unbuilt.  Here the whole set
    is answered at once, against the room the cell was actually drawn with.

    The properties are independent and each is reported on its own: a name
    that does not fit is a different defect from one the sheet does not
    carry, and a sheet can have both.

    The two A4 drill templates have no title block and so no cell to overrun.
    Their name goes in a header line whose width ``_fit_beside`` checks as it
    draws, and a title running into it would show up here anyway, in the
    overlap and word-gap tests every text element on every sheet goes through.
    """
    problems = []
    seen: dict[str, Path] = {}
    for svg in sheets():
        name = drawing_name_for(svg)
        if name in seen:
            problems.append(f"{name} names two sheets, {rel(seen[name])} and "
                            f"{rel(svg)}")
        for other, other_svg in seen.items():
            if other == name or not (other.startswith(name)
                                     or name.startswith(other)):
                continue
            short, long = sorted((name, other), key=len)
            paths = {name: svg, other: other_svg}
            problems.append(
                f"{short} names {rel(paths[short])} and is a prefix of "
                f"{long}, which names {rel(paths[long])}, so no test that "
                "reads a sheet can tell the two names apart")
        seen[name] = svg

        text = svg.read_text()
        items = boxes(text)
        cell = drawing_no_cell(items, vertical_rules(all_lines(text)))
        if cell is None:
            # No title block: the name is in the header line, as its own word.
            if not any(b[4] == name or b[4].startswith(f"{name} ")
                       for b in items):
                problems.append(f"{rel(svg)} has no title block and no header "
                                f"text carrying its drawing name, {name}")
            continue

        value, room = cell
        width = style.text_width(name, style.T_MIN, bold=True)
        if width > room:
            problems.append(
                f"{rel(svg)}: the drawing name {name} needs {width:.2f} mm of "
                f"the {room:.2f} mm in the DRAWING NO cell, at the ISO 3098 "
                "minimum lettering size")
        if value != name:
            problems.append(f"{rel(svg)}: the DRAWING NO cell reads {value!r}, "
                            f"not the sheet's own name, {name}")
    return problems


#: Not ours to resolve: an absolute URL, a mail address, a bare anchor into
#: the page itself.
FOREIGN = r"(?!https?://|mailto:|data:|//|#)"

#: A link to something in the repository, in both of the forms these
#: documents use: a Markdown ``[text](path)``, and the ``src=`` and ``href=``
#: of an HTML tag.  The preview grids are HTML tables -- Markdown gives no way
#: to set a column width -- so every path in every grid is of the second kind,
#: and a check that read only Markdown links read none of them.  The anchor,
#: if any, is not checked.
DOC_LINK_RE = re.compile(
    rf"\]\({FOREIGN}([^)\s]+)\)"
    rf'|(?:src|href)="{FOREIGN}([^"]+)"')


def doc_links(doc: Path) -> list[tuple[str, str]]:
    """Every in-repository link in *doc*, as (how it is written, its target).

    The target is repository-relative, since a link is written relative to
    the file it sits in and the two differ for every document but the root
    README.
    """
    out = []
    for markdown, html in DOC_LINK_RE.findall(doc.read_text()):
        written = markdown or html
        target = written.split("#", 1)[0]
        if not target:
            continue
        resolved = (doc.parent / target).resolve()
        try:
            out.append((written, str(resolved.relative_to(ROOT))))
        except ValueError:
            # A link that climbs out of the repository resolves on this
            # machine and nowhere else, so it is returned absolute and the
            # caller reports it rather than testing whether it happens to
            # exist here.
            out.append((written, str(resolved)))
    return out


def check_doc_links() -> list[str]:
    """Every relative link in every document resolves.

    The documentation is split one README per directory, so the documents
    link to each other constantly and each link is written relative to the
    file it sits in.  Moving a directory then breaks links in files that were
    not touched, which nothing else here would notice.

    Every ``*.md`` in the tree, and both kinds of link in each: this read only
    the root README's HTML and only Markdown links elsewhere, which left the
    preview grid in every family README and the two thumbnails on the adapter
    comparison page -- all of them HTML, all of them paths to files the build
    writes and renames -- checked by nothing at all.
    """
    problems = []
    for doc in sorted(ROOT.rglob("*.md")):
        if ".git" in doc.parts or "tmp" in doc.parts:
            continue
        for written, target in doc_links(doc):
            if Path(target).is_absolute():
                problems.append(f"{doc.relative_to(ROOT)} links to {written}, "
                                "which is outside the repository")
            elif not (ROOT / target).exists():
                problems.append(f"{doc.relative_to(ROOT)} links to {written}, "
                                "which does not exist")
    return problems


def main() -> int:
    paths = sheets()
    if not paths:
        raise SystemExit("no sheets found; run tools/generate_diagrams.py")

    total = 0
    for path in paths:
        svg = path.read_text()
        page_w = float(re.search(r'width="([\d.]+)mm"', svg).group(1))
        page_h = float(re.search(r'height="([\d.]+)mm"', svg).group(1))
        # The zone markings live in the strip between the trim line and the
        # drawing frame, by design, so the bound is the trim line.
        trim = style.TRIM_MARGIN
        items = boxes(svg)
        # Each with the margin it is allowed into the text's box.  A ruled
        # line gets half a millimetre, for a dimension's value sitting on its
        # own line; a shape's edge gets none, because nothing is meant to
        # touch the lettering, and at half a millimetre a "6.95" lying on
        # the light pipe's phantom jack in PR 29 passed.  Either way less
        # half the stroke: the ink reaches that far past the geometry.
        svg_lines = ([(at, segs, 0.5 - hw)
                      for at, segs, hw in _placed_lines(svg)]
                     + [(at, segs, -hw)
                        for at, segs, hw in _placed_outlines(svg)])
        white = discs(svg)
        rules = vertical_rules(all_lines(svg))

        problems: list[str] = []
        for i, a in enumerate(items):
            if a[5] < MIN_TEXT_MM:
                problems.append(f"text {a[4]!r} is {a[5]:.2f} mm, under the "
                                f"{MIN_TEXT_MM} mm floor")
            if a[0] < trim or a[2] > page_w - trim \
                    or a[1] < trim or a[3] > page_h - trim:
                problems.append(f"text {a[4]!r} at ({a[0]:.1f},{a[1]:.1f}) "
                                f"lies outside the drawing frame")
            for b in items[i + 1:]:
                ov = overlap(a, b)
                if ov > OVERLAP_TOL:
                    problems.append(
                        f"text {a[4]!r} and {b[4]!r} overlap by {ov:.2f} mm "
                        f"near ({max(a[0], b[0]):.1f},{max(a[1], b[1]):.1f})")
                    continue
                gap = side_gap(a, b, rules)
                if gap is not None and gap < MIN_WORD_GAP:
                    problems.append(
                        f"text {a[4]!r} and {b[4]!r} are {gap:.2f} mm apart "
                        f"and read as one word, near "
                        f"({max(a[0], b[0]):.1f},{max(a[1], b[1]):.1f})")
        for a in items:
            near = [d for d in white
                    if a[0] - d[3] <= d[1] <= a[2] + d[3]
                    and a[1] - d[3] <= d[2] <= a[3] + d[3]]
            for at, segs, tol in svg_lines:
                covers = [(cx, cy, r) for drawn, cx, cy, r in near
                          if drawn > at]
                # Summed over the element: a circle is many short chords,
                # none of them a millimetre long.
                run = sum(box_hits_line(a[:4], seg, tol=tol, covers=covers)
                          for seg in segs)
                if run > 1.0:
                    problems.append(
                        f"a line runs {run:.2f} mm through the text {a[4]!r} "
                        f"at ({a[0]:.1f},{a[1]:.1f})")
                    break
        # A balloon is opaque: it is a white disc with a digit in it, so
        # wherever its rim comes down on someone else's text it takes a bite
        # out of the word.  Its own digit is the text its centre is inside,
        # and is the one piece of text it is allowed to cover.
        for circle in balloons(svg):
            for a in items:
                if a[0] <= circle[0] <= a[2] and a[1] <= circle[1] <= a[3]:
                    continue
                bite = circle_bites_box(circle, a[:4])
                if bite > OVERLAP_TOL:
                    problems.append(
                        f"a balloon at ({circle[0]:.1f},{circle[1]:.1f}) "
                        f"covers {bite:.2f} mm of the text {a[4]!r} at "
                        f"({a[0]:.1f},{a[1]:.1f})")

        name = rel(path)
        if problems:
            total += len(problems)
            print(f"{name}: {len(problems)} problem(s)")
            for line in problems[:14]:
                print(f"    {line}")
            if len(problems) > 14:
                print(f"    ... and {len(problems) - 14} more")
        else:
            print(f"{name}: clean ({len(items)} text elements)")
    names = check_drawing_names()
    for line in names:
        print(f"names: {line}")
    total += len(names)
    readme = check_readme_previews() + check_doc_links()
    for line in readme:
        print(f"docs: {line}")
    total += len(readme)

    print(f"\n{total} problem(s) across {len(paths)} sheets")
    # A non-zero exit, so `make check` actually fails.  Printing the problems
    # and exiting 0 meant a build could go green with fifty collisions on it.
    return 1 if total else 0


if __name__ == "__main__":
    raise SystemExit(main())
