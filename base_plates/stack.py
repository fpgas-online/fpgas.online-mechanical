"""The stack the direct Raspmod stands on, above a Raspberry Pi's top face.

Hand-written, from the connectors' datasheets, and read by everything that
judges what fits under the adapter: ``accessories/pi_under.py``, which says
which Pis fit, ``base_plates/design.py``, which builds the plates on it,
and the sheets.  It is here and not in ``design.py`` so that no generator
judges anything against a figure another generator writes later:
``plates.py`` repeats ADAPTER_UNDER for its readers, and is never where it
is read from for a verdict.

The adapter's own PCB thickness is not here: it is read from its board file
into ``accessories/raspmod_direct.py``, and it decides where the adapter's
top is, which nothing under the adapter is judged against.
"""

from __future__ import annotations

#: The socket that puts the adapter on the Pi.
SOCKET_H = 3.8
SOCKET_SRC = ("Kaweei CS25582-40G-M36-0A, Adafruit 2187",
              "https://www.adafruit.com/product/2187",
              "2x20 SMT socket, 3.8 tall")

#: The Pi's own header: 2.54 body, 8.5 to the pin tips, on every model.
PI_HEADER_BODY = 2.54
PI_HEADER_H = 8.5
PI_HEADER_SRC = ("Raspberry Pi 4 and 3B+ mechanical drawings",
                 "https://datasheets.raspberrypi.com/rpi4/raspberry-pi-4-mechanical-drawing.pdf",
                 "the 40-pin header: 2.54 body, 8.5 to the pin tips")

#: The socket's body sits on the Pi's header body, so this is where the
#: adapter's underside is above the Pi's top face: anything of the Pi under
#: the adapter taller than this stops it seating.
ADAPTER_UNDER = round(PI_HEADER_BODY + SOCKET_H, 2)
