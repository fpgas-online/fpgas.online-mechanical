"""``BP-ARTY`` built up as solids, from the same boxes the sheet is drawn from.

The sheet proves the plate in two dimensions: the plan says where each part
is and the elevation says how high, and ``verify.py`` checks both from the
same boxes.  What neither shows is the whole stack at once -- the Pi on its
standoffs, the adapter on the Pi's header, the Arty in its cups, and the
three plugs reaching over into the Arty's hosts -- which is what somebody
asks to see before they drill a plate.  So the same boxes are built as
solids here, the Pi, the adapter and the Arty each only as far as what the
plate has to clear or meet:

* the plate, its holes drilled, and the four printed cups;
* the Pi at position A: its PCB with its six holes, on four hex standoffs,
  its 40-pin header with every pin and the pin-1 corner chamfered, and
  what stands tall on it -- the Ethernet jack, the two USB stacks and the
  fan connector with a plug in it, the part that just clears the adapter;
* the adapter: its PCB with the Pi's pins coming up through it, the socket
  under it, and the three right-angle plugs, each pin bent from its leg on
  the adapter out past the edge; a bare board (``stacks.THT``, ``SMT``) cut
  to its own outline, on two standoffs from the Pi at its mounting holes,
  and the THT one's plugs hanging under it;
* the Arty, a half turn round: its PCB on its four rubber feet, the four
  host sockets with their pin tails, the Ethernet jack and the micro-USB.

No chips, no other connectors: a box here is something the plate's geometry
depends on, and nothing else is drawn, so that what is drawn can be checked.
Every position and height is ``plates.py``'s, the connectors' figures are
``design.py``'s and ``stack.py``'s, and the Pi's and the Arty's tall parts
come from their own data modules; nothing is typed in here but how thick a
pin is, how wide a standoff, and the hole a pin comes up through.

Each part is named, for the STEP, and put in a group, for the check in
``export_step.py`` that says which groups may share volume.  Where a frame
is turned -- the adapter and the Arty are each a half turn to the plate --
the turn is checked against a point both frames know, not assumed.
"""

from __future__ import annotations

import math

from base_plates import design as D
from base_plates import plates as P
from base_plates.model import Box
from base_plates.stack import PI_HEADER_BODY, PI_HEADER_H
from base_plates.stacks import DIRECT, Stack
from fpga.boards import BOARDS as FPGA
from raspberry_pi.boards import BOARDS as RPI
from tools.layout import drawing_name

#: The Pi position the model puts the Pi at.
POSITION = "A"

#: A header pin: 0.64 square, every 2.54 header's.
PIN = 0.64
PITCH = 2.54
#: A hex standoff's across-flats, the usual for M2.5.
STANDOFF_AF = 5.0
#: The hole in the adapter's PCB that a Pi pin comes up through: its board
#: file's plated holes, which the socket's maker draws 1.20 (see the design
#: note, docs/superpowers/specs/2026-09-29-raspmod-direct-base-plates-design.md).
ADAPTER_PIN_HOLE = 1.2
#: The chamfer that marks the pin-1 corner of the Pi's header body.
PIN1_CHAMFER = 1.0
#: How far a cutter runs past what it cuts, so no face is left coincident.
OVER = 1.0

