#!/usr/bin/env python3
"""Generate the Raspmod data modules in ``accessories/`` from KiCad.

The Raspmod -- Pat Deegan's "TT Demoboard To Raspi", a frontplate that puts a
Tiny Tapeout demoboard's three Pmod ports on a Raspberry Pi ribbon cable --
is the one accessory with a machine-readable source: its KiCad board file is
published.  So its outline, its six 2x6 headers, its 40-way ribbon header and
its pin map are read from that file at a pinned commit, the way the Tiny
Tapeout and FPGA sheets are made.  The Digilent Pmod HAT Adapter and the PoE
splitters stay hand-curated in ``parts.py``, because nothing machine-readable
exists for them.

The direct variant is the same board altered, on a branch of a fork, to sit
on the Pi's header and lie flat beside the FPGA board: the ribbon header is
an SMT socket on the underside, the three underside plugs are right-angle
headers on top, and the board is 10 mm shorter.  It is read the same way,
from the fork at its own pinned commit, into ``raspmod_direct.py``.

The two bare boards are that adapter reduced to its mechanics, on another
branch of the fork: the Pi socket, the three right-angle plugs and two M2.5
mounting holes, with no nets, no tracks and no host sockets.  One has a
through-hole socket and its plugs underneath, the other the SMT socket and
its plugs on top.  They are read into ``raspmod_tht.py`` and
``raspmod_smt.py``, and as they carry no nets those modules carry no port
map.

The pin map comes from the same file as the geometry: KiCad writes each pad's
net name into the board, so the table in ``raspmod-vs-pmod-hat.md`` and the
positions on the Raspmod sheet cannot disagree about which header is
which.

The sources are expected under ``tmp/src``; ``make fetch`` clones them.

Run: uv run --no-project python accessories/extract.py
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tools import kicad_extract, kicad_pcb  # noqa: E402
from tools.kicad_extract import one  # noqa: E402
from tools.kicad_pcb import child, children  # noqa: E402

SRC = ROOT / "tmp" / "src"
WORK = ROOT / "tmp" / "pcb"

REPO = "https://github.com/psychogenic/tinytapeout-demoboard-to-raspi"
BOARD_PATH = "TTDB_2_Raspi.kicad_pcb"
#: The commit the board file was imported in.  The one commit after it adds
#: the gerbers and does not touch the board.
COMMIT = "2c2e3db"
README = f"{REPO}/blob/main/README.md"

#: The direct variant: a branch of a fork, and the commit its board was
#: written in.  ``scripts/make_direct.py`` on that branch is the edit, run
#: over the upstream files above; its README says what changed and why.
REPO_DIRECT = "https://github.com/mithro/tinytapeout-demoboard-to-raspi"
COMMIT_DIRECT = "33386eb"
README_DIRECT = f"{REPO_DIRECT}/blob/direct-gpio/README.md"
SOCKET_PRODUCT = "https://www.adafruit.com/product/2187"

#: The bare boards: the same fork, branch bare-boards, and the commit both
#: board files are read at.  ``scripts/make_boards.py`` on that branch
#: builds them; its README says what they are for.
COMMIT_BARE = "acbcc17"
README_BARE = f"{REPO_DIRECT}/blob/bare-boards/README.md"

#: Which designator plays which role.  The three ports are named after
#: their nets -- P1, P2, P3 -- which is also the order the plugs meet the
#: demoboard's INPUT, BIDIR and OUTPUT hosts in.  Each port is a pair: the
#: socket on the component side that an external Pmod goes into, and the pin
#: header on the underside that goes into the demoboard.
PORTS = (("P1", "J5", "J2"), ("P2", "J6", "J3"), ("P3", "J7", "J4"))

FEATURES = (
    # key, ref, kind, label
    ("ribbon", "J1", "header", "40-way ribbon header J1 to the Raspberry Pi GPIO, 2x20 box"),
    ("clkrst_socket", "J8", "header", "Clock and reset socket J8, 1x2"),
    ("clkrst_pins", "J9", "header", "Clock and reset pins J9, 1x2, on the underside"),
    ("aux", "J10", "header", "Auxiliary socket J10, 1x4: GND, 3V3, USR_IO, USR_SW"),
    ("power_jumper", "J11", "header", "Power jumper J11: Pi 3V3 to the Pmod VCC rail"),
    ("user_switch", "SW1", "switch", "User push button SW1, USR_SW"),
)

#: The direct variant keeps J1 (now a socket), J8 and J11; J9, J10 and SW1
#: went with the 10 mm that was cut off.
FEATURES_DIRECT = (
    ("socket", "J1", "header", "40-way socket J1 onto the Raspberry Pi GPIO, 2x20 SMT, underside"),
    ("clkrst_socket", "J8", "header", "Clock and reset socket J8, 1x2"),
    ("power_jumper", "J11", "header", "Power jumper J11: Pi 3V3 to the Pmod VCC rail"),
)

#: The bare boards have only J1 beside the plugs and holes.
FEATURES_THT = (
    ("socket", "J1", "header", "40-way socket J1 onto the Raspberry Pi GPIO, 2x20 through-hole, underside"),
)
FEATURES_SMT = (
    ("socket", "J1", "header", "40-way socket J1 onto the Raspberry Pi GPIO, 2x20 SMT, underside"),
)

HEADER = '''"""Raspmod mechanical data and pin map, from its KiCad board file.

