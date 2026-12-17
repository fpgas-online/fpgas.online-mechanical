# Raspberry Pi

The Raspberry Pi boards a Tiny Tapeout demo board is usually paired with, and
boards that are not Raspberry Pis but take their HATs. Each of `RPI-3B`,
`RPI-4B`, `RPI-5` and `RPI-OPIPC` draws one board with a
[Digilent Pmod HAT Adapter](../accessories/README.md) overlaid, so the Pmod
host positions can be read off directly; `RPI-ALL` draws the three Model B
sized Raspberry Pi models on the one 85 x 56 outline they share.
`RPI-ZERO-W` and `RPI-ZERO-2W` draw the two Zeros, 65 x 30, without the
adapter, which cannot be bolted to them (the sheet says why, from the data).
`RPI-GPIO` draws the 40-pin header and what surrounds it on five models --
the 3B+, 4B, 5, Zero W and Zero 2 W -- from the header's pin 1: the holes
and edges from that datum, and every part a board on the header has to
clear, with its height and where the height comes from.

The Pi 5 is drawn a second time, with a different part on it, on
[`ACC-HAT-M2POE`](../accessories/README.md): an Acorn CLE-215+ in a Waveshare
PoE M.2 HAT+ (B). That sheet is filed with the accessories because what is new
on it is the accessory, and because the data behind it is hand-curated where
everything in this directory is generated.

| | |
|---|---|
| `boards.py` | **Generated.** Every Raspberry Pi drawn here |
| `extract.py` | Reads Raspberry Pi Ltd's own drawings and writes `boards.py` |
| `gpio_clearance.py` | Hand-curated: what surrounds the 40-pin header on five models, each part's box, its height and what the height rests on; the data behind `RPI-GPIO` |
| `orangepi_pc.py` | Hand-curated: the Orange Pi PC, every reading it was measured from, and the figures and tolerance worked out from them |
| `measure_orangepi_pc.py` | Photogrammetry for the Orange Pi PC |
| `crosscheck_orangepi_pc.py` | Reads the Orange Pi PC out of other people's models of it |
| `verify_orangepi_pc.py` | Holds the Orange Pi PC's figures to checks they were not fitted to; run by `make check` |
| `output/` | The `RPI-…` sheets, as SVG and PDF, and `raspberry-pi-sheets.pdf`, all of them bound into one document |

```sh
tools/fetch_raspberry_pi.sh                           # once, needs network
uv run --no-project --with ezdxf --with pdfplumber python raspberry_pi/extract.py
```

## The sheets

<!-- sheets:begin -->

Each thumbnail links to the PDF. The same sheet is also there as SVG.

