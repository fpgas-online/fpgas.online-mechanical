"""What a Raspberry Pi has under the direct Raspmod, and so which Pis it fits.

The adapter sits on a Pi's 40-pin header with its underside ADAPTER_UNDER
above the Pi's top face, so anything on the Pi inside the adapter's
footprint and taller than that stops it seating.  This module is the list
of such parts across the models, each read off the model's own drawing,
the verdict on each, and from those which models fit: the one place every
sheet that says so takes it from.

It reads nothing generated.  The stack is hand-written in
``base_plates/stack.py``, and the parts are typed here from the drawings,
so the adapter's extractor can say which Pis fit while it writes the very
module the composite drawing (``pi_composite.py``) reads the adapter from,
and ``base_plates/design.py`` can judge against the same figure it builds
the plates on.

Only the parts inside the adapter's footprint are here.  The USB and
Ethernet stacks of every model stand beyond its far end (X 65.65 in the
Pi's frame; the nearest, the 4B's Ethernet, starts at 66.65) and are left
off; ``base_plates/design.py`` judges them too, against the boards' data,
and stops if its list of the Pis that fit differs from this one's.
"""

from __future__ import annotations

from dataclasses import dataclass

from base_plates.stack import ADAPTER_UNDER


@dataclass(frozen=True)
class Model:
    """A Raspberry Pi model the adapter may go on."""

    key: str
    #: How a note names it: "Pi 3B", and in full "Raspberry Pi 3 Model B".
    short: str
    long: str
    #: The key of the sheet in raspberry_pi/boards.py that draws it.  The
    #: 3B+ shares the 3B's.
    board: str


MODELS = (
    Model("rpi3b", "Pi 3B", "Raspberry Pi 3 Model B", "rpi3b"),
    Model("rpi3bplus", "Pi 3B+", "Raspberry Pi 3 Model B+", "rpi3b"),
    Model("rpi4b", "Pi 4B", "Raspberry Pi 4 Model B", "rpi4b"),
    Model("rpi5", "Pi 5", "Raspberry Pi 5", "rpi5"),
)


@dataclass(frozen=True)
class ClashPart:
    """A part on some Raspberry Pi model that lies under the adapter."""

    label: str
    #: The keys, in MODELS, of the models that carry it.
    models: tuple[str, ...]
    x0: float
    y0: float
    x1: float
    y1: float
    #: Height above the Pi's top face.
    z: float
    source: str
    #: When Z is reached, if not always: "when a fan is plugged in".
    judged: str = ""
    #: What stands Z tall, when it is not the part: "the plug in a Pi 5's
    #: fan connector".
    top: str = ""

    @property
    def clashes(self) -> bool:
        return self.z > ADAPTER_UNDER

    @property
    def margin(self) -> float:
        """How far the part's top is below the adapter's underside."""
        return round(ADAPTER_UNDER - self.z, 2)

    @property
    def verdict(self) -> str:
        """CLASH, NO MARGIN or clears; see :data:`MIN_MARGIN`."""
        if self.clashes:
            return "CLASH"
        return "NO MARGIN" if self.margin < MIN_MARGIN else "clears"


#: Below this a part under the adapter is not called clear.  The heights
#: it is judged by are catalogue reference values, and the adapter's
#: underside is the sum of two nominal parts (header body 2.54, socket
#: 3.8); none of them holds to better than a few tenths.
MIN_MARGIN = 0.25

#: Where the Pi 5's fan connector is, in Raspberry Pi's words, and the
#: connector family the 3.0 x 6.0 outline on its drawing is.
RPI_DOCS = "https://www.raspberrypi.com/documentation/computers/raspberry-pi.html"
RPI_DOCS_FAN = f"{RPI_DOCS}, Raspberry Pi 5 fan connector"
JST_SH = "https://www.jst-mfg.com/product/pdf/eng/eSH.pdf"

#: The PoE header's pin field: a 2x2 on the 2.54 pitch whose pins the 4B
#: and 3B+ DXFs (layer PINS_TOP) both put at X 60.23 and 62.77, Y 45.09 and
#: 47.63, so centred on MT4's X and 6.14 below it.  The 4B drawing's "6.14"
#: runs down from MT4, not from the board edge, and its "25.75" locates the
#: SoC from MT3, not this header from the 40-pin's centre: read those two
#: ways it was placed at (58.25, 49.86), 3.25 left and 3.5 up of where the
#: pins are.  The 3B+ drawing dimensions it 9.623 from the upper edge,
#: which is 46.377.  The body drawn round the pins is 5.0 across on both
#: and 5.0 (4B) or 4.56 (3B+) up; the box here is the 4B's.
POE_PINS = ((60.23, 45.09), (62.77, 45.09), (60.23, 47.63), (62.77, 47.63))
POE_CENTRE = (61.5, 46.36)