#: What each part is coloured, in the STEP and in the shaded views, as RGB
#: in 0..1: what the real thing looks like, so that the picture reads as
#: the assembly and not as a diagram of it.
#: The plate as bare aluminium (acrylic would be whatever was bought); the
#: cups in a print filament's orange, the colour the sheet's made parts
#: are set apart by.  The Pi's PCB the green Raspberry Pi make it; the
#: Arty's white, which is what Digilent's product photo of the A7 shows,
#: white mask and black silk, not the dark red of their older boards; the
#: adapter's purple, which no board here is, so that it stands out from
#: the Pi it lies on -- its maker has not said what it will be.
#: Connector bodies black plastic, pins gold, standoffs brass, the rubber
#: feet near-black, metal connector shells the tin-plated steel they are,
#: the fan connector the white nylon of a JST SH, and the pin-1 mark white
#: so that it reads on the black header.
ALUMINIUM = (0.72, 0.73, 0.75)
#: No channel of any colour times 255 lands on a half: the README's key
#: quotes each as a hex triple, and a half would round one way in numpy
#: and another in a reader's head.
PRINT_ORANGE = (0.93, 0.45, 0.11)
PI_GREEN = (0.12, 0.42, 0.22)
ARTY_WHITE = (0.93, 0.93, 0.89)
ADAPTER_PURPLE = (0.38, 0.18, 0.52)
BLACK_PLASTIC = (0.12, 0.12, 0.12)
GOLD = (0.85, 0.68, 0.20)
BRASS = (0.78, 0.62, 0.31)
RUBBER = (0.22, 0.22, 0.22)
TIN = (0.74, 0.76, 0.78)
WHITE_NYLON = (0.92, 0.92, 0.86)
WHITE = (0.96, 0.96, 0.96)


class Part:
    """One solid of the assembly: named, in a group the overlap rule reads,
    and coloured."""

    def __init__(self, name: str, group: str, shape, color: tuple[float, float, float]):
        self.name, self.group, self.shape, self.color = name, group, shape, color


# ---------------------------------------------------------------------------
# Primitives
# ---------------------------------------------------------------------------

def box(x0, x1, y0, y1, z0, z1):
    import cadquery as cq
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def from_box(b: Box):
    return box(b.x0, b.x1, b.y0, b.y1, b.z0, b.z1)


def cylinder(x, y, z0, z1, dia):
    import cadquery as cq
    return cq.Solid.makeCylinder(dia / 2, z1 - z0, cq.Vector(x, y, z0))


def slab(x0, x1, y0, y1, z0, z1, radius: float):
    """A board: a box with its vertical corners rounded."""
    import cadquery as cq
    wp = (cq.Workplane("XY", origin=((x0 + x1) / 2, (y0 + y1) / 2, z0))
          .rect(x1 - x0, y1 - y0).extrude(z1 - z0))
    if radius > 0:
        wp = wp.edges("|Z").fillet(radius)
    return wp.val()


def outline_solid(spec, to_plate, z0: float, z1: float):
    """*spec*'s board outline, placed on the plate by *to_plate* and standing
    from *z0* to *z1*.

    The outline's edges are walked in their order, which for a board read
    with mounting holes is one closed loop, counter-clockwise: a line to its
    end, an arc by its radius, the side its centre is on from ``ccw`` (a
    counter-clockwise arc bulges to the right of its chord, which
    ``radiusArc`` takes as a negative radius).  No board here has an arc
    past a half turn, and ``radiusArc`` cannot draw one, so a large arc is
    refused rather than drawn short.  *to_plate* must be a proper motion --
    the half turn is -- or the loop would come out clockwise.
    """
    import cadquery as cq
    edges = spec.outline.edges
    first = edges[0][1:3]
    wp = cq.Workplane("XY", origin=(0, 0, z0)).moveTo(*to_plate(*first))
    at = first
    for e in edges:
        kind, x1, y1, x2, y2 = e[:5]
        if (x1, y1) != at:
            raise SystemExit(f"{spec.key}: an edge starts at ({x1}, {y1}), "
                             f"not where the last ended, {at}")
        if kind == "line":
            wp = wp.lineTo(*to_plate(x2, y2))
        elif kind == "arc":
            r, large_arc, ccw = e[5:8]
            if large_arc:
                raise SystemExit(f"{spec.key}: an arc from ({x1}, {y1}) runs past a half turn")
            wp = wp.radiusArc(to_plate(x2, y2), -r if ccw else r)
        else:
            raise SystemExit(f"{spec.key}: an outline edge of kind {kind!r}")
        at = (x2, y2)
    if at != first:
        raise SystemExit(f"{spec.key}: the outline ends at {at}, not at its start {first}")
    return wp.close().extrude(z1 - z0).val()


