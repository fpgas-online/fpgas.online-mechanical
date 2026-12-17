"""What surrounds the 40-pin header on five Raspberry Pis, from its pin 1.

The data behind ``RPI-GPIO`` (``tools/drafting/rpi_gpio_sheet.py``): for the
Pi 3 Model B+, Pi 4 Model B, Pi 5, Zero W and Zero 2 W, every part near the
header that a board sitting on the header has to clear, with its height, and
where each figure was read from.  Outlines, holes and the header itself come
from ``boards.py``; this module holds what that file does not, which is the
parts no model sheet draws and every height.

Hand-curated, like ``accessories/pi_under.py``, and the two parts that file
already holds -- the 3B+/4B PoE header and the Pi 5 fan connector -- are
taken from it rather than typed again, so the two sheets that judge them
cannot disagree.  A part's box is in its model's own board frame, the frame
``boards.py`` uses; ``from_pin1`` puts it in the frame the sheet tabulates,
X along the header from pin 1's column and Y from pin 1's row, up towards
the board edge.

Heights.  The 3B+ and 4B drawings label a Z on their connectors and the
Pi 5 drawing has a 1:1 side view that can be measured; the Zero drawings
give no height for anything.  Every Z here says which of the three it is:
LABELLED on the drawing, MEASURED off the Pi 5's side view, or ASSUMED, and
an assumed figure says what it rests on.  The sheet prints the word with the
number, because a height a designer copies into a keep-out is the one figure
on these sheets that is not always from a drawing.
"""

from __future__ import annotations

from dataclasses import dataclass

from accessories.parts import (HAT_HEIGHT_SMT, HAT_HEIGHT_TH, HAT_HOLE_LAND,
                               HAT_HOLES, HAT_SPEC_SOURCE, HAT_WIDTH)
from accessories.pi_under import CLASH_PARTS, JST_SH, POE_CENTRE
from raspberry_pi.boards import BOARDS

DOC = "https://datasheets.raspberrypi.com"
DRAWING = {
    "rpi3bplus": f"{DOC}/rpi3/raspberry-pi-3-b-plus-mechanical-drawing.dxf",
    "rpi4b": f"{DOC}/rpi4/raspberry-pi-4-mechanical-drawing.dxf",
    "rpi5": f"{DOC}/rpi5/raspberry-pi-5-mechanical-drawing.pdf",
    "rpizero_w": f"{DOC}/rpizero/raspberry-pi-zero-w-mechanical-drawing.pdf",
    "rpizero_2w": f"{DOC}/rpizero2/raspberry-pi-zero-2-w-mechanical-drawing.pdf",
}
#: The Raspberry Pi HAT board mechanical specification, whose envelope the
#: sheet draws in phantom and whose hole figures it quotes: 65 x 56 for a
#: through-hole header, 65 x 56.5 for an SMT one, R3 corners, the four
#: holes on the Pi's 58 x 49, drilled to 2.75 +/-0.05, with a land of at
#: least 6.2.  The figures are accessories/parts.py's, which the Pmod HAT
#: Adapter is drawn from; one copy, these two under the names the sheet
#: uses.
HAT_HEIGHT = HAT_HEIGHT_TH
HAT_KEEPOUT = HAT_HOLE_LAND

#: The five models, in sheet order, and the ``boards.py`` entry each is
#: drawn from.  The 3B+ shares the 3B's sheet (its DXF is read and required
#: to match), so it has no entry of its own.
MODELS = ("rpi3bplus", "rpi4b", "rpi5", "rpizero_w", "rpizero_2w")
BOARD_OF = {"rpi3bplus": "rpi3b", "rpi4b": "rpi4b", "rpi5": "rpi5",
            "rpizero_w": "rpizero_w", "rpizero_2w": "rpizero_2w"}
MODEL_NAME = {"rpi3bplus": "Pi 3B+", "rpi4b": "Pi 4B", "rpi5": "Pi 5",
              "rpizero_w": "Zero W", "rpizero_2w": "Zero 2 W"}
ZEROS = ("rpizero_w", "rpizero_2w")
MODEL_BS = ("rpi3bplus", "rpi4b", "rpi5")

#: How a Z was arrived at.
LABELLED, MEASURED, ASSUMED = "LABELLED", "MEASURED", "ASSUMED"

#: The Pi 5 drawing's side view, measured: the PCB's upper face is the long
#: line at Y -66.65 of the plan's frame, the pin tips end at -58.08, the
#: USB stack's top is at -50.85 and the Ethernet jack's at -52.76.  A 1:1
#: plot, so a few hundredths of noise on each; the figures are kept to one
#: decimal.
PI5_PIN_TIPS = 8.6
PI5_USB_STACK = 15.8
PI5_ETHERNET = 13.9
PI5_SIDE_VIEW = ("Pi 5 drawing, side view at 1:1, measured: pin tips 8.57 "
                 "and the USB stack 15.80 and the Ethernet jack 13.89 above "
                 "the PCB's upper face")