<table>
<tr>
<td width="33%" valign="top" align="center">
<a href="output/rpi3b.pdf"><img src="output/previews/rpi3b.png" width="270" alt="RPI-3B Raspberry Pi 3 Model B and B+"></a><br>
<b>RPI-3B</b> Raspberry Pi 3 Model B and B+<br>85 x 56 mm, both models
</td>
<td width="33%" valign="top" align="center">
<a href="output/rpi4b.pdf"><img src="output/previews/rpi4b.png" width="270" alt="RPI-4B Raspberry Pi 4 Model B"></a><br>
<b>RPI-4B</b> Raspberry Pi 4 Model B<br>85 x 56 mm
</td>
<td width="33%" valign="top" align="center">
<a href="output/rpi5.pdf"><img src="output/previews/rpi5.png" width="270" alt="RPI-5 Raspberry Pi 5"></a><br>
<b>RPI-5</b> Raspberry Pi 5<br>85 x 56 mm
</td>
</tr>
<tr>
<td width="33%" valign="top" align="center">
<a href="output/rpi-models-compared.pdf"><img src="output/previews/rpi-models-compared.png" width="270" alt="RPI-ALL Raspberry Pi 3B/3B+, 4B and 5 compared"></a><br>
<b>RPI-ALL</b> Raspberry Pi 3B/3B+, 4B and 5 compared<br>One 85 x 56 outline: what is shared and what moves
</td>
<td width="33%" valign="top" align="center">
<a href="output/rpizero-w.pdf"><img src="output/previews/rpizero-w.png" width="270" alt="RPI-ZERO-W Raspberry Pi Zero W"></a><br>
<b>RPI-ZERO-W</b> Raspberry Pi Zero W<br>65 x 30 mm
</td>
<td width="33%" valign="top" align="center">
<a href="output/rpizero-2w.pdf"><img src="output/previews/rpizero-2w.png" width="270" alt="RPI-ZERO-2W Raspberry Pi Zero 2 W"></a><br>
<b>RPI-ZERO-2W</b> Raspberry Pi Zero 2 W<br>65 x 30 mm
</td>
</tr>
<tr>
<td width="33%" valign="top" align="center">
<a href="output/rpi-gpio-clearance.pdf"><img src="output/previews/rpi-gpio-clearance.png" width="270" alt="RPI-GPIO Raspberry Pi 40-pin header: clearance on five models"></a><br>
<b>RPI-GPIO</b> Raspberry Pi 40-pin header: clearance on five models<br>Pi 3B+, 4B, 5, Zero W and Zero 2 W on pin 1: holes, edges and what a board on the header must clear
</td>
<td width="33%" valign="top" align="center">
<a href="output/orangepi-pc.pdf"><img src="output/previews/orangepi-pc.png" width="270" alt="RPI-OPIPC Xunlong Orange Pi PC"></a><br>
<b>RPI-OPIPC</b> Xunlong Orange Pi PC<br>Allwinner H3, v1.2 and v1.3, 85 x 56 mm
</td>
<td width="33%"></td>
</tr>
</table>

<!-- sheets:end -->

## Where the numbers come from

For the Raspberry Pis, from Raspberry Pi Ltd's published mechanical drawings. The Pi 3B, 3B+ and 4B
have layered DXF; the Pi 5 is a vector PDF whose plot scale is recovered from
the mounting hole rectangle and *checked* to be 1:1 rather than assumed.
The Zero W and Zero 2 W are vector PDFs too, and no DXF is published for
either: the Zero 2 W's is a 1:1 plot, the Zero W's a reduced one, scale
0.70 recovered from its 58 x 23 hole pattern, with its text drawn as
outlines, so its one note -- *all holes M2.5* -- was read by eye off the
plot and its sheet says so. Neither gives a hole size; the hole and keep-out
circles are measured off the plot. Neither gives a height for anything.

Identification is human: the `PARTS` table gives, for each connector, roughly
where it sits and roughly how big it is. The script finds the one outline that
matches and emits *its* exact numbers. If a source changes, the selector stops
matching and the script fails.

## Verified, not asserted

- **The Pi 3B and 3B+ share one sheet** only because both DXFs are read and
  every hole and connector position is required to match. The sheet covers
  both for exactly as long as they agree.
- **The 40-pin GPIO header is in the same place on every sheet**, because the
  Raspberry Pi HAT specification fixes it. The five readings are compared
  against the upper edge -- a Zero is 30 mm tall where a Model B is 56, so
  in board Y they could never agree -- and snapped to the modal value: the
  two DXFs agree exactly, the Pi 5's PDF reads 0.06 mm low of them and the
  Zeros' 0.06 mm high, which is plot noise. The sheets say the number is
  shared rather than presenting it as though each drawing had stated it
  independently.
- **The two Zeros are drawn once on `RPI-GPIO`** only because every part
  that sheet draws for them but the SoC is required to lie within 0.25 mm
  on the two drawings; the SoC, which moved, is drawn per model.

Feature numbers are fixed across the family: GPIO header is 1, power input is
2 whether it is micro-USB, USB-C or a barrel jack, Ethernet is 3.

HDMI, micro-HDMI and the 3.5 mm audio jack are deliberately not drawn on the
Pi sheets. The Orange Pi PC's sheet draws them, numbered from 6, because nobody else
has drawn that board at all and a case round it has to clear them.

## Orange Pi PC (`RPI-OPIPC`)