def drilled(shape, holes):
    """*shape* with a cylinder cut through it at each (x, y, dia)."""
    bb = shape.BoundingBox()
    for x, y, dia in holes:
        shape = shape.cut(cylinder(x, y, bb.zmin - OVER, bb.zmax + OVER, dia))
    return shape


def hex_prism(cx, cy, z0, z1, across_flats):
    import cadquery as cq
    return (cq.Workplane("XY", origin=(cx, cy, z0))
            .polygon(6, across_flats / math.cos(math.pi / 6)).extrude(z1 - z0).val())


def pin_y(cx, z, y0, y1):
    """A pin lying along Y, centred on (cx, z)."""
    return box(cx - PIN / 2, cx + PIN / 2, y0, y1, z - PIN / 2, z + PIN / 2)


def pin_z(cx, cy, z0, z1):
    """A pin standing along Z, centred on (cx, cy)."""
    return box(cx - PIN / 2, cx + PIN / 2, cy - PIN / 2, cy + PIN / 2, z0, z1)


def compound(shapes):
    import cadquery as cq
    return cq.Compound.makeCompound(list(shapes))


def columns(x0: float, x1: float, n: int) -> list[float]:
    """*n* pin columns on the pitch, centred between *x0* and *x1*."""
    cx = (x0 + x1) / 2
    return [cx + (i - (n - 1) / 2) * PITCH for i in range(n)]


# ---------------------------------------------------------------------------
# The parts
# ---------------------------------------------------------------------------

def boxes(plate, label: str, position: str | None = None) -> list[Box]:
    return [b for b in plate.boxes if b.label == label
            and (position is None or b.position == position)]


def one(plate, label: str, position: str | None = None) -> Box:
    found = boxes(plate, label, position)
    if len(found) != 1:
        raise SystemExit(f"{plate.key}: {len(found)} boxes labelled {label!r}, not one")
    return found[0]


def plate_parts(plate) -> list[Part]:
    o = plate.spec.outline
    shape = slab(0.0, o.width, 0.0, o.height, -o.thickness, 0.0, o.corner_radius)
    shape = drilled(shape, [(h.x, h.y, h.dia) for h in plate.spec.holes])
    # A plate built in memory for a bare board has no sheet, so no drawing
    # name: it goes by its key.
    name = drawing_name("base-plates", plate.key) if plate.key in P.PLATES else plate.key
    parts = [Part(f"Base plate {name}", "plate", shape, ALUMINIUM)]
    # Each cup: its ledge and the two walls standing on it, one solid, with
    # the hole the M3 screw cuts its thread in.
    cups = boxes(plate, "Cup")
    walls = boxes(plate, "Cup wall")
    screws = [h for h in plate.spec.holes if h.kind == "cup"]
    for n, cup in enumerate(cups, 1):
        shape = from_box(cup)
        mine = [w for w in walls if w.x0 >= cup.x0 and w.x1 <= cup.x1
                and w.y0 >= cup.y0 and w.y1 <= cup.y1]
        if len(mine) != 2:
            raise SystemExit(f"a cup at ({cup.x0}, {cup.y0}) has {len(mine)} walls, not two")
        for w in mine:
            shape = shape.fuse(from_box(w))
        screw = [h for h in screws if cup.x0 < h.x < cup.x1 and cup.y0 < h.y < cup.y1]
        if len(screw) != 1:
            raise SystemExit(f"a cup at ({cup.x0}, {cup.y0}) has {len(screw)} screw holes, not one")
        shape = shape.cut(cylinder(screw[0].x, screw[0].y, cup.z0 - OVER, cup.z1 + OVER,
                                   P.CUP_SCREW_HOLE))
        parts.append(Part(f"Cup {n}", "cup", shape.clean(), PRINT_ORANGE))
    return parts