#: The pin tips above the board's upper face, as the 3B+ and 4B drawings
#: label the header (Z-Height=8.5 / Z=8.5), which the Pi 5's side view
#: confirms.  The Zero drawings show the header unpopulated: the Zero W and
#: Zero 2 W ship without pins unless bought as the WH or 2WH, which carry
#: the same header.
HEADER_Z = 8.5


@dataclass(frozen=True)
class Part:
    """A part near the header, in its models' own board frame."""

    key: str
    label: str
    #: The models, from MODELS, that carry it at this box.
    models: tuple[str, ...]
    x0: float
    y0: float
    x1: float
    y1: float
    #: Height above the board's upper face, and how it is known.
    z: float
    basis: str
    #: Where the box and the height come from.
    source: str
    #: Z with a plug in, where that is taller and how the part is used.
    plugged: float | None = None
    #: Each model's own box, where the models put the part a few tenths
    #: apart: the row's box is then their union, and the view draws each
    #: model's own in its own line type rather than the union three times.
    per_model: dict | None = None

    @property
    def box(self) -> tuple[float, float, float, float]:
        return (self.x0, self.y0, self.x1, self.y1)


def _feature(board: str, key: str):
    return next(f for f in BOARDS[board].features if f.key == key)


def header(model: str):
    """The 40-pin header on *model*, from boards.py."""
    return _feature(BOARD_OF[model], "gpio40")


def pin1(model: str) -> tuple[float, float]:
    """Pin 1 in *model*'s board frame: the pin field's own corner.

    The field's lowest-X, lowest-Y pin, which is the inner row at the SD
    card end on every model: the square pad on the Pi 5 and Zero 2 W
    drawings, and the DXFs' pad centres (7.57 to 9.17 by 50.43 to 52.03 on
    the 4B, so (8.37, 51.23)).  Not the feature's ``pin1`` attribute, which
    the extractor writes as the box's lower edge plus 1.27 and so sits 0.04
    above the pad, the box being 5.0 tall from 50.0; the base plates are
    built on that figure and it is left to them (TODO.md).  From the field,
    the holes and the upper edge come out at the drawings' 1.27 and 4.77.
    """
    return min(header(model).pin_centres())


def from_pin1(model: str, box) -> tuple[float, float, float, float]:
    """*box* in *model*'s frame, re-expressed from pin 1."""
    px, py = pin1(model)
    return (round(box[0] - px, 2), round(box[1] - py, 2),
            round(box[2] - px, 2), round(box[3] - py, 2))


def to_pin1(model: str, x: float, y: float) -> tuple[float, float]:
    px, py = pin1(model)
    return round(x - px, 2), round(y - py, 2)


# --- the parts ------------------------------------------------------------

_POE = next(p for p in CLASH_PARTS if p.label.startswith("PoE header"))
_FAN = next(p for p in CLASH_PARTS if p.label.startswith("Fan connector"))


def _stack(model: str, key: str, z: float, basis: str, source: str) -> Part:
    """A USB or Ethernet connector of a Model B, its box from boards.py,
    named for what it is here: the stack nearest the header."""
    f = _feature(BOARD_OF[model], key)
    label = "Ethernet jack" if f.kind == "ethernet" else "USB stack, upper"
    return Part(f"{key}_{model}", label, (model,), f.x0, f.y0, f.x1, f.y1,
                z, basis, f"{f.label}: {source}")


#: What each Zero drawing gives for a part boards.py does not extract,
#: read off the plot in that drawing's own board frame, so that _zero_part
#: can hold the two drawings to each other for it as for the rest.
ZERO_READINGS = {
    # The lower edge's mini-HDMI, dimensioned 12.4 to its centre on both.
    "hdmi": {"rpizero_2w": (6.96, -0.6, 17.88, 6.96),
             "rpizero_w": (6.96, -0.6, 17.88, 6.96)},
}


def _zero_box(model: str, key: str) -> tuple[float, float, float, float]:
    if key in ZERO_READINGS:
        return ZERO_READINGS[key][model]
    f = _feature(model, key)
    return (f.x0, f.y0, f.x1, f.y1)