GENERATED FILE -- do not edit by hand.
Regenerate with::

    uv run --no-project python accessories/extract.py

Coordinates follow :mod:`tools.schema`: origin at the lower-left corner of the
board, X right, Y up, viewed from the component side, millimetres.  The
component side carries the three Pmod host sockets and the ribbon header; the
three plugs that go into the demoboard are on the underside, along the lower
edge, which is the edge that sits at the demoboard when the board stands in
front of it.
"""

from __future__ import annotations

from tools.schema import BoardSpec, Feature, Outline, PmodHeader, Source

#: Raspberry Pi 40-pin header pin -> (the Pi's name for it, the Raspmod net
#: it lands on).  The Pi's names are the ``pinfunction`` KiCad's Raspberry Pi
#: symbol gives each pin; the nets are the board's own.  A pin with no net is
#: not connected on the Raspmod.
PI_HEADER: dict[int, tuple[str, str]] = __PI_HEADER__

#: Each port's twelve Pmod pins -> the Raspmod net on that pin.  The host
#: socket and the underside plug of a port share every net, which is checked
#: at extraction.
PORT_PINS: dict[str, dict[int, str]] = __PORT_PINS__
'''

HEADER_DIRECT = '''"""The direct Raspmod's mechanical data and pin map, from its KiCad board file.

GENERATED FILE -- do not edit by hand.
Regenerate with::

    uv run --no-project python accessories/extract.py

Coordinates follow :mod:`tools.schema`: origin at the lower-left corner of the
board, X right, Y up, viewed from the component side, millimetres.  The
component side carries the three Pmod host sockets, facing up, and the three
right-angle plugs along the lower edge, pins out past it; the socket that
goes onto the Raspberry Pi's header is on the underside.
"""

from __future__ import annotations

from tools.schema import BoardSpec, Feature, Outline, PmodHeader, Source

#: Raspberry Pi 40-pin header pin -> (the Pi's name for it, the board's net
#: it lands on).  The Pi's names are the ``pinfunction`` KiCad's Raspberry Pi
#: symbol gives each pin; the nets are the board's own.  A pin with no net is
#: not connected: pin 17, the Pi's second 3V3, deliberately, see the board's
#: README.
PI_HEADER: dict[int, tuple[str, str]] = __PI_HEADER__

#: Each port's twelve Pmod pins -> the board's net on that pin.  The host
#: socket and the plug of a port share every net, which is checked at
#: extraction.  Laid flat on the Pi the plug rows meet a host's in mirror
#: image, pin 1 on pin 6; the copper is to be redone, and this table is the
#: board as it is.
PORT_PINS: dict[str, dict[int, str]] = __PORT_PINS__

#: Where the Pi's pins 1 and 2 come through J1, in board coordinates: the
#: point the board is placed on a Pi by.  Pin 1 is the right-hand end of the
#: upper row, pin 2 below it, and the rows run along X on the 2.54 pitch.
PI_PIN1 = __PI_PIN1__
PI_PIN2 = __PI_PIN2__
'''


def _header_bare(name: str, socket: str, plugs: str) -> str:
    """The head of a bare board's module, which differs only in its parts."""
    return '''"""The bare ''' + name + ''' Raspmod's mechanical data, from its KiCad board file.

GENERATED FILE -- do not edit by hand.
Regenerate with::

    uv run --no-project python accessories/extract.py

A bare board: no nets and no routing, only the parts that fix where it sits.
''' + socket + ''' on the underside goes onto the Raspberry
Pi's header, the three right-angle Pmod plugs lie along the lower edge,
''' + plugs + ''', pins out past it, and two M2.5 holes
take standoffs to the Pi.  Read from the board file at commit ''' + COMMIT_BARE + '''
of the fork's bare-boards branch.

Coordinates follow :mod:`tools.schema`: origin at the lower-left corner of the
board, X right, Y up, viewed from the component side, millimetres.

There is no ``PORT_PINS``: with no nets there is no port map to give.
"""

from __future__ import annotations

from tools.schema import BoardSpec, Feature, Hole, Outline, PmodHeader, Source

#: Raspberry Pi 40-pin header pin -> (the Pi's name for it, the board's net
#: it lands on).  The board has no nets, so every net is empty; the Pi's
#: names are the ``pinfunction`` KiCad's Raspberry Pi symbol gives each pin,
#: read from the original Raspmod's board file, since the bare board's pads
#: carry none.
PI_HEADER: dict[int, tuple[str, str]] = __PI_HEADER__

#: Where the Pi's pins 1 and 2 come through J1, in board coordinates: the
#: point the board is placed on a Pi by.  Pin 1 is the right-hand end of the
#: upper row, pin 2 below it, and the rows run along X on the 2.54 pitch.
PI_PIN1 = __PI_PIN1__
PI_PIN2 = __PI_PIN2__
'''