Xunlong publish one mechanical figure for this board, its size, and no
drawing. It is drawn here from photographs: the four board edges are found in
each, a homography takes the corners onto the 85 x 56 mm rectangle, and the
holes, the header and every connector are measured in that frame. Two
independent pairs of photographs are used, top and bottom -- linux-sunxi's of
a v1.3 board and Xunlong's product page views of a v1.2 -- and the figure
drawn is the mean of every photograph that shows a thing.

The header is found from its solder joints, in the bottom views, where they
lie in the board plane. A connector's top face stands off the board and is
drawn larger than it is, about the point under the lens; the header gives
that point and the lens's distance too, its pin tips in the top view against
its joints in the bottom view of the same board, and each top face is put
back where it stands.

The header was meant as a check, and it failed: fitted to the board's edges,
both bottom views put pin 1 to pin 39 0.5 to 0.7 % longer than 48.26 mm, and
the hole pattern with it, where most cases and Xunlong's PC Plus drawing put
the holes nearer together. So the scale across the board is taken from the
header, the most exactly known length on it; the scale up the board, where
its two rows are too short a ruler, is left as the edges give it.

The sheet quotes **+/-0.4 mm** for holes and header and **+/-1.1 mm** for the
parts: no photograph's reading, and no check on the holes and header, lies
further than that from what is drawn. `verify_orangepi_pc.py` recomputes both
and holds the figures to:

- the header: the two photographs against each other, its rows 2.54 mm
  apart, and the board's edges on its scale;
- the board's own proportions in the photographs, which say 56 mm, not the
  55 mm of Xunlong's manual;
- the network jack, USB pair and micro-USB, whose widths must match the same
  parts on Raspberry Pi Ltd's drawings, and the HDMI, barrel and audio jacks,
  Xunlong's PC Plus drawing;
- the standoffs of every 3D-printable case fetched, Roman Gachin's model of
  the board, landroo's case cut-outs, and Xunlong's assembly drawing of the
  Orange Pi PC Plus, a sibling board said to be the same size. That last is
  the closest thing to a drawing Xunlong have published: its holes are within
  0.1 mm of where the photographs put them, and it centres every part the PC
  shares within 0.4 mm.

```sh
tools/fetch_orangepi_pc.sh                            # once, needs network
uv run --no-project --with numpy --with opencv-python-headless python \
    raspberry_pi/measure_orangepi_pc.py --grids tmp/orangepi_pc
uv run --no-project --with numpy --with trimesh --with scipy --with networkx \
    --with shapely --with ezdxf --with ezdwg --with libarchive-c python \
    raspberry_pi/crosscheck_orangepi_pc.py
uv run --no-project python raspberry_pi/verify_orangepi_pc.py
```

The connector edges are read by eye off a 1 mm grid ruled on the rectified
photographs; `--grids` writes them, so any reading can be checked. The debug
UART header and the camera connector are measured and checked but not drawn:
both are well inside the outline, and their balloons could only reach them
across the adapter's phantom hosts.

## The combined sheet

`RPI-ALL` is the three models superimposed. Everything they share
is drawn once in continuous line -- the outline, the four mounting hole
centres and the 40-pin header -- and everything that moves is drawn once per
model in that model's own broken line type, with a legend. Of those three
shared things only the header is checked by `extract.py`: the outline is
declared per model in the extractor's own table, and only the Pi 4B's holes
are read from its DXF, the other two coming from a hard-coded
`STANDARD_HOLES`. So the sheet's renderer checks all three itself and refuses
to draw rather than assert something it has not compared. What it is for is
the union envelope, 88.00 x 57.32 mm; the fact that the Ethernet jack and the
USB type A ports swap places between the Pi 3 and the Pi 4, so a chassis cut
for one will not take the other; and the two extra 3.00 mm holes the Pi 5
adds. Feature numbers are the family's. Each place the models put a
connector gets one leader with a balloon for each model on it, left to right
Pi 3B/3B+, Pi 4B, Pi 5, each ring in that model's line type, so the bay in
the upper right corner reads 4 3 4: two models' USB ports and the Pi 4B's
Ethernet jack.