def _zero_part(key: str, label: str, z: float, source: str) -> Part:
    """A part both Zeros carry, boxed by the Zero 2 W's 1:1 plot.

    The Zero W's reduced plot is required to put it within ZERO_AGREE of
    the same place, so the two are drawn once and tabulated once.  Every
    part drawn once for the Zeros goes through here, the ones boards.py
    extracts and the ones ZERO_READINGS types, so the sheet's claim that
    the two drawings agree on all of them is checked for all of them.
    """
    a = _zero_box("rpizero_2w", key)
    b = _zero_box("rpizero_w", key)
    spread = max(abs(u - v) for u, v in zip(a, b))
    if spread > ZERO_AGREE:
        raise SystemExit(
            f"gpio_clearance: the Zero W and Zero 2 W drawings put the "
            f"{label} {spread:.2f} mm apart, over {ZERO_AGREE}; draw it per "
            "model rather than once for both")
    return Part(key, label, ZEROS, *a, z, ASSUMED, source)


#: How far apart the two Zero drawings may put a part that is drawn once.
#: The Zero W's plot is reduced and carries a few tenths of noise.
ZERO_AGREE = 0.25

#: What a Zero's drawing gives: every X and Y, and no Z.  The assumed
#: heights rest on the nearest figure a Raspberry Pi drawing does give,
#: named in each source.
_ZERO_NO_Z = "the Zero drawings give no height"

PARTS: tuple[Part, ...] = (
    Part("poe", "PoE header, 2x2", ("rpi3bplus", "rpi4b"),
         _POE.x0, _POE.y0, _POE.x1, _POE.y1, _POE.z, ASSUMED,
         f"{_POE.source}; the 3B+ draws the body 4.56 up, the 4B 5.0; "
         f"pins centred ({POE_CENTRE[0]:g}, {POE_CENTRE[1]:g}), on MT4's X"),
    Part("wireless", "Wireless module, canned", ("rpi3bplus", "rpi4b", "rpi5"),
         6.6, 35.76, 17.68, 49.36, 2.5, ASSUMED,
         "The 10.5 x 13 can under pins 1 to 8, each drawing's own box; the "
         "row's is their union. No drawing gives its height; 2.5 is an upper "
         "bound for a shield can of this size",
         per_model={"rpi3bplus": (6.6, 36.16, 17.1, 49.36),
                    "rpi4b": (6.6, 36.1, 17.4, 49.1),
                    "rpi5": (7.2, 35.76, 17.68, 48.84)}),
    _stack("rpi3bplus", "usb_a_1", 16.0, LABELLED,
           "3B+ drawing, Z-Height=16.0; box from boards.py"),
    _stack("rpi4b", "ethernet", 13.5, LABELLED,
           "4B drawing, Z=13.5; box from boards.py"),
    _stack("rpi5", "usb_a_1", PI5_USB_STACK, MEASURED,
           f"{PI5_SIDE_VIEW}; box from boards.py"),
    Part("fan", "Fan connector, JST SH", ("rpi5",),
         _FAN.x0, _FAN.y0, _FAN.x1, _FAN.y1, 4.3, ASSUMED,
         f"{_FAN.source}; 4.3 is JST's top-entry SH height, {JST_SH}",
         plugged=_FAN.z),
    Part("uart", "UART connector, JST SH", ("rpi5",),
         65.34, 40.32, 69.65, 47.64, 4.3, ASSUMED,
         "Pi 5 drawing: a 4.3 x 7.3 outline under the fan connector, "
         "dimensioned 6 from MT4, the debug UART by where the Debug Probe "
         "plugs in; identification by place, UNVERIFIED. Whether it is a "
         "top-entry SH (4.3 tall) or a side-entry one (2.9) is not "
         f"established, so the taller is taken, {JST_SH}", plugged=6.3),
    Part("poe5", "PoE+ header, 2x2", ("rpi5",),
         59.0, 6.96, 64.0, 12.0, HEADER_Z, ASSUMED,
         "Pi 5 drawing: pads at X 60.23 and 62.77, Y 8.23 and 10.77, body "
         "5 x 5, beside the Ethernet jack on MT2's X. No Z: taken as the "
         "40-pin header's, the same kind of header"),
    _zero_part("camera", "Camera FPC, 22-way 0.5 mm", 3.0,
               f"{_ZERO_NO_Z}; the 4B labels its larger 15-way 1.0 mm camera "
               "connector 5.5, and a 22-way 0.5 mm flip-lock part is lower: "
               "3.0 until a part is identified"),
    _zero_part("sd", "microSD card slot", 2.0,
               f"{_ZERO_NO_Z}; a push-push microSD socket, catalogue class 1.5 "
               "to 2.0, no part identified. The Zero W drawing shows the card "
               "2.3 past the edge"),
    _zero_part("usb_otg", "micro-USB OTG", 3.0,
               f"{_ZERO_NO_Z}; the 4B labels its micro-HDMI 3.0 and USB-C 3.2, "
               "receptacles of the same class"),
    _zero_part("usb_power", "micro-USB power", 3.0,
               f"{_ZERO_NO_Z}; as the OTG port"),
    _zero_part("hdmi", "mini-HDMI", 3.3,
               "both Zero drawings, centred 12.4 from the left edge "
               f"(dimensioned); {_ZERO_NO_Z}, 3.3 is a mini-HDMI receptacle's "
               "catalogue class, above the 4B's micro-HDMI at 3.0"),
    Part("soc_w", "SoC, BCM2835 PoP", ("rpizero_w",),
         19.68, 6.96, 31.8, 19.0, 2.0, ASSUMED,
         f"Zero W drawing, the 12 x 12 outline; {_ZERO_NO_Z}, 2.0 bounds a "
         "PoP BGA"),
    Part("soc_2w", "SiP, RP3A0", ("rpizero_2w",),
         37.68, 7.5, 49.92, 19.72, 2.0, ASSUMED,
         f"Zero 2 W drawing, the 12.2 x 12.2 outline; {_ZERO_NO_Z}, 2.0 "
         "bounds the package"),
)