HEADER_THT = _header_bare("THT", "A through-hole 2x20 socket", "under the board")
HEADER_SMT = _header_bare("SMT", "The SMT 2x20 socket", "on the component side")


@dataclass(frozen=True)
class Variant:
    key: str
    clone: str
    repo: str
    commit: str
    work: str
    out: str
    features: tuple
    header: str
    title: str
    name: str        # the Python name the BoardSpec is bound to
    #: Which side of the board J1 and the three plugs are on, "top" or
    #: "bottom".  Declared here, not read from the footprint's layer: the
    #: original and direct boards place every one of these footprints on F.Cu
    #: (only the bare THT board's J1 is on B.Cu), and an underside
    #: part is one whose footprint is drawn to hang below the board, which
    #: the library name says ("UNDERVERT", "_Under") and :func:`side_of`
    #: checks against this.
    j1_side: str
    plug_side: str
    #: The board file's path in the repository.
    path: str = BOARD_PATH
    #: A bare board: plugs, socket and mounting holes, no hosts and no nets.
    bare: bool = False


ORIGINAL = Variant(
    key="raspmod", clone="tinytapeout-demoboard-to-raspi", repo=REPO,
    commit=COMMIT, work="raspmod.kicad_pcb", out="raspmod.py",
    features=FEATURES, header=HEADER, title="Raspmod", name="RASPMOD",
    j1_side="top", plug_side="bottom")
DIRECT = Variant(
    key="raspmod-direct", clone="tinytapeout-demoboard-to-raspi-direct",
    repo=REPO_DIRECT, commit=COMMIT_DIRECT, work="raspmod-direct.kicad_pcb",
    out="raspmod_direct.py", features=FEATURES_DIRECT, header=HEADER_DIRECT,
    title="Raspmod, direct", name="RASPMOD_DIRECT",
    j1_side="bottom", plug_side="top")
BARE = (
    Variant(key="raspmod-tht", clone="tinytapeout-demoboard-to-raspi-direct",
            repo=REPO_DIRECT, commit=COMMIT_BARE, work="raspmod-tht.kicad_pcb",
            out="raspmod_tht.py", features=FEATURES_THT, header=HEADER_THT,
            title="Raspmod, bare THT", name="RASPMOD_THT",
            j1_side="bottom", plug_side="bottom",
            path="boards/tht/raspmod-tht.kicad_pcb", bare=True),
    Variant(key="raspmod-smt", clone="tinytapeout-demoboard-to-raspi-direct",
            repo=REPO_DIRECT, commit=COMMIT_BARE, work="raspmod-smt.kicad_pcb",
            out="raspmod_smt.py", features=FEATURES_SMT, header=HEADER_SMT,
            title="Raspmod, bare SMT", name="RASPMOD_SMT",
            j1_side="bottom", plug_side="top",
            path="boards/smt/raspmod-smt.kicad_pcb", bare=True),
)


