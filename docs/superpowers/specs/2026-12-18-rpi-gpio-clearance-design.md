# The 40-pin header and what surrounds it, on five Raspberry Pis -- design

Date: 2026-12-18. Branch `rpi-gpio-clearance` in
`fpgas-online/fpgas.online-mechanical`, from `origin/main` at 0de1394.

## What is being made

1. **`RPI-GPIO`**, one sheet in the Raspberry Pi family: the 40-pin GPIO
   header and what a board sitting on it has to clear, on the Pi 3 Model B+,
   Pi 4 Model B, Pi 5, Pi Zero W and Pi Zero 2 W, every figure from the
   header's pin 1. `ACC-FIT-DRMOD` did this for one adapter on the Model B
   sized Pis; this one is adapter-independent and takes in the Zeros.
2. **`RPI-ZERO-W`** and **`RPI-ZERO-2W`**, the two Zeros' own board sheets,
   drawn by `render_board` like the other models, from data `extract.py`
   reads out of Raspberry Pi Ltd's drawings.
3. A corrected PoE header position in `accessories/pi_under.py` (see
   "Findings"), which redraws `ACC-FIT-DRMOD`.

## The data

### The Zeros are read from Raspberry Pi Ltd's PDFs

`datasheets.raspberrypi.com/rpizero/raspberry-pi-zero-w-mechanical-drawing.pdf`
and `rpizero2/raspberry-pi-zero-2-w-mechanical-drawing.pdf`; no DXF exists for
either (404). Both are vector. The Zero W's is a reduced plot on A4, scale
recovered as 0.6997 from its hole pattern, with its text drawn as outlines;
the Zero 2 W's is a 1:1 plot on a 110 x 100 page with real text. Each gives,
in millimetres: outline 65 x 30 R3, four holes 3.5 in from the edges on
58 x 23, the header's body 50.8 x 5 along the top edge, the microSD slot at
the left edge, the camera FPC connector at the right edge, and on the lower
edge the mini-HDMI (centre 12.4) and two micro-USB (41.4 and 54.0). The
Zero 2 W's also draws the header pin by pin, with pin 1 square. Neither
gives a height for anything. The holes: Zero W note "all holes M2.5", circle
measuring 2.77 on the reduced plot; Zero 2 W no note, circle measuring 2.68;
keep-out circles 5.97 and 5.98.

`extract.py` gains the two models: `find_origin` takes the hole spacing
(58 x 23 for a Zero), the HAT-fixed header is compared across models
*relative to the top edge* (the box is 1.0 to 6.0 from the edge on every
model; in board Y it cannot agree between a 56 and a 30 tall board), and the
rectangle pool for a PDF source also offers connected-run bounding boxes,
because the camera connector is not drawn as a closed rectangle. The Zero W
is a reduced plot, so it carries the existing +/-0.5 note.

Feature numbers stay the family's: 1 header, 2 power input. The Zeros add
micro-USB OTG as **8** and the microSD slot as **9**, the numbers
`orangepi_pc.py` already gives those parts, and the camera connector as
**12**, past the Orange Pi's 6 to 11; `extract.py` checks against
`orangepi_pc.FEATURE_NUMBERS` that no number is reused for another part.
They are a separate `ZERO_FEATURE_NUMBERS` so the three Model B sheets do
not gain "not on this board" rows for parts they do carry (camera, SD) but
deliberately do not draw. Mini-HDMI is not drawn, as HDMI is not on any Pi
sheet; the clearance sheet still lists it.

The Pmod HAT Adapter is not overlaid on a Zero. From the holes
(`accessories/parts.py` HAT_HOLES, 3.5 and 52.5 in a 56.5 outline, against
the Zero's at 3.5 and 26.5 in 30): its lower two holes are 49 - 23 = 26.0
below the Zero's MT1/MT2, 49 - 26.5 = 22.5 past the board's lower edge, and
its lower edge, 3.5 below its holes, 26.0 past that edge; only MT3/MT4 can
take a standoff and host JC hangs past the board. The note is computed from
the adapter's and the board's hole data, never from the adapter's edge.

### The datum

Pin 1, taken as the pin field's own corner: field centre minus (9.5 x 2.54,
1.27), which is (8.37, 51.23) on a Model B and (8.37, 25.23) on a Zero. The
DXF pads (7.57-9.17 x 50.43-52.03) and the Zero 2 W's pad circles (25.235)
confirm it. `boards.py` carries `pin1` as `y0 + 1.27` = 51.27, 0.04 off,
because the header box is drawn 5.0 tall from 50.0; that figure feeds the
base plates' Pi mapping and is left alone here (TODO.md), the sheet taking
its datum from the field so holes come out at the drawings' 1.27 and 4.77,
not 1.23 and 4.73.

### Clearance parts (hand-curated, `raspberry_pi/gpio_clearance.py`)

Each has X0..X1, Y0..Y1 in the model's frame, a Z, and says where every
figure came from; `assumed` marks a Z no drawing gives. The two parts
`accessories/pi_under.py` holds (PoE 3B+/4B, Pi 5 fan) are taken from there,
not retyped.