def pi_parts(plate) -> tuple[list[Part], list[float], tuple[float, float]]:
    """The Pi's parts, and its header's pin columns and rows on the plate."""
    pi = RPI["rpi5"]
    board = one(plate, "Raspberry Pi", POSITION)
    label, ox, oy = next(p for p in plate.pi_positions if p[0].startswith(POSITION))
    # The Pi lies unturned on the plate: its own frame is the plate's,
    # moved to its origin.  Checked against its box.
    if (round(ox, 2), round(oy, 2)) != (board.x0, board.y0) or \
            (round(ox + pi.outline.width, 2), round(oy + pi.outline.height, 2)) != (board.x1, board.y1):
        raise SystemExit("the Pi's position is not the lower-left corner of its box")

    def at(x, y):
        return (ox + x, oy + y)

    shape = slab(board.x0, board.x1, board.y0, board.y1, board.z0, board.z1,
                 pi.outline.corner_radius)
    shape = drilled(shape, [(*at(h.x, h.y), h.dia) for h in pi.holes])
    parts = [Part(pi.title, "pi-board", shape, PI_GREEN)]
    standoffs = [b for b in plate.boxes if b.kind == "standoff" and b.position == POSITION]
    if len(standoffs) != 4:
        raise SystemExit(f"{len(standoffs)} Pi standoffs at position {POSITION}, not four")
    for n, b in enumerate(standoffs, 1):
        parts.append(Part(f"Pi standoff {n}", "standoff",
                          hex_prism(b.cx, b.cy, b.z0, b.z1, STANDOFF_AF), BRASS))
    # The header: its body with the pin-1 corner chamfered, and 40 pins.
    # Pin 1 is the first pin of the inner row, at the body's low-X, low-Y
    # corner on this plate; design.py's own reading of the drawing agrees.
    g = one(plate, "Pi 40-pin header", POSITION)
    xs = columns(g.x0, g.x1, 20)
    ys = (g.cy - PITCH / 2, g.cy + PITCH / 2)
    p1, _ = D.pi_header_pins(pi)
    if (round(xs[0], 2), round(ys[0], 2)) != tuple(round(v, 2) for v in at(*p1)):
        raise SystemExit(f"pin 1 at {at(*p1)} is not the header box's first inner pin ({xs[0]}, {ys[0]})")
    import cadquery as cq
    body = (cq.Workplane("XY", origin=(g.cx, g.cy, g.z0))
            .rect(g.x1 - g.x0, g.y1 - g.y0).extrude(PI_HEADER_BODY)
            .edges("|Z").edges("<X").edges("<Y").chamfer(PIN1_CHAMFER).val())
    parts.append(Part("Pi 40-pin header", "pi-header", body, BLACK_PLASTIC))
    # The mark: a white prism filling the chamfer's notch, the body's full
    # height, clear of pin 1 (whose near edge is further in than the notch).
    mark = (cq.Workplane("XY", origin=(0, 0, g.z0))
            .polyline([(g.x0, g.y0), (g.x0 + PIN1_CHAMFER, g.y0), (g.x0, g.y0 + PIN1_CHAMFER)])
            .close().extrude(PI_HEADER_BODY).val())
    parts.append(Part("Pi header pin 1 mark", "pi-pin1-mark", mark, WHITE))
    pins_top = g.z0 + PI_HEADER_H
    if round(pins_top, 2) != g.z1:
        raise SystemExit(f"the header box stands {g.z1 - g.z0} tall, not {PI_HEADER_H}")
    # Pin 1 is its own part, white like the mark: the body is under the
    # adapter in every view, and the pins' tips are what shows through it.
    pins = [pin_z(x, y, g.z0, pins_top) for y in ys for x in xs]
    parts.append(Part("Pi header pin 1", "pi-pins", pins[0], WHITE))
    parts.append(Part("Pi header pins 2-40", "pi-pins", compound(pins[1:]), GOLD))
    # What stands tall on the Pi, from its drawing: USB and Ethernet in
    # their shells, and the fan connector with a plug in it.
    for label, x0, y0, x1, y1, z in D.pi_tall_parts(pi):
        (bx0, by0), (bx1, by1) = at(x0, y0), at(x1, y1)
        parts.append(Part(f"Pi {label}", "pi-tall",
                          box(bx0, bx1, by0, by1, board.z1, board.z1 + z),
                          WHITE_NYLON if label.startswith("Fan") else TIN))
    return parts, xs, ys