The Pmod HAT Adapter is not on it. It is the same on all three models, so it
says nothing about how they differ, and its phantom pin fields fall exactly
across the lower edge and the right-hand connectors -- the two places this
sheet exists to show. `RPI-3B`, `RPI-4B`, `RPI-5` and `ACC-HAT-PMOD` carry
it.

## The header sheet (`RPI-GPIO`)

Five models on the one thing they all share. Lined up on the header's pin 1,
the Zeros' 65 x 30 outline is the upper strip of the Model B's 85 x 56: the
same upper edge, the same MT3 and MT4, the same header, and a lower edge 26
mm nearer. The main view at 1:1 draws all five that way, each model's parts
in its own line type (the three Model Bs keep `RPI-ALL`'s, the Zeros share a
dash-dot), the HAT specification's 65 x 56.5 envelope in phantom; a 2:1
detail takes the pin-40 end, where the PoE, fan and UART connectors, the USB
and Ethernet stacks and the Zeros' camera connector crowd round MT4.

The datum is pin 1 as the pin field's own corner: field centre less
(9.5 x 2.54, 1.27), which the DXF pads (7.57 to 9.17 by 50.43 to 52.03 on the
4B) and the Zero 2 W's pad circles confirm. `boards.py` carries `pin1` as
the box's lower edge plus 1.27, 0.04 mm above that, because the header box is
drawn 5.0 tall from 50.0; the base plates are built on that figure and it is
left alone (TODO.md), the sheet taking its datum from the field so that the
holes and the upper edge come out at the drawings' 1.27 and 4.77.

Two tables are the deliverable: the header, holes and edges from pin 1, and
every part near the header with X0, X1, Y0, Y1 from pin 1 and Z above the
board's upper face. Z IS says how each height is known: **L**, labelled on
that model's own drawing (the 3B+ and 4B label their connectors); **M**,
measured off the Pi 5 drawing's 1:1 side view (its pin tips 8.57, USB stack
15.80, Ethernet 13.89); **A**, assumed, no drawing giving one, and
`gpio_clearance.py` says what each rests on. The Zero drawings give no
height at all, so every Zero height is assumed: the camera FPC 3.0 (the 4B
labels its larger 15-way connector 5.5), the microSD slot 2.0, the micro-USB
3.0 and mini-HDMI 3.3 (the 4B labels micro-HDMI 3.0 and USB-C 3.2), the SoC
2.0. So are the PoE headers' 8.5 (no drawing labels them; they are the same
kind of header as the 40-pin, labelled 8.5), the wireless cans' 2.5 (an upper
bound) and the Pi 5 fan and UART connectors' 4.3 (JST's top-entry SH; 6.3
with a plug in), the UART identified by its place and size and so marked.

One correction came out of it. `accessories/pi_under.py` had the 3B+/4B PoE
header at (58.25, 49.86): the Pi 4 drawing's 25.75 was taken as the header's
offset from the 40-pin's centre, and its 6.14 from the edge. Both DXFs put the
2x2's pins at X 60.23 and 62.77, Y 45.09 and 47.63 -- centred (61.5, 46.36),
on MT4's X and 6.14 *below MT4* -- and the 3B+ drawing dimensions it 9.623
from the upper edge, which agrees; the 25.75 locates the SoC from MT3. The
verdict on the direct Raspmod does not change.

## A fitting warning

Pmod host JC on the Pmod HAT Adapter overhangs the lower board edge, where
these boards carry their HDMI and power connectors. Digilent's manual says to
fit the two standoffs opposite the 40-pin connector so JC's pins cannot touch
the HDMI shell. Each Pi sheet repeats that.

On the Orange Pi PC that advice cannot be taken. Its header sits 1.52 mm
right of and 0.15 mm below a Pi's and the adapter goes with it, so the
adapter's holes miss the board's by 2 mm or more and no standoff joins the
two: the header carries it alone. What clears the adapter's underside is not
established, because no heights were measured, and the sheet says so.