| Part | Models | Box (board frame) | Z | Source |
|---|---|---|---|---|
| PoE header 2x2 | 3B+, 4B | 3B+ (59.0,44.1)-(63.99,48.66); 4B (59.0,43.86)-(64.0,48.86); pins centred (61.5, 46.36) | 8.5 ASSUMED | DXF PARTS_TOP/PINS_TOP; 3B+ PDF "9.623" from the edge, 4B PDF "6.14" from MT4; no Z on either, taken as the 40-pin header's (same 2.54 header, Z-Height=8.5 on the 3B+/4B) |
| Wireless module can | 3B+ (6.6,36.16)-(17.1,49.36); 4B (6.6,36.1)-(17.4,49.1); 5 (7.2,35.76)-(17.68,48.84) | | not given; ASSUMED <= 2.5 (shield can) | DXF/PDF |
| USB stack, upper | 3B+ (69.3,39.65)-(87,53.57) | | 16.0 | 3B+ PDF label |
| Ethernet | 4B (66.65,37.99)-(88,53.5) | | 13.5 | 4B PDF label |
| USB stack, upper | 5 (70.92,40.8)-(87.24,53.16) | | 15.8 measured | Pi 5 side view: top at -50.85, PCB top -66.65 |
| Fan connector | 5 (65.24,48.96)-(68.28,54.96) | | 4.3 bare / 6.3 plugged | pi_under (JST SH) |
| UART connector | 5 (65.34,40.32)-(69.65,47.64) | | 2.9 ASSUMED (side-entry JST SH) | Pi 5 PDF outline, dimensioned 6 from MT4; identified by place and size |
| PoE+ header 2x2 | 5 (59.0,6.96)-(64.0,12.0), pins centred (61.5, 9.5) | | 8.5 ASSUMED | Pi 5 PDF pads |
| Header pin tips | 5 | | 8.57 measured; 3B+/4B label 8.5 | Pi 5 side view |
| Camera FPC | Zeros (61.6,6.93)-(65.0,23.05) | | not given; ASSUMED 3.0 | PDFs |
| microSD slot | Zeros (1.67,10.9)-(13.1,22.9), card to -2.3 (Zero W) | | not given; ASSUMED 2.0 | PDFs |
| micro-USB x2 | Zeros (37.66,-0.6)-(45.17,4.68), (50.26,-0.6)-(57.77,4.68) | | not given; ASSUMED 3.0 | PDFs |
| mini-HDMI | Zeros (6.96,-0.6)-(17.88,6.96) | | not given; ASSUMED 3.3 | PDFs |
| SoC / SiP | Zero W (19.68,6.96)-(31.8,19.0); Zero 2 W (37.68,7.5)-(49.92,19.72) | | not given; ASSUMED 2.0 | PDFs |

Small unnamed outlines under the header strip (none over 3.2 on a side on the
B models, the Zero W's two 5 x 2 pad pairs under pins 37-40) are a note, not
rows.

## The sheet

A3, like the family. Main view at 1:1: the five models superimposed on pin 1.
Aligned there, the Zeros' outline is the upper 30 mm of the Model B outline,
sharing its top edge, MT3 and MT4, so what the view shows is one top edge,
one header, two upper holes, and two lower edges with their holes; the HAT
envelope in phantom, placed by its holes on MT1 to MT4 (the spec dimensions
the 56.0/56.5 outline from the lower edge, holes 3.5 up and 49 apart, so an
SMT HAT's upper edge is 4.0 above MT3/MT4, Y +5.27, and its lower edge
-51.23). Line
types: continuous for what all five share; the three Model B types of
`RPI-ALL`; one new type for the two Zeros, which share every clearance part
but the SoC (checked in code before they are drawn once). A 2:1 detail of
the pin-40 end (PoE, fan, UART, stacks, camera connector, MT4) beside it.
Ordinate chains from pin 1. Balloons carry the clearance table's IDs, one
ring per model on a shared leader as `RPI-ALL` does.

Tables: HEADER AND HOLES (pin 1 to pin 39/40, body, top edge, MT3/MT4, the
lower holes and edge for B and Zero, side edges); CLEARANCE (ID, part, models,
X0 X1 Y0 Y1 from pin 1, Z, basis). Notes say what the drawings give and what
is ASSUMED, nothing the geometry already says.

Name: stem `rpi-gpio-clearance`, `RPI_NAMES["gpio-clearance"] = "gpio"`,
so `RPI-GPIO`. Zeros: keys `rpizero_w`, `rpizero_2w`, stems `rpizero-w`,
`rpizero-2w`, names `RPI-ZERO-W`, `RPI-ZERO-2W`. Bound after `RPI-ALL`,
before `RPI-OPIPC`.

## Findings

* `pi_under.py` has the 3B+/4B PoE header at (58.25, 49.86): 25.75 was added
  to the header's centre and 6.14 taken from the edge. On the 4B drawing
  25.75 is the SoC's X from MT3 and 6.14 runs from MT4 down to the PoE's
  centre; both DXFs put the 2x2 pads at 60.23/62.77 x 45.09/47.63, centre
  (61.5, 46.36), and the 3B+ PDF dimensions it 9.623 from the top edge. The
  verdict (CLASH under the direct Raspmod) stands: the body still reaches
  48.86, into the adapter's strip from 47.01.
* Neither B drawing gives the PoE header a Z; 8.5 is by analogy with the
  40-pin header and is now said to be.

## Order of work

fetch script and `dump_rpi_pdf` spacing; `extract.py` and `boards.py`;
`layout.py` rows; Zero sheets in the generator and README builder; the
clearance data and sheet; `pi_under` fix; render, look, `make check` under
the lock; commit outputs of this family and the accessories' fit sheet only;
PR.