def adapter_parts(plate, st: Stack, pin_xs, pin_ys, pi_top: float) -> list[Part]:
    """The adapter on *st*: its board, the standoffs to the Pi under its
    holes if it has any, its socket, and its three plugs, on it or under it.
    """
    a = one(plate, st.label, POSITION)

    def to_plate(x, y):
        # The adapter is a half turn to the plate: its (x, y) lands at
        # (a.x1 - x, a.y1 - y).  Checked: its socket's pin 1 is over the Pi's.
        return (a.x1 - x, a.y1 - y)

    want = tuple(round(v, 2) for v in to_plate(*st.pi_pin1))
    if want != (round(pin_xs[0], 2), round(pin_ys[0], 2)):
        raise SystemExit(f"the adapter's pin 1 lands at {want}, the Pi's is at ({pin_xs[0]}, {pin_ys[0]})")
    holes = [(x, y, ADAPTER_PIN_HOLE) for y in pin_ys for x in pin_xs]
    if st.adapter.holes:
        # A board with mounting holes is cut to its own outline, which is
        # not a rectangle: the bare boards step in at the Pi's USB end, and
        # the SMT one is notched for the PoE header.  Checked: it fills its
        # box, which the plate drew from the outline's width and height.
        shape = outline_solid(st.adapter, to_plate, a.z0, a.z1)
        bb = shape.BoundingBox()
        if (round(bb.xmin, 2), round(bb.xmax, 2), round(bb.ymin, 2), round(bb.ymax, 2)) != \
                (a.x0, a.x1, a.y0, a.y1):
            raise SystemExit(f"{st.label}: the outline spans x {bb.xmin:.2f}..{bb.xmax:.2f}, "
                             f"y {bb.ymin:.2f}..{bb.ymax:.2f}, not its box")
        holes += [(*to_plate(h.x, h.y), h.dia) for h in st.adapter.holes]
    else:
        shape = slab(a.x0, a.x1, a.y0, a.y1, a.z0, a.z1, st.adapter.outline.corner_radius)
    shape = drilled(shape, holes)
    parts = [Part(a.label, "adapter-board", shape, ADAPTER_PURPLE)]
    # The standoffs between the adapter's holes and the Pi: from the Pi's
    # top face to the adapter's underside, which is the socket's top.
    for h in st.adapter.holes:
        hx, hy = to_plate(h.x, h.y)
        parts.append(Part(f"Adapter standoff {h.label}", "standoff",
                          hex_prism(hx, hy, pi_top, a.z0, STANDOFF_AF), BRASS))
    # The plate's socket box is the footprint's courtyard, the keep-out.
    # Where standoffs stand beside it, the socket is drawn as its body, the
    # courtyard less its margins (``Stack.socket_court``), since that is
    # what a standoff has to clear.  The direct board has nothing beside
    # it, and its committed STEP keeps the courtyard.
    s = one(plate, "Adapter socket, on the Pi's header", POSITION)
    if st.adapter.holes:
        mx, my = st.socket_court
        shape = box(s.x0 + mx, s.x1 - mx, s.y0 + my, s.y1 - my, s.z0, s.z1)
    else:
        shape = from_box(s)
    parts.append(Part("Adapter socket J1", "adapter-socket", shape, BLACK_PLASTIC))
    # Each plug: the body, and twelve pins.  A pin leaves the adapter at its
    # leg row, bends at its row's height and runs out past the edge to the
    # tip the pins box gives.  The near leg bends nearer the board, as the
    # right-angle header has it: to the lower row when the plug stands on
    # the adapter, to the upper when it hangs under.
    plugs = [b for b in plate.boxes if b.label.startswith("Plug ") and "pins" not in b.label
             and b.position == POSITION]
    if len(plugs) != 3:
        raise SystemExit(f"{len(plugs)} plugs, not three")
    for body in plugs:
        parts.append(Part(f"{body.label} body", "plug-body", from_box(body), BLACK_PLASTIC))
        field = one(plate, f"{body.label} pins", POSITION)
        legs = (body.y0 - D.PLUG_LEG_TO_BODY, body.y0 - D.PLUG_LEG_TO_BODY - PITCH)
        rows = tuple(reversed(body.rows)) if st.plugs_under else body.rows
        pins = []
        for leg_y, row_z in zip(legs, rows):
            for x in columns(field.x0, field.x1, 6):
                if st.plugs_under:
                    pins.append(pin_z(x, leg_y, row_z - PIN / 2, a.z0))
                else:
                    pins.append(pin_z(x, leg_y, a.z1, row_z + PIN / 2))
                pins.append(pin_y(x, row_z, leg_y - PIN / 2, field.y1))
        parts.append(Part(f"{body.label} pins", "plug-pins", compound(pins), GOLD))
    return parts