def side_of(v: Variant, fp, declared: str) -> str:
    """The side a footprint is on: the one declared, checked against the board.

    A footprint on B.Cu is underneath whatever was declared.  One on F.Cu is
    underneath when its library name says it hangs below the board; a
    declaration that disagrees with the name stops the run, so a variant
    whose footprints change side cannot be drawn on the wrong one.
    """
    if fp.layer == "B.Cu":
        found = "bottom"
    else:
        found = "bottom" if "under" in fp.library_id.lower() else "top"
    if found != declared:
        raise SystemExit(f"{v.key}: {fp.reference} is declared {declared} but its "
                         f"footprint {fp.library_id} on {fp.layer} says {found}")
    return declared


def nets(fp_node) -> dict[str, tuple[str, str]]:
    """Pad number -> (net, pinfunction) for one footprint node."""
    out = {}
    for pad in children(fp_node, "pad"):
        net = child(pad, "net")
        func = child(pad, "pinfunction")
        out[str(pad[1])] = (net[1] if net else "", func[1] if func else "")
    return out


def _unconnected(net: str) -> bool:
    """A net name KiCad makes up for a pad on nothing.

    ``Net-(J1-5V-Pad2)`` is what it calls a pad with no other connection;
    ``unconnected-(J1-3V3-Pad17)`` is what it calls a pin flagged no-connect
    on the schematic.  Neither is a net of the board's own.
    """
    return net.startswith("Net-") or net.startswith("unconnected-")


def _reverse(e: tuple) -> tuple:
    """The same edge traversed the other way."""
    if e[0] == "line":
        return ("line", e[3], e[4], e[1], e[2])
    return ("arc", e[3], e[4], e[1], e[2], e[5], e[6], 1 - e[7])


def _chain_ccw(key: str, edges: list[tuple]) -> list[tuple]:
    """The outline's edges as one closed loop, counter-clockwise.

    KiCad stores each Edge.Cuts item with whatever direction it was drawn
    in, so the extracted edges are a set, not a path.  A profile with a
    notch is read by which way each fillet turns -- convex corners sweep
    with the loop, concave ones against it -- and that only means anything
    once every edge runs the same way round, as
    :func:`tools.schema.rounded_rect` gives them.
    """
    def end(e):
        return (e[3], e[4])

    def start(e):
        return (e[1], e[2])

    def near(a, b):
        # The coordinates are rounded to 0.001, so two ends of one corner
        # can differ by that much; 0.002 is a rounding, not a gap.
        return abs(a[0] - b[0]) <= 2e-3 and abs(a[1] - b[1]) <= 2e-3

    rest = list(edges[1:])
    loop = [edges[0]]
    while rest:
        here = end(loop[-1])
        nxt = next((e for e in rest if near(start(e), here) or near(end(e), here)), None)
        if nxt is None:
            raise SystemExit(f"{key}: the outline does not join up at {here}")
        rest.remove(nxt)
        loop.append(nxt if near(start(nxt), here) else _reverse(nxt))
    if not near(end(loop[-1]), start(loop[0])):
        raise SystemExit(f"{key}: the outline does not close")
    # Shoelace over the sampled loop: the arcs count, so a fillet cannot
    # tip a narrow profile's sign.
    pts = []
    for e in loop:
        pts += [start(e)] if e[0] == "line" else kicad_extract.sample_arc(*e[1:])[:-1]
    area = sum(x0 * y1 - x1 * y0
               for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))
    if area < 0:
        loop = [_reverse(e) for e in reversed(loop)]
    return loop


def _load(v: Variant):
    path = kicad_extract.pinned_board(SRC / v.clone, v.commit, v.path,
                                      WORK / v.work)
    return kicad_pcb.load(str(path))


def _by_ref(board) -> dict[str, dict[str, tuple[str, str]]]:
    """Designator -> its pads' nets, from the raw tree: the board reader
    keeps geometry only."""
    by_ref = {}
    for node in children(board.tree, "footprint"):
        ref = next((p[2] for p in children(node, "property")
                    if p[1] == "Reference"), "")
        by_ref[ref] = nets(node)
    return by_ref