for _p in PARTS:
    if _unknown := set(_p.models) - set(MODELS):
        raise SystemExit(f"gpio_clearance: {_p.label} names {sorted(_unknown)}")
    if _p.per_model is not None:
        if set(_p.per_model) != set(_p.models):
            raise SystemExit(f"gpio_clearance: {_p.label} has per-model boxes "
                             "for other models than it names")
        _u = (min(b[0] for b in _p.per_model.values()), min(b[1] for b in _p.per_model.values()),
              max(b[2] for b in _p.per_model.values()), max(b[3] for b in _p.per_model.values()))
        if any(abs(a - b) > 0.005 for a, b in zip(_u, _p.box)):
            raise SystemExit(f"gpio_clearance: {_p.label}'s box {_p.box} is not the "
                             f"union of its models' {_u}")
    if _p.basis not in (LABELLED, MEASURED, ASSUMED):
        raise SystemExit(f"gpio_clearance: {_p.label} has basis {_p.basis!r}")


def parts_on(model: str) -> tuple[Part, ...]:
    return tuple(p for p in PARTS if model in p.models)


#: The stacks beyond the header end on the Model Bs, every one, with the Z
#: the drawings give them: for the view, where each model's three are drawn
#: in its line type as RPI-ALL draws them, and for the note that says how
#: far the nearest face stands past the HAT's edge.
STACK_Z = {
    ("rpi3bplus", "usb_a_1"): (16.0, LABELLED), ("rpi3bplus", "usb_a_2"): (16.0, LABELLED),
    ("rpi3bplus", "ethernet"): (13.5, LABELLED),
    ("rpi4b", "ethernet"): (13.5, LABELLED), ("rpi4b", "usb_a_1"): (16.0, LABELLED),
    ("rpi4b", "usb_a_2"): (16.0, LABELLED),
    ("rpi5", "usb_a_1"): (PI5_USB_STACK, MEASURED), ("rpi5", "usb_a_2"): (PI5_USB_STACK, MEASURED),
    ("rpi5", "ethernet"): (PI5_ETHERNET, MEASURED),
}


def stacks(model: str):
    """(feature, z, basis) for each USB and Ethernet connector of a Model B."""
    out = []
    for f in BOARDS[BOARD_OF[model]].features:
        if f.kind in ("usb_a", "ethernet"):
            z, basis = STACK_Z[(model, f.key)]
            out.append((f, z, basis))
    return out


def hat_box(model: str) -> tuple[float, float, float, float]:
    """The HAT specification's envelope on *model*, in its frame, placed by
    its holes: the specification dimensions the outline from the LOWER
    edge, holes 3.5 up and 49 apart, so with the HAT's upper two holes on
    MT3 and MT4 its upper edge stands 4.0 above them with an SMT header
    (56.5 - 52.5), 0.5 above the Pi's own edge, and its lower edge 3.5
    below its lower holes.  Every figure is parts.py's HAT_HOLES and
    heights; nothing is measured from the Pi's edge."""
    hat_mt3 = min((h for h in HAT_HOLES if h[1] == max(y for _, y in HAT_HOLES)),
                  key=lambda h: h[0])
    pi_mt3 = next(h for h in BOARDS[BOARD_OF[model]].holes if h.label == "MT3")
    x0, y0 = pi_mt3.x - hat_mt3[0], pi_mt3.y - hat_mt3[1]
    return (x0, y0, x0 + HAT_WIDTH, y0 + HAT_HEIGHT_SMT)
