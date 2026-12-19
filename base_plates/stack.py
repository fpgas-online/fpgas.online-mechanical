"""The stack a Raspmod stands on, above a Raspberry Pi's top face.

Hand-written, from the connectors' datasheets, and read by everything that
judges what fits under the adapter: ``accessories/pi_under.py``, which says
which Pis fit, ``base_plates/design.py``, which builds the plates on it,
and the sheets.  It is here and not in ``design.py`` so that no generator
judges anything against a figure another generator writes later:
``plates.py`` repeats ADAPTER_UNDER for its readers, and is never where it
is read from for a verdict.

It imports nothing generated, so that ``accessories/pi_under.py`` and the
adapters' extractor can read it from a tree that has no adapter modules
yet.  The stacks built on it, one per adapter, are in
``base_plates/stacks.py``, which does read the generated adapters;
``SOCKET_H`` and ``ADAPTER_UNDER`` here are the direct Raspmod's.
"""

from __future__ import annotations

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