def arty_parts(plate) -> list[Part]:
    arty = FPGA["arty-a7"]
    board = one(plate, arty.title)
    if (round(board.x1 - board.x0, 2), round(board.y1 - board.y0, 2)) != \
            (arty.outline.width, arty.outline.height):
        raise SystemExit("the Arty's box is not the Arty's size")

    def at(x, y):
        # A half turn round on the plate, as verify.py's host_centres reads it.
        return (board.x1 - x, board.y1 - y)

    shape = slab(board.x0, board.x1, board.y0, board.y1, board.z0, board.z1,
                 arty.outline.corner_radius)
    parts = [Part(arty.title, "arty-board", shape, ARTY_WHITE)]
    for n, f in enumerate(boxes(plate, "Rubber foot"), 1):
        parts.append(Part(f"Arty foot {n}", "foot",
                          cylinder(f.cx, f.cy, f.z0, f.z1, f.x1 - f.x0), RUBBER))
    # The hosts: a body HOST_SOCKET_DEPTH deep from its face, and twelve
    # tails from the back of the body down into the board at the pin field,
    # the lower row to the nearer field row.
    for h in arty.pmods:
        b = one(plate, f"Pmod host {h.label}")
        face, back = b.y0, b.y0 + D.HOST_SOCKET_DEPTH
        body = box(b.x0, b.x1, face, back, b.z0, b.z1)
        parts.append(Part(f"Arty host {h.label} body", "host-body", body, BLACK_PLASTIC))
        fx, fy = at(h.cx, h.cy)
        # The drawing's body outline is centred on its field to a few
        # hundredths, which is the rounding of its figures.
        if abs(fx - b.cx) > 0.05:
            raise SystemExit(f"host {h.label}'s field is {fx - b.cx:+.2f} off its body")
        rows_y = sorted((fy - PITCH / 2, fy + PITCH / 2))
        if rows_y[0] < back:
            raise SystemExit(f"host {h.label}'s pin field is inside its body")
        tails = []
        for row_y, row_z in zip(rows_y, b.rows):
            for x in columns(fx, fx, 6):
                tails.append(pin_y(x, row_z, back - PIN / 2, row_y + PIN / 2))
                tails.append(pin_z(x, row_y, board.z1, row_z + PIN / 2))
        parts.append(Part(f"Arty host {h.label} tails", "host-tails", compound(tails), GOLD))
    for designator, label, x0, y0, x1, y1, z, _ in P.ARTY_PARTS:
        (px0, py0), (px1, py1) = at(x0, y0), at(x1, y1)
        parts.append(Part(f"Arty {designator}", "arty-tall",
                          box(min(px0, px1), max(px0, px1), min(py0, py1), max(py0, py1),
                              board.z1, board.z1 + z), TIN))
    return parts


def build(plate, st: Stack = DIRECT) -> list[Part]:
    """Every part of *plate*'s assembly on the adapter *st*, the Pi at
    POSITION."""
    parts = plate_parts(plate)
    pi, xs, ys = pi_parts(plate)
    parts += pi
    pi_top = one(plate, "Raspberry Pi", POSITION).z1
    parts += adapter_parts(plate, st, xs, ys, pi_top)
    parts += arty_parts(plate)
    return parts