def extract(v: Variant) -> dict:
    board = _load(v)
    key = v.key
    to_xy, to_box, (w, h) = kicad_extract.frame(board)
    fps = board.footprints
    edges, radii = kicad_extract.outline(key, board, to_xy, w, h)
    # The bare boards' outlines are fillets of two radii, R2 on the outer
    # corners and R1 where a notch comes in; the others are plain rounded
    # rectangles.
    if not radii or (len(radii) != 1 and not v.bare):
        raise SystemExit(f"{key}: expected one corner radius, got {radii}")
    if v.bare:
        edges = _chain_ccw(key, edges)

    big = [p for fp in fps for p in fp.pads if p.drill and p.drill >= 2.0]
    holes = []
    if v.bare:
        # The two M2.5 holes, and no other drill that size: a hole that
        # appears anywhere else is one this table does not know about.
        holes = [kicad_extract.hole(key, one(fps, ref), to_xy) for ref in ("H1", "H2")]
        if len(big) != len(holes):
            raise SystemExit(f"{key}: {len(big)} drills of 2 mm or more, but "
                             "only H1 and H2 are expected")
    elif big:
        # Mounting holes: there are none, and that is checked rather than
        # assumed, so a revision that gains some cannot be drawn without them.
        raise SystemExit(f"{key}: {len(big)} drills of 2 mm or more; the board "
                         "has mounting holes now, add them")

    by_ref = _by_ref(board)
    if v.bare:
        # Bare means no copper connections: a net here would be a board the
        # generated module's docstring misdescribes.
        netted = sorted(r for r, pads in by_ref.items()
                        if any(net for net, _ in pads.values()))
        if netted:
            raise SystemExit(f"{key}: a bare board with nets on {netted}")

    pmods = []
    port_pins: dict[str, dict[int, str]] = {}
    if v.bare:
        # No hosts and no nets to name the ports by: the plugs are P1 to P3
        # from left to right, the order they meet the hosts in.
        plug_fps = sorted((one(fps, r) for r in ("J2", "J3", "J4")),
                          key=lambda fp: to_xy(fp.x, fp.y)[0])
        for n, fp in enumerate(plug_fps, 1):
            rec = kicad_extract.pmod(fp, to_xy, to_box, key=f"p{n}_plug",
                                     label=f"P{n}", edge="bottom")
            rec["role"] = "plug"
            rec["side"] = side_of(v, fp, v.plug_side)
            pmods.append(rec)
    for label, host_ref, plug_ref in (() if v.bare else PORTS):
        host, plug = one(fps, host_ref), one(fps, plug_ref)
        for fp, role in ((host, "host"), (plug, "plug")):
            rec = kicad_extract.pmod(fp, to_xy, to_box, key=f"{label.lower()}_{role}",
                                     label=label, edge="bottom")
            rec["role"] = role
            rec["side"] = side_of(v, fp, v.plug_side if role == "plug" else "top")
            pmods.append(rec)
        hn, pn = by_ref[host_ref], by_ref[plug_ref]
        if {k: v[0] for k, v in hn.items()} != {k: v[0] for k, v in pn.items()}:
            raise SystemExit(f"{key}: {host_ref} and {plug_ref} do not carry "
                             "the same nets pin for pin")
        port_pins[label] = {int(n): hn[n][0] for n in sorted(hn, key=int)}
    # The plugs sit on the demoboard's host pitch, or the board does not fit
    # the demoboard at all.
    plugs = sorted((p for p in pmods if p["role"] == "plug"), key=lambda p: p["cx"])
    for a, b in zip(plugs, plugs[1:]):
        if abs((b["cx"] - a["cx"]) - 22.86) > 0.01:
            raise SystemExit(f"{key}: plug pitch is {b['cx'] - a['cx']:.3f}, not 22.86")

    j1_fp = one(fps, "J1")
    j1_pads = {p.number: to_xy(p.x, p.y) for p in j1_fp.pads
               if p.drill}              # the holes, not the direct variant's SMT pads
    features = []
    for n, (fkey, ref, kind, label) in enumerate(v.features, 1):
        fp = one(fps, ref)
        b = kicad_extract.box(fp, to_box)
        note = ""
        if ref == "J1" and v is ORIGINAL:
            p1 = j1_pads["1"]
            note = (f"Pin 1 at ({p1[0]:.2f}, {p1[1]:.2f}), the right-hand end of "
                    "the upper row. Courtyard of the 2x20 box header; the "
                    "ribbon plugs in from the front.")
        elif ref == "J1" and v.bare and fp.layer == "B.Cu":
            p1 = j1_pads["1"]
            note = (f"Pin 1 at ({p1[0]:.2f}, {p1[1]:.2f}), the right-hand end of "
                    "the upper row. Courtyard of the through-hole socket on the "
                    "underside, 8.5 mm tall; the Pi's pins go into it.")
        elif ref == "J1":
            p1 = j1_pads["1"]
            note = (f"Pin 1 at ({p1[0]:.2f}, {p1[1]:.2f}), the right-hand end of "
                    "the upper row. Courtyard of the SMT socket on the underside, "
                    "3.8 mm tall; the Pi's pins come up through the plated holes.")
        elif ref == "J9":
            note = ("Underside. Falls on pins 2 and 3 of the demoboard's "
                    "clock/reset SIL header; the maker's README says a 2-pin "
                    "header has to be added to the demoboard there.")
        # J1 is the 2x20 that meets the Pi's header, drawn pin by pin with
        # pin 1 where its pad is, so its holes can be read against the
        # Pi's pins on a mating drawing.
        pins = (", pins=(20, 2), pin1=("
                f"{round(j1_pads['1'][0], 2)}, {round(j1_pads['1'][1], 2)})"
                if ref == "J1" else "")
        features.append(dict(key=fkey, kind=kind, designator=ref, label=label,
                             x0=b[0], y0=b[1], x1=b[2], y1=b[3], note=note,
                             side=side_of(v, fp, v.j1_side if ref == "J1" else
                                          "bottom" if fp.layer == "B.Cu" else "top"),
                             number=n, pins=pins))

    j1 = by_ref["J1"]
    if v.bare:
        # The bare board's pads carry no pin functions; the Pi's names for its
        # pins are the same on every board, so they are the original's.
        orig = _by_ref(_load(ORIGINAL))["J1"]
        pi_header = {int(n): (orig[n][1], "") for n in sorted(orig, key=int)}
        if set(pi_header) != {int(n) for n in j1}:
            raise SystemExit(f"{key}: J1's pads are not the original's 1 to 40")
    else:
        pi_header = {int(n): (j1[n][1], "" if _unconnected(j1[n][0]) else j1[n][0])
                     for n in sorted(j1, key=int)}
        plug = plugs[0]
        host = next(p for p in pmods if p["role"] == "host" and p["label"] == plug["label"])
        dx, dy = host["cx"] - plug["cx"], host["cy"] - plug["cy"]
    rec = dict(
        key=key, title=v.title,
        thickness=board.thickness,
        width=round(w, 3), height=round(h, 3), corner_radius=max(radii),
        edges=edges, holes=holes, pmods=pmods, features=features,
        pi_header=pi_header, port_pins=port_pins,
        pi_pin1=tuple(round(c, 2) for c in j1_pads["1"]),
        pi_pin2=tuple(round(c, 2) for c in j1_pads["2"]),
    )
    if v is ORIGINAL:
        rec.update(
            subtitle=f"TT Demoboard To Raspi rev {board.rev}, silkscreen v1.1: "
                     "a frontplate for the demoboard's three Pmod hosts",
            sources=[
                ("KiCad board file", f"{REPO}  {BOARD_PATH} @ {COMMIT}",
                 f"title block: {board.title} rev {board.rev}, dated {board.date}, "
                 f"{board.company}; the silkscreen reads v1.1"),
                ("Purpose", README,
                 'quoted: "Connects all I/O from TT demoboard to RPi ribbon cable '
                 'while still allowing the PMODs to be used with external modules."'),
                ("Clock and reset", README,
                 'quoted: "the clock and reset are only available through the SIL '
                 "(not one of the PMODs) so these must be connected by adding a "
                 '2-pin header to the demoboard in the right spot."'),
            ],
            notes=[
                "Not a HAT. The board stands on edge in front of a Tiny Tapeout "
                "demoboard, its three underside plugs in the demoboard's Pmod "
                "hosts and its component side facing forward; the Raspberry Pi "
                "connects by ribbon cable only.",
                f"PLUG rows are the underside 2x6 pin headers. Their fields sit "
                f"{dy:.2f} mm below the HOST fields and {-dx:.2f} mm to the right, "
                "on the demoboard's 22.86 mm host pitch, so P1 goes into the "
                "INPUT host, P2 into BIDIR and P3 into OUTPUT.",
                "HOST rows J5 to J7 are vertical sockets facing out of the "
                "component side; EDGE gives the axis the columns run along, and "
                "pin 1 is the right-hand end of the upper row on both rows.",
                "No mounting holes: the plugs carry the board.",
                "The pin map, read from the same board file, is in "
                "accessories/raspmod-vs-pmod-hat.md.",
            ],
        )
    elif v.bare:
        tht = v.plug_side == "bottom"
        rec.update(
            # The title block's title already carries the revision.
            subtitle=f"{board.title}: the direct Raspmod's mechanics "
                     "alone, with mounting holes, unrouted",
            sources=[
                ("KiCad board file", f"{REPO_DIRECT}  {v.path} @ {COMMIT_BARE}",
                 f"title block: {board.title} rev {board.rev}, dated {board.date}, "
                 f"{board.company}; branch bare-boards, made by scripts/make_boards.py"),
                ("What it is", README_BARE,
                 "J1 the Pi socket, J2 to J4 right-angle Pmod plugs "
                 + ("under the board" if tht else "on top")
                 + ", H1 and H2 M2.5 mounting holes; no nets, no tracks"),
                ("Pin names", f"{REPO}  {BOARD_PATH} @ {COMMIT}",
                 "J1's pinfunction on the original Raspmod: KiCad's Raspberry "
                 "Pi symbol"),
            ] + ([] if tht else [
                ("Socket", SOCKET_PRODUCT,
                 "Adafruit 2187, Kaweei CS25582-40G-M36-0A: 3.8 mm tall, pins "
                 "through the PCB"),
            ]),
            notes=[
                "Sits on a Raspberry Pi's 40-pin header by the socket J1 on its "
                "underside, component side up, and lies flat beside the FPGA "
                "board: the three right-angle plugs go sideways into its Pmod "
                "hosts.",
                "PLUG rows are right-angle 2x6 headers "
                + ("under the board" if tht else "on the component side")
                + ", pins out past the lower edge, on the 22.86 mm host pitch.",
                "H1 and H2 are 2.75 mm unplated holes for M2.5 standoffs to "
                "the Pi.",
                "Bare: no nets and no routing. PI_HEADER in "
                f"accessories/{v.out} names the Pi's pins only.",
            ],
        )
    else:
        from tools.layout import drawing_name
        # Which Pis fit is said once, in pi_under.py, for every sheet that
        # says it.  It reads nothing generated, so it is there before this
        # run writes raspmod_direct.py, and from a tree that has none.
        from accessories.pi_under import fit_sentence
        from base_plates.stack import ADAPTER_UNDER
        plates = " and ".join(drawing_name("base-plates", s) for s in ("tt-pi", "arty-pi"))
        rec.update(
            subtitle=f"TT Demoboard To Raspi Direct rev {board.rev}: on the "
                     "Pi's GPIO header, flat beside the demoboard or an Arty",
            sources=[
                ("KiCad board file", f"{REPO_DIRECT}  {BOARD_PATH} @ {COMMIT_DIRECT}",
                 f"title block: {board.title} rev {board.rev}, dated {board.date}, "
                 f"{board.company}; branch direct-gpio, made by scripts/make_direct.py "
                 f"over {REPO}  @ {COMMIT}"),
                ("What changed", README_DIRECT,
                 "J1 an SMT socket underneath, J2 to J4 right-angle on top, 10 mm "
                 "cut off the pin-40 end with J9, J10 and SW1, pin 17 unconnected"),
                ("Socket", SOCKET_PRODUCT,
                 "Adafruit 2187, Kaweei CS25582-40G-M36-0A: 3.8 mm tall, pins "
                 "through the PCB"),
            ],
            notes=[
                "Sits on a Raspberry Pi's 40-pin header by the SMT socket J1 on "
                "its underside, component side up, and lies flat beside the FPGA "
                "board: the three right-angle plugs go sideways into its Pmod "
                "hosts, and the three sockets J5 to J7 face up.",
                f"PLUG rows are right-angle 2x6 headers on the component side, "
                f"pins out past the lower edge. Their fields sit {dy:.2f} mm below "
                f"the HOST fields and {-dx:.2f} mm to the right, on the 22.86 mm "
                "host pitch.",
                "PIN MAPPING NOT YET RIGHT: laid flat this way the plug rows meet "
                "a host's in mirror image, pin 1 on pin 6, and the ports reverse. "
                "The copper is to be redone before the board is made; nothing on "
                "this sheet moves when it is.",
                fit_sentence("short", "Fits", "Not") + f" The board's underside "
                f"is {ADAPTER_UNDER} mm up.",
                "No mounting holes: the Pi's header carries the board. "
                f"{plates} hold the pair with a demoboard or an Arty.",
                "The pin map, read from the same board file, is PI_HEADER and "
                "PORT_PINS in accessories/raspmod_direct.py.",
            ],
        )
    return rec


