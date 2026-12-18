"""The three adapters on the Pi's header, each as a ``Stack``.

The direct Raspmod (``DIRECT``), whose figures ``base_plates/stack.py``'s
module constants are, and the two bare boards: ``THT`` on a standard
8.5 mm through-hole socket with its plugs under it, and ``SMT`` on the same
3.8 mm SMT socket as the direct board with its plugs on top.  The heights
follow from the hand-written figures in ``stack.py`` and from each
adapter's board file, read into ``accessories/raspmod_*.py``.

It is apart from ``stack.py`` because it imports those generated modules,
and ``stack.py``'s readers -- ``pi_under.py`` and the extractor that writes
them -- must not.  Only ``base_plates/design.py`` and the tests read this.
"""

from __future__ import annotations

from dataclasses import dataclass

from accessories.raspmod_direct import RASPMOD_DIRECT
from accessories.raspmod_smt import RASPMOD_SMT
from accessories.raspmod_tht import RASPMOD_THT
from base_plates.stack import (HOST_ROWS, PI_HEADER_BODY, PLUG_BODY_DEPTH,
                               PLUG_LEG_TO_BODY, PLUG_ROWS, SOCKET_H, THT_SOCKET_H)
from tools.layout import drawing_name
from tools.schema import BoardSpec


@dataclass(frozen=True)
class Stack:
    """One adapter on the Pi's header, and the heights that follow from it.

    Every height is above the Pi's top face, rounded to 0.01 as the plates
    round theirs, so that two routes to the same figure compare equal.
    """

    adapter: BoardSpec
    #: The 2x20 socket's body, which sits on the Pi's header body.
    socket_h: float
    #: The plugs hang under the adapter (the THT board) rather than stand
    #: on it, so their rows count down from its underside.
    plugs_under: bool
    #: The bought standoff between the adapter's holes and the Pi.  Only a
    #: record, read by no code: it is the part base_plates/README.md names
    #: for each assembly, kept here beside the heights it follows from.
    standoff: str
    #: What the plates call the adapter's box.
    label: str
    #: How far the socket's courtyard, which the plates draw as its box,
    #: reaches beyond its body: along the pin rows (the board's x) and
    #: across them (y).  Read from J1's F.CrtYd/B.CrtYd against its Fab
    #: outline in the fork's board files at acbcc17
    #: (boards/{tht,smt}/raspmod-*.kicad_pcb), the SMT footprint being
    #: RaspmodDirect.pretty/PinSocket_2x20_P2.54mm_SMD_CS25582_Under, the
    #: THT one KiCad's PinSocket_2x20_P2.54mm_Vertical as that board holds
    #: it.  The assembly draws the body; the plate keeps the courtyard as
    #: what nothing else may enter.
    socket_court: tuple[float, float]

    @property
    def key(self) -> str:
        return self.adapter.key.removeprefix("raspmod-")

    @property
    def adapter_under(self) -> float:
        return round(PI_HEADER_BODY + self.socket_h, 2)

    @property
    def adapter_top(self) -> float:
        return round(self.adapter_under + self.adapter.outline.thickness, 2)

    @property
    def plug_rows(self) -> tuple[float, float]:
        """The plugs' two pin rows, lower first."""
        if self.plugs_under:
            rows = (self.adapter_under - r for r in PLUG_ROWS)
        else:
            rows = (self.adapter_top + r for r in PLUG_ROWS)
        return tuple(sorted(round(r, 2) for r in rows))

    @property
    def host_above_pi(self) -> float:
        """A host board's top face, for its lower row to meet the plugs'."""
        return round(self.plug_rows[0] - HOST_ROWS[0], 2)

    @property
    def pi_pin1(self) -> tuple[float, float]:
        """The adapter's socket pin 1, which sits on the Pi's pin 1."""
        return self._socket().pin1

    @property
    def pi_pin2(self) -> tuple[float, float]:
        """Pin 2: the other row, a pitch below pin 1."""
        x, y = self._socket().pin1
        return (x, round(y - 2.54, 2))

    @property
    def edge_to_plug_face(self) -> float:
        """The adapter's edge to its plugs' faces: the near leg row is 2.86
        from the edge on the board, the body's back 1.5 behind it and 2.54
        deep."""
        near = round(min(p.cy - 1.27 for p in self.adapter.pmods if p.role == "plug"), 2)
        return round(PLUG_LEG_TO_BODY + PLUG_BODY_DEPTH - near, 2)

    def _socket(self):
        s = next(f for f in self.adapter.features if f.key == "socket")
        if s.pins != (20, 2):
            raise SystemExit(f"{self.adapter.key}: the socket is {s.pins}, not 2x20")
        return s


#: The CS25582 footprint's courtyard: 0.65 past its 51.8 x 7.6 Fab body
#: along the rows, 1.38 across them, where its SMT legs' pads reach.
CS25582_COURT = (0.65, 1.38)
#: KiCad's 2x20 vertical socket: 0.5 all round its 50.8 x 5.08 body.
THT_SOCKET_COURT = (0.5, 0.5)

DIRECT = Stack(RASPMOD_DIRECT, SOCKET_H, False, "M2.5 x 6 F/F over a 0.5 washer",
               drawing_name("accessories", RASPMOD_DIRECT.key), CS25582_COURT)
THT = Stack(RASPMOD_THT, THT_SOCKET_H, True, "M2.5 x 11 F/F", RASPMOD_THT.title,
            THT_SOCKET_COURT)
SMT = Stack(RASPMOD_SMT, SOCKET_H, False, "M2.5 x 6 F/F over a 0.5 washer", RASPMOD_SMT.title,
            CS25582_COURT)