CLASH_PARTS = (
    ClashPart("PoE header, 3B+ and 4B", ("rpi3bplus", "rpi4b"),
              59.0, 43.86, 64.0, 48.86, 8.5,
              "Pi 4 and 3B+ DXFs, PINS_TOP: a 2x2 on the 2.54 pitch centred "
              "6.14 below MT4 on its X, body 5 x 5 on the 4B; the 3B+ PDF "
              "dimensions it 9.623 from the upper edge. Neither drawing gives "
              "it a Z: 8.5 is the 40-pin header's, the same kind of header, "
              "ASSUMED"),
    # The drawing names no part.  The outline is 6.0 along the edge and 3.0
    # across: JST's SH catalogue gives a top-entry header B = 6.0 by 2.9
    # for 4 ways only (3 ways is 5.0), and Raspberry Pi's documentation puts
    # the Pi 5's one 4-pin JST-SH, the fan connector, "in the upper right of
    # the board, between the 40-pin GPIO header and the USB 2.0 ports",
    # which is where this is.  (The same page puts the 2-pin RTC battery
    # connector at the bottom edge, right of the USB-C connector; this was
    # first taken for the 3-pin debug UART.)  It is judged with a fan plugged
    # in, since that is how it is used: the header is 4.3 tall (4.25 + 0.05),
    # a mated SHR plug 6.3, JST's top-entry assembly drawing, a reference
    # value; the plug's wires leave its top.
    ClashPart("Fan connector, Pi 5", ("rpi5",),
              65.24, 48.99, 68.24, 54.98, 6.3,
              "Pi 5 drawing: a 3.0 x 6.0 outline beside MT4, a 4-way JST SH header "
              "by its size, the fan connector by where Raspberry Pi puts it. Z is a "
              "fan plug in it, JST's reference figure; where its wires leave it is "
              "UNVERIFIED",
              judged="when a fan is plugged in", top="the plug in a Pi 5's fan connector"),
)
for _p in CLASH_PARTS:
    if _unknown := set(_p.models) - {m.key for m in MODELS}:
        raise SystemExit(f"pi_under: {_p.label} names models {sorted(_unknown)} not in MODELS")


def parts_on(model_key: str) -> tuple[ClashPart, ...]:
    if model_key not in {m.key for m in MODELS}:
        raise SystemExit(f"no Raspberry Pi model {model_key!r} in pi_under.MODELS")
    return tuple(p for p in CLASH_PARTS if model_key in p.models)


def verdict_on(model_key: str) -> str:
    """CLASH if any part of the model's clashes, else NO MARGIN if any has
    none, else clears."""
    verdicts = {p.verdict for p in parts_on(model_key)}
    for v in ("CLASH", "NO MARGIN"):
        if v in verdicts:
            return v
    return "clears"


def fitting() -> tuple[Model, ...]:
    """The models the adapter seats on, NO MARGIN included."""
    return tuple(m for m in MODELS if verdict_on(m.key) != "CLASH")


def excluded() -> tuple[Model, ...]:
    return tuple(m for m in MODELS if verdict_on(m.key) == "CLASH")


def part_name(p: ClashPart) -> str:
    """The part's name for running text: "fan connector", but "PoE header"."""
    name = p.label.split(", ")[0]
    first = name.split()[0]
    return name if any(c.isupper() for c in first[1:]) else name[0].lower() + name[1:]


def _name(m: Model, style: str) -> str:
    return {"short": m.short, "long": m.long}[style]


def fits_line(style: str = "short") -> str:
    """The models that fit, as a headline says them.

    "a Pi 3B; a Pi 5 only with NO MARGIN when a fan is plugged in": a model
    with a part that has no margin is not simply said to fit.  A model with
    a part that clashes is not in it at all.
    """
    fits = fitting()
    if not fits:
        raise SystemExit("no Raspberry Pi model fits under the adapter: every one "
                         "has a part that clashes, see accessories/pi_under.py")
    plain = [_name(m, style) for m in fits if verdict_on(m.key) == "clears"]
    out = ["a " + " or a ".join(plain)] if plain else []
    for m in fits:
        if verdict_on(m.key) != "NO MARGIN":
            continue
        when = sorted({p.judged for p in parts_on(m.key)
                       if p.verdict == "NO MARGIN" and p.judged})
        out.append(f"a {_name(m, style)} only with NO MARGIN"
                   + (f" {' or '.join(when)}" if when else ""))
    return "; ".join(out)


def not_line(style: str = "short") -> str:
    """The models that do not fit and why, or "" if every one fits.

    "a Pi 3B+ or a Pi 4B, whose PoE header, 8.5 tall, is under it".
    """
    out = []
    for p in CLASH_PARTS:
        if not p.clashes:
            continue
        names = [_name(m, style) for m in MODELS if m.key in p.models]
        out.append(f"a {' or a '.join(names)}, whose {part_name(p)}, "
                   f"{p.z:g} tall, is under it")
    return "; ".join(out)


def fit_sentence(style: str = "short", fits: str = "FITS", nots: str = "NOT") -> str:
    """Which models fit and which do not, for a note: every sheet that says
    it says it with this, so none can disagree with another."""
    out = f"{fits} {fits_line(style)}."
    if nl := not_line(style):
        out += f" {nots} {nl}."
    return out


def excluded_reasons(style: str = "long") -> tuple[tuple[str, str], ...]:
    """(model, the parts that clash on it) for each model that does not fit."""
    return tuple(
        (_name(m, style), ", ".join(f"{p.label} ({p.z:g} mm)" for p in parts_on(m.key)
                                    if p.clashes))
        for m in excluded())


def margin_notes() -> list[str]:
    """A plain sentence for each part that clears by less than MIN_MARGIN.

    The headline that says which Pis fit carries the NO MARGIN (see
    :func:`fits_line`); this is the figure behind it, for a sheet that has
    no note of the part's own.
    """
    out = []
    for p in CLASH_PARTS:
        if p.verdict != "NO MARGIN":
            continue
        models = " or a ".join(m.short for m in MODELS if m.key in p.models)
        lead = f"{p.judged[0].upper()}{p.judged[1:]}, " if p.judged else ""
        top = p.top or f"the {part_name(p)} of a {models}"
        if not lead:
            top = top[0].upper() + top[1:]
        out.append(f"{lead}{top} stands {p.z:g}, {p.margin:.2f} under the adapter's "
                   "edge: try one first.")
    return out