def render(rec: dict, name: str) -> str:
    def pmods():
        return ",\n".join(
            f"        PmodHeader(key={p['key']!r}, label={p['label']!r}, "
            f"designator={p['designator']!r}, edge={p['edge']!r}, role={p['role']!r},\n"
            f"                   side={p['side']!r},\n"
            f"                   cx={p['cx']}, cy={p['cy']}, "
            f"pin1_x={p['pin1_x']}, pin1_y={p['pin1_y']},\n"
            f"                   body_x0={p['body_x0']}, body_y0={p['body_y0']}, "
            f"body_x1={p['body_x1']}, body_y1={p['body_y1']})"
            for p in rec["pmods"])

    def edges():
        return ",\n".join("                        " + repr(e) for e in rec["edges"])

    def holes():
        # Only a board that has holes says so: the original and direct
        # modules carry no holes= line, and stay as they were.
        if not rec["holes"]:
            return ""
        return "    holes=(\n" + "".join(
            f"        Hole(x={h['x']}, y={h['y']}, dia={h['dia']}, label={h['label']!r}, "
            f"kind={h['kind']!r}, keepout_dia={h['keepout_dia']!r}),\n"
            for h in rec["holes"]) + "    ),\n"

    def feats():
        return ",\n".join(
            f"        Feature(key={f['key']!r}, label={f['label']!r}, kind={f['kind']!r},\n"
            f"                designator={f['designator']!r}, x0={f['x0']}, y0={f['y0']}, "
            f"x1={f['x1']}, y1={f['y1']},\n"
            f"                note={f['note']!r}, side={f['side']!r}, number={f['number']}"
            f"{f['pins']})"
            for f in rec["features"])

    def sources():
        return ",\n".join(
            f"        Source(label={label!r},\n"
            f"               ref={ref!r},\n"
            f"               note={note!r})"
            for label, ref, note in rec["sources"])

    def notes():
        return "".join(f"        {n!r},\n" for n in rec["notes"])

    return f'''
{name} = BoardSpec(
    key={rec["key"]!r},
    title={rec["title"]!r},
    subtitle={rec["subtitle"]!r},
    family="accessory",
    front_edge="bottom",
    outline=Outline(width={rec["width"]}, height={rec["height"]},
                    corner_radius={rec["corner_radius"]}, thickness={rec["thickness"]},
                    edges=(
{edges()},
                    )),
{holes()}    pmods=(
{pmods()},
    ),
    features=(
{feats()},
    ),
    sources=(
{sources()},
    ),
    notes=(
{notes()}    ),
)
'''


