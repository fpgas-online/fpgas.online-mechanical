#!/usr/bin/env python3
"""Write ``BP-ARTY`` as a STEP assembly, checked, and draw it from three sides;
then the same plate for each bare Raspmod, checked and drawn but not written.

The bare boards' plates have no sheet: ``design.plate_for`` builds each in
memory, and only their pictures are wanted, so no STEP is written for them.

The solids are ``assembly.py``'s, built from the same boxes the sheet and
``verify.py`` read.  Before anything is written the model is checked: no
two solids share any volume, except where one is meant to be inside
another -- a pin in its own body, a plug's pins in a host socket, the Pi's
pins in the adapter's socket -- and those meetings are checked to be real,
each plug's pins reaching into a host body and the Pi's pins into the
socket.  A plug landing beside the hosts instead of in one, or the fan
plug a tenth too tall, fails here, where the sheet would only look
slightly wrong; that each plug is in ITS host, and not a neighbour's, is
``verify.py``'s check, from the same boxes.

The STEP is an assembly, each part a named and coloured node, so that a
viewer shows which solid is what; ``reproducible.normalise_step`` settles
the colour block OpenCascade writes in hash order.  The three views are
shaded pictures of the same solids, each part in its colour, drawn by
``tools/render_solids.py`` without a GPU so that a rebuild gives the same
bytes: the page and the visible edges come from OpenCascade's hidden-line
projection of the view, exported as SVG, and the shading is a depth buffer
in numpy over a fixed mesh; the SVGs are working files under ``tmp/`` and
the PNGs are what is kept.  Looking down on the plate; from its right-hand
end, the way the sheet's elevation looks, so the Pi, the adapter and the
Arty read left to right with their heights; and from the front left
corner, above.

Run: uv run --no-project --with cadquery --with pillow --with numpy python base_plates/export_step.py
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from base_plates import assembly as A  # noqa: E402
from base_plates import plates as P  # noqa: E402
from base_plates.design import plate_for  # noqa: E402
from base_plates.stacks import DIRECT, SMT, THT, Stack  # noqa: E402
from tools import reproducible  # noqa: E402
from tools.render_solids import render  # noqa: E402

OUT = ROOT / "base_plates" / "output"
RENDERS = OUT / "renders"
#: The projections before they are rastered: not kept, see the module note.
WORK = ROOT / "tmp" / "renders"

#: The three views: name, the direction the viewer looks FROM, which way of
#: the model is up the page, and the picture's width in pixels.  Above:
#: down on the plate with its X to the right and Y up, the data modules'
#: frame.  Side: from +X, as the sheet's elevation
#: (``tools/drafting/baseplate_sheet.py``), the plate's Y left to right and
#: Z up; wider, since it is seven times as long as it is tall.  Angled:
#: from in front (-Y), to the left (-X) and above.  2400 pixels across the
#: plate makes a 0.64 pin ten pixels wide.
VIEWS = (
    ("above", (0.0, 0.0, 1.0), (0.0, 1.0, 0.0), 2400),
    ("side", (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), 4800),
    ("angled", (-1.0, -1.4, 1.0), (0.0, 0.0, 1.0), 3000),
)
VIEW_MARGIN = 40

#: Pairs of part groups that are meant to share volume: a pin inside the
#: body it is moulded into, a plug's pins in the host socket they are pushed
#: into, the Pi's pins in the adapter's socket.  Any other overlap is a bug.
MAY_OVERLAP = frozenset({
    frozenset({"pi-pins", "pi-header"}),
    frozenset({"pi-pins", "adapter-socket"}),
    frozenset({"plug-pins", "plug-body"}),
    frozenset({"plug-pins", "host-body"}),
    frozenset({"host-tails", "host-body"}),
})

#: How far a plug's pin has to reach into its host, and a Pi pin into the
#: adapter's socket, for the joint to count as made.
PLUG_REACH = 4.0
SOCKET_REACH = 3.0
#: How close a standoff has to come to a board it carries to count as on it.
TOUCH = 1e-6


# ---------------------------------------------------------------------------
# The check
# ---------------------------------------------------------------------------

def apart(x, y) -> bool:
    """Whether two bounding boxes are clear of each other."""
    return (x.xmax <= y.xmin or y.xmax <= x.xmin or x.ymax <= y.ymin or y.ymax <= x.ymin
            or x.zmax <= y.zmin or y.zmax <= x.zmin)


def overlaps(parts: list[A.Part]) -> list[str]:
    """Every pair of parts that share volume and are not meant to."""
    bad = []
    bbs = [p.shape.BoundingBox() for p in parts]
    for i, a in enumerate(parts):
        for j in range(i + 1, len(parts)):
            b = parts[j]
            if frozenset({a.group, b.group}) in MAY_OVERLAP or apart(bbs[i], bbs[j]):
                continue
            vol = a.shape.intersect(b.shape).Volume()
            if vol > 1e-6:
                bad.append(f"{a.name} and {b.name} share {vol:.3f} mm3")
    return bad


def joints(parts: list[A.Part], st: Stack) -> list[str]:
    """The meetings the plate exists to make: each must be a real overlap."""
    by_group: dict[str, list[A.Part]] = {}
    for p in parts:
        by_group.setdefault(p.group, []).append(p)
    bad = []
    pin_area = A.PIN * A.PIN
    for pins in by_group["plug-pins"]:
        reach = sum(pins.shape.intersect(h.shape).Volume() for h in by_group["host-body"])
        if reach < 12 * pin_area * PLUG_REACH:
            bad.append(f"{pins.name} reach {reach:.2f} mm3 into the hosts, "
                       f"less than {PLUG_REACH} mm of each pin")
    (socket,) = by_group["adapter-socket"]
    inside = sum(pins.shape.intersect(socket.shape).Volume() for pins in by_group["pi-pins"])
    if inside < 40 * pin_area * SOCKET_REACH:
        bad.append(f"the Pi's pins reach {inside:.2f} mm3 into the adapter's socket, "
                   f"less than {SOCKET_REACH} mm of each pin")
    # An adapter with holes stands on standoffs from the Pi: each must meet
    # both boards, touching and no more, which the overlap check sees to.
    # One under each of the adapter's holes, so that none is missed: the
    # direct board has none, the bare boards two.
    (pi_board,) = by_group["pi-board"]
    (adapter,) = by_group["adapter-board"]
    under = [s for s in by_group.get("standoff", []) if s.name.startswith("Adapter standoff")]
    if len(under) != len(st.adapter.holes):
        bad.append(f"{len(under)} standoffs under the adapter, "
                   f"for its {len(st.adapter.holes)} holes")
    for s in under:
        for board in (pi_board, adapter):
            gap = s.shape.distance(board.shape)
            if gap > TOUCH:
                bad.append(f"{s.name} stands {gap:.3f} clear of {board.name}")
    return bad


# ---------------------------------------------------------------------------
# Writing it out
# ---------------------------------------------------------------------------

def write_step(parts: list[A.Part], path: Path) -> None:
    """The parts as a STEP assembly, each a named, coloured node.

    OpenCascade writes the colours in the order of a hash map, which
    differs from one process to the next; ``reproducible.normalise_step``
    settles that block into a fixed order, so the file is the same twice.
    """
    import cadquery as cq
    asm = cq.Assembly(name=path.stem)
    for p in parts:
        asm.add(p.shape, name=p.name, color=cq.Color(*p.color))
    asm.export(str(path))
    reproducible.normalise_step(path, name=path.stem)


def view_frame(look_from, up):
    """The page's right, up and toward-the-viewer axes, in the model's frame.

    A viewer looking along -d with *up* up sees ``up x d`` to their right.
    """
    import cadquery as cq
    d = cq.Vector(*look_from).normalized()
    u = cq.Vector(*up)
    u = (u - d * u.dot(d)).normalized()          # up, square to the view
    r = u.cross(d).normalized()                  # the viewer's right
    return r, u, d


def project(shape, path: Path, r, u, d, width: int) -> Path:
    """*shape*'s visible edges as seen in the frame (r, u, d), as an SVG.

    OpenCascade's projector takes only the viewing direction and picks the
    page's X for itself (``gp_Ax2`` from one direction), so the model is
    turned about the viewing direction first, until what should be the
    page's right lies along the X the projector will pick.  The page's
    coordinates then come out as (p . r, p . u), which is what the shaded
    render of the same view draws in.
    """
    import cadquery as cq
    from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
    ax = gp_Ax2(gp_Pnt(), gp_Dir(d.x, d.y, d.z))
    px = cq.Vector(ax.XDirection().X(), ax.XDirection().Y(), ax.XDirection().Z())
    # The turn about d that takes r onto px; u then lands on the projector's
    # Y, both frames being right-handed about d.
    angle = math.degrees(math.atan2(r.cross(px).dot(d), r.dot(px)))
    turned = shape.rotate(cq.Vector(0, 0, 0), cq.Vector(d.x, d.y, d.z), angle)
    cq.exporters.export(cq.Workplane("XY").newObject([turned]), str(path), "SVG",
                        opt={"width": width, "height": None,
                             "marginLeft": VIEW_MARGIN, "marginTop": VIEW_MARGIN,
                             "projectionDir": (d.x, d.y, d.z),
                             "showAxes": False, "showHidden": False,
                             "strokeWidth": -1.0})
    return path


def assemble(plate, st: Stack, step: bool) -> None:
    """Build *plate*'s assembly on *st*, check it, and draw it; the STEP too
    if *step*.  Everything it writes is named by the plate's key."""
    parts = A.build(plate, st)
    bad = overlaps(parts) + joints(parts, st)
    if bad:
        raise SystemExit(f"{plate.key}: the assembly does not fit together:\n  "
                         + "\n  ".join(bad))
    print(f"{plate.key}: {len(parts)} parts, none overlapping where they should not, "
          "the plugs in the hosts and the Pi's pins in the socket")

    whole = A.compound(p.shape for p in parts)
    if step:
        OUT.mkdir(parents=True, exist_ok=True)
        path = OUT / f"{plate.key}.step"
        write_step(parts, path)
        bb = whole.BoundingBox()
        print(f"{path.relative_to(ROOT)}: x {bb.xmin:.2f}..{bb.xmax:.2f}, "
              f"y {bb.ymin:.2f}..{bb.ymax:.2f}, z {bb.zmin:.2f}..{bb.zmax:.2f} mm")

    RENDERS.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    for name, look_from, up, width in VIEWS:
        r, u, d = view_frame(look_from, up)
        svg = project(whole, WORK / f"{plate.key}-{name}.svg", r, u, d, width)
        png = render([(p.shape, p.color) for p in parts], svg,
                     (r.x, r.y, r.z), (u.x, u.y, u.z), (d.x, d.y, d.z),
                     RENDERS / f"{plate.key}-{name}.png")
        print(f"{png.relative_to(ROOT)}: seen from {look_from}")


def main() -> None:
    # The committed plate on the direct Raspmod, with its STEP; then the
    # two bare boards' plates, built in memory, drawn only (see the module
    # note).
    for plate, st, step in ((P.PLATES["arty-pi"], DIRECT, True),
                            (plate_for(THT), THT, False),
                            (plate_for(SMT), SMT, False)):
        assemble(plate, st, step)


if __name__ == "__main__":
    main()
