"""The stack a Raspmod stands on, above a Raspberry Pi's top face.

Hand-written, from the connectors' datasheets, and read by everything that
judges what fits under the adapter: ``accessories/pi_under.py``, which says
which Pis fit, ``base_plates/design.py``, which builds the plates on it,
and the sheets.  It is here and not in ``design.py`` so that no generator
judges anything against a figure another generator writes later:
``plates.py`` repeats ADAPTER_UNDER for its readers, and is never where it
is read from for a verdict.

Three adapters stand on the Pi's header, each a ``Stack``: the direct
Raspmod (``DIRECT``), whose figures the module constants still are, and the
two bare boards, ``THT`` on a standard 8.5 mm through-hole socket with its
plugs under it, and ``SMT`` on the same 3.8 mm SMT socket as the direct
board with its plugs on top.  The adapters' PCB thickness, plugs and socket
pin 1 are not here: they are read from their board files into
``accessories/raspmod_*.py``.
"""

from __future__ import annotations

from dataclasses import dataclass

from accessories.raspmod_direct import RASPMOD_DIRECT
from accessories.raspmod_smt import RASPMOD_SMT
from accessories.raspmod_tht import RASPMOD_THT
from tools.layout import drawing_name
from tools.schema import BoardSpec

#: The socket that puts the direct adapter on the Pi.
SOCKET_H = 3.8
SOCKET_SRC = ("Kaweei CS25582-40G-M36-0A, Adafruit 2187",
              "https://www.adafruit.com/product/2187",
              "2x20 SMT socket, 3.8 tall")
#: The bare THT board's socket: a standard 2x20 female header, 8.5 tall.
THT_SOCKET_H = 8.5

#: The Pi's own header: 2.54 body, 8.5 to the pin tips, on every model.
PI_HEADER_BODY = 2.54
PI_HEADER_H = 8.5
PI_HEADER_SRC = ("Raspberry Pi 4 and 3B+ mechanical drawings",
                 "https://datasheets.raspberrypi.com/rpi4/raspberry-pi-4-mechanical-drawing.pdf",
                 "the 40-pin header: 2.54 body, 8.5 to the pin tips")

#: The socket's body sits on the Pi's header body, so this is where the
#: direct adapter's underside is above the Pi's top face: anything of the
#: Pi under the adapter taller than this stops it seating.
ADAPTER_UNDER = round(PI_HEADER_BODY + SOCKET_H, 2)

#: The demoboard's Pmod host socket, which its board file names: a
#: right-angle 2x6 socket standing its 5.0 body on 3.3 legs, 8.5 deep.  The
#: rows are taken to be centred in the body, 2.54 apart.
HOST_SOCKET_LEGS = 3.3
HOST_SOCKET_BODY = 5.0
HOST_SOCKET_DEPTH = 8.5
HOST_SOCKET_SRC = ("Wurth 613012243121",
                   "https://www.we-online.com/components/products/datasheet/613012243121.pdf",
                   "angled 2x6 socket, the demoboard's: legs 3.3, body 5.0, "
                   "8.5 deep")
HOST_ROWS = tuple(round(HOST_SOCKET_LEGS + HOST_SOCKET_BODY / 2 + d, 2)
                  for d in (-1.27, 1.27))
#: The adapter's plug: a right-angle 2x6 pin header with its 5.08 body on
#: the board, rows 1.27 and 3.81 from that face, the body's back 1.5 from
#: the near leg and 2.54 deep, 6.0 mm pins.
PLUG_ROWS = (1.27, 3.81)
PLUG_BODY = 5.08
PLUG_LEG_TO_BODY = 1.5
PLUG_BODY_DEPTH = 2.54
PLUG_PINS = 6.0
PLUG_SRC = ("Wurth 61301221021",
            "https://www.we-online.com/components/products/datasheet/61301221021.pdf",
            "angled 2x6 pin header: near leg 1.5 from the body, pins 6 long")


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
    #: The bought standoff between the adapter's holes and the Pi.
    standoff: str
    #: What the plates call the adapter's box.
    label: str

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


DIRECT = Stack(RASPMOD_DIRECT, SOCKET_H, False, "M2.5 x 6 F/F over a 0.5 washer",
               drawing_name("accessories", RASPMOD_DIRECT.key))
THT = Stack(RASPMOD_THT, THT_SOCKET_H, True, "M2.5 x 11 F/F", RASPMOD_THT.title)
SMT = Stack(RASPMOD_SMT, SOCKET_H, False, "M2.5 x 6 F/F over a 0.5 washer", RASPMOD_SMT.title)