def _dict(d: dict, indent: int = 4) -> str:
    pad = " " * indent
    return "{\n" + "".join(f"{pad}{k!r}: {v!r},\n" for k, v in d.items()) + "}"


def main() -> None:
    for v in (ORIGINAL, DIRECT, *BARE):
        rec = extract(v)
        pi = "{\n" + "".join(f"    {k}: {v_!r},\n" for k, v_ in rec["pi_header"].items()) + "}"
        ports = "{\n" + "".join(
            f"    {port!r}: " + _dict(pins, 8).replace("\n}", "\n    }") + ",\n"
            for port, pins in rec["port_pins"].items()) + "}"
        text = v.header.replace("__PI_HEADER__", pi).replace("__PORT_PINS__", ports)
        text = text.replace("__PI_PIN1__", repr(rec["pi_pin1"]))
        text = text.replace("__PI_PIN2__", repr(rec["pi_pin2"]))
        text += render(rec, v.name)
        out = ROOT / "accessories" / v.out
        out.write_text(text)
        print(f"{rec['key']:14s} {rec['width']:7.2f} x {rec['height']:6.2f} mm  "
              f"{len(rec['pmods'])} pmods  {len(rec['features'])} features"
              + (f"  {len(rec['holes'])} holes" if rec["holes"] else ""))
        print(f"wrote {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
