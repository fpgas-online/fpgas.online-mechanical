"""The composite Raspberry Pi the direct Raspmod's fit sheet draws itself over.

The outline, holes and header every Model B sized Pi shares, with the parts
of ``pi_under.py`` on it, and the adapter placed on it pin 1 on pin 1.  It
reads the adapter's extracted data, so it is for the sheets, which run
after the extractors; which Pis fit is ``pi_under.py``'s, which reads
nothing generated.
"""

from __future__ import annotations

from dataclasses import replace

from accessories.pi_under import CLASH_PARTS
from accessories.raspmod_direct import PI_PIN1, RASPMOD_DIRECT
from base_plates.stack import ADAPTER_UNDER, PI_HEADER_BODY, SOCKET_H
from raspberry_pi.boards import BOARDS as RPI
from tinytapeout.mounting_plate.plate import PMOD_SLOT_X
from tools.schema import BoardSpec, Feature, turned


def pi_under_adapter() -> BoardSpec:
    """The composite Pi, in the Pi's own frame.

    The outline, the four mounting holes and the 40-pin header are the same
    on every Model B sized Pi (``raspberry_pi/extract.py`` checks the
    header); the Pi 5's two extra holes are drawn too, since a wider board
    may want to know.  Each part under the adapter is a feature named with
    its model and height, and the notes say which clash.
    """
    pi5 = RPI["rpi5"]
    header = next(f for f in pi5.features if f.key == "gpio40")
    features = [replace(header, note="", number=None)]
    for p in CLASH_PARTS:
        features.append(Feature(key=p.label.split(",")[0].lower().replace(" ", "_"),
                                label=f"{p.label}: Z {p.z:g}, {p.verdict}", kind="connector",
                                x0=p.x0, y0=p.y0, x1=p.x1, y1=p.y1, note=p.source))
    # One note: what the boxes are judged against.  Which models fit is the
    # adapter's own note, and each part's height is on its label.
    notes = [f"The adapter's underside is {ADAPTER_UNDER} above the Pi's top face (its "
             f"header body {PI_HEADER_BODY}, the socket {SOCKET_H}): a part of the Pi "
             "under it taller than "
             "that stops it seating. Every model's USB and Ethernet stack stands beyond "
             "the adapter's end and is not drawn."]
    return replace(
        pi5,
        key="pi-under-adapter",
        title="Raspberry Pi, every Model B sized model",
        subtitle="What is under the direct Raspmod",
        features=tuple(features),
        pmods=(),
        notes=tuple(notes),
        sources=(),
    )


def pi_pin1() -> tuple[float, float]:
    """The Pi's pin 1, from the header every model shares."""
    return next(f for f in RPI["rpi5"].features if f.key == "gpio40").pin1


def turn_centre() -> tuple[float, float]:
    """The point the Pi is turned about to lie under the adapter.

    The adapter sits pin 1 on pin 1, which is a half turn, so the Pi in
    the adapter's frame is the Pi turned about the midpoint of the two
    pins 1; the same turn takes the adapter's frame back to the Pi's.
    """
    p1 = pi_pin1()
    return ((p1[0] + PI_PIN1[0]) / 2, (p1[1] + PI_PIN1[1]) / 2)


def host_pitch() -> float:
    return PMOD_SLOT_X[1] - PMOD_SLOT_X[0]


def fourth_plug() -> Feature:
    """Where a fourth plug would go: one host pitch beyond P3.

    A feature with a pin field rather than a Pmod, since it is a question
    and not a part: a Pmod would be dimensioned and tabled as a host.
    """
    p3 = max((p for p in RASPMOD_DIRECT.pmods if p.role == "plug"), key=lambda p: p.cx)
    pitch = host_pitch()
    half = p3.pin_span / 2 + 1.3
    return Feature(key="p4", label="P4?", kind="connector",
                   x0=round(p3.cx + pitch - half, 2), y0=round(p3.cy - p3.row_span / 2 - 1.3, 2),
                   x1=round(p3.cx + pitch + half, 2), y1=round(p3.cy + p3.row_span / 2 + 1.3, 2),
                   pins=(p3.columns, p3.rows), pin1=(round(p3.pin1_x + pitch, 2), p3.pin1_y))


def grown_edge() -> Feature:
    """The edge a board four plugs wide would have."""
    o = RASPMOD_DIRECT.outline
    return Feature(key="four_plugs", label="board edge, four plugs",
                   kind="outline", x0=0.0, y0=0.0, x1=round(o.width + host_pitch(), 2),
                   y1=o.height)


def pi_under_direct() -> BoardSpec:
    """The composite Pi in the adapter's frame, with P4 and the grown edge."""
    cx, cy = turn_centre()
    under = turned(pi_under_adapter(), cx, cy)
    return replace(under, features=under.features + (fourth_plug(), grown_edge()))


def adapter_on_pi() -> tuple[float, float, float, float]:
    """The adapter's footprint in the Pi's frame: x0, y0, x1, y1."""
    cx, cy = turn_centre()
    o = RASPMOD_DIRECT.outline
    xs = [2 * cx - x for x in (0.0, o.width)]
    ys = [2 * cy - y for y in (0.0, o.height)]
    return (round(min(xs), 2), round(min(ys), 2), round(max(xs), 2), round(max(ys), 2))
