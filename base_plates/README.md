# The base plates

Two plates, each carrying a Raspberry Pi and an FPGA board with the direct
Raspmod ([`ACC-HAT-DRMOD`](../accessories/README.md)) between them: the
adapter sits on the Pi's 40-pin header and its three right-angle plugs go
sideways into the FPGA board's Pmod hosts. What a plate settles is the
height of each board, so that the plugs' pin rows meet the hosts', and the
position of each, so that the plugs meet the hosts; both are worked out
from the data modules and the connectors' datasheets, and each sheet draws
the whole stack in elevation with the standoffs dimensioned.

Both plates are laid out the same way: the Pi at the front (small Y), the
FPGA board behind it, the adapter bridging the two. The Arty goes on a half
turn round for that, since its hosts face off its far edge; nothing on it
cares which way it points. Each sheet is an A2 -- the only ones here -- with
the elevation over the plan at 1:1, and the joint drawn again at 2:1 with
every level dimensioned from the plate's top face.

| | |
|---|---|
| `model.py` | What a plate is made of: the plate as a `BoardSpec`, and everything standing on it as boxes |
| `stack.py` | The socket and the Pi's header, the FPGA boards' host sockets and the adapter's plugs, from their datasheets, and so the adapter's underside above the Pi: hand-written, and what both the plates and which Pis fit are worked out on |
| `stacks.py` | The three adapters on the Pi's header -- the direct Raspmod and the bare THT and SMT boards -- each as a `Stack`: its socket, its standoff and the heights that follow from them |
| `design.py` | Works out both plates from the adapter, the Pi, the TT plate, the Arty and the connectors, and writes `plates.py` |
| `plates.py` | **Generated.** The two plates |
| `verify.py` | Proves the rows meet, the plugs land on the hosts, nothing on the Pi is in the adapter's way, nothing overlaps, and every hole is where it should be |
| `test_stack.py` | Tests the three stacks' heights, the bare boards' plates built in memory, the direct one against `plates.py`, and the cup walls under the SMT board |
| `export_step.py` | Builds `BP-ARTY` as solids from the same boxes -- plate, cups, Pi, adapter, Arty -- and the same plate built in memory on each bare Raspmod, checks that nothing interpenetrates in any of the three, writes `BP-ARTY`'s STEP and draws each from [three sides](#the-assembly) |
| `output/` | `BP-TT` and `BP-ARTY`, as SVG and PDF, an A4 drill template for each, `BP-DRILL-TT` and `BP-DRILL-ARTY`, the Arty plate's assembly as `arty-pi.step`, and the three views of it and of the two bare boards' assemblies in `renders/` |

```sh
uv run --no-project --with pdfplumber --with cadquery python base_plates/design.py
uv run --no-project python base_plates/verify.py
uv run --no-project --with cadquery --with pillow --with numpy python base_plates/export_step.py
```

## The sheets

<!-- sheets:begin -->

Each thumbnail links to the PDF. The same sheet is also there as SVG.

<table>
<tr>
<td width="50%" valign="top" align="center">
<a href="output/tt-pi.pdf"><img src="output/previews/tt-pi.png" width="270" alt="BP-TT Base Plate, TT Plate and Raspberry Pi"></a><br>
<b>BP-TT</b> Base Plate, TT Plate and Raspberry Pi<br>A demoboard on the TT plate, a Pi, and the direct Raspmod between them
</td>
<td width="50%" valign="top" align="center">
<a href="output/arty-pi.pdf"><img src="output/previews/arty-pi.png" width="270" alt="BP-ARTY Base Plate, Arty A7 and Raspberry Pi"></a><br>
<b>BP-ARTY</b> Base Plate, Arty A7 and Raspberry Pi<br>An Arty A7 in corner cups, a Pi, and the direct Raspmod between them
</td>
</tr>
<tr>
<td width="50%" valign="top" align="center">
<a href="output/tt-pi-drill-template.pdf"><img src="output/previews/tt-pi-drill-template.png" width="270" alt="BP-DRILL-TT Drill Template: Base Plate, TT Plate and Raspberry Pi"></a><br>
<b>BP-DRILL-TT</b> Drill Template: Base Plate, TT Plate and Raspberry Pi<br>A4 at 1:1 - print, tape down and drill through
</td>
<td width="50%" valign="top" align="center">
<a href="output/arty-pi-drill-template.pdf"><img src="output/previews/arty-pi-drill-template.png" width="270" alt="BP-DRILL-ARTY Drill Template: Base Plate, Arty A7 and Raspberry Pi"></a><br>
<b>BP-DRILL-ARTY</b> Drill Template: Base Plate, Arty A7 and Raspberry Pi<br>A4 at 1:1 - print, tape down and drill through
</td>
</tr>
</table>

<!-- sheets:end -->

## The assembly

[`output/arty-pi.step`](output/arty-pi.step) is `BP-ARTY` built up as
solids, with the Pi at position A: the plate drilled, the four printed
cups, the Pi on its standoffs with its 40-pin header, every pin, its
Ethernet jack, USB stacks and fan connector, the adapter on the header with
its socket and its three right-angle plugs, and the Arty on its rubber feet
with its four host sockets, its Ethernet jack and its micro-USB. Each board
is a slab with the features the plate has to clear or meet, and nothing
else; every position and height is `plates.py`'s, the same boxes the sheet
and `verify.py` read, and the export refuses to write a model in which any
two solids share volume except where one is meant to be inside another --
a plug's pins in a host, the Pi's pins in the adapter's socket.

The three views are shaded pictures of that model, each part in the colour
of the real thing, drawn without a GPU (`tools/render_solids.py`: a fixed
mesh, a depth buffer in numpy, the visible edges from OpenCascade's
hidden-line projection over it) so that a rebuild gives the same bytes.
The same colours are in the STEP.

| Colour | Part | Why |
|---|---|---|
| grey `#B8BABF` | base plate | bare aluminium |
| orange `#ED731C` | corner cups | a print filament, the sheet's made parts |
| green `#1F6B38` | Raspberry Pi PCB | the green Raspberry Pi make it |
| white `#EDEDE3` | Arty A7 PCB | white mask and black silk, as Digilent's product photo of the A7 shows |
| purple `#612E85` | adapter PCB | no other board here is purple; its maker has not said |
| black `#1F1F1F` | header, socket, plug and host bodies | black plastic |
| gold `#D9AD33` | every pin and tail | gold-plated contacts |
| brass `#C79E4F` | the Pi's standoffs, and the bare adapter's on the Pi | brass M2.5 standoffs |
| tin `#BDC2C7` | USB, Ethernet and micro-USB shells | tin-plated steel |
| cream `#EBEBDB` | the Pi 5's fan connector | a JST SH's white nylon |
| near-black `#383838` | the Arty's rubber feet | rubber |
| white `#F5F5F5` | the Pi's pin 1, and the mark at its corner of the header | so that pin 1 reads on the black body and through the adapter |

From above, with the plate's X to the right and Y up, as the data modules
have it:

<a href="output/renders/arty-pi-above.png"><img src="output/renders/arty-pi-above.png" width="100%" alt="BP-ARTY assembly seen from above"></a>

From the plate's right-hand end, the way the sheet's elevation looks, so
that the Pi, the adapter and the Arty read left to right at their heights:

<a href="output/renders/arty-pi-side.png"><img src="output/renders/arty-pi-side.png" width="100%" alt="BP-ARTY assembly seen from the side, along the plate's X"></a>

And from the front left corner, above:

<a href="output/renders/arty-pi-angled.png"><img src="output/renders/arty-pi-angled.png" width="100%" alt="BP-ARTY assembly seen from the front left, above"></a>

The same plate built for the bare through-hole Raspmod, which has no sheet
of its own and is built in memory for these pictures only
(`design.plate_for(THT)`): its 8.5 mm socket puts the adapter's underside
11.04 above the Pi, on two M2.5 x 11 standoffs at its mounting holes (a
5.0 AF hex's corner comes 0.71 from the socket's body), and
its three plugs hang under it, so their rows are 1.98 lower than the direct
board's and the Arty's cups are 1.98 shorter. The adapter is cut to its own
outline, stepped in at the Pi's USB end. From above, from the side and from
the front left:

<a href="output/renders/arty-pi-tht-above.png"><img src="output/renders/arty-pi-tht-above.png" width="100%" alt="The assembly on the bare THT Raspmod seen from above"></a>

<a href="output/renders/arty-pi-tht-side.png"><img src="output/renders/arty-pi-tht-side.png" width="100%" alt="The assembly on the bare THT Raspmod seen from the side, along the plate's X"></a>

<a href="output/renders/arty-pi-tht-angled.png"><img src="output/renders/arty-pi-tht-angled.png" width="100%" alt="The assembly on the bare THT Raspmod seen from the front left, above"></a>

And for the bare SMT Raspmod, also built in memory (`design.plate_for(SMT)`):
the direct board's 3.8 mm socket, so its underside is 6.34 above the Pi, on
two M2.5 x 6 standoffs over 0.5 washers, with its plugs on top and the
Arty's cups as on `BP-ARTY`. Its outline is notched at the step for the
3B+/4B PoE header. The board's tab at the Pi's USB end reaches over the
Arty's near cups, so the three walls under it stop 0.5 under the board, at
11.25, where the others stand to 12.09. That is this plate in memory
only: `BP-ARTY` as committed has every wall to 12.09, so it does not take
the SMT board, whose tab would land 0.34 into those three walls. The
standoffs are tight beside the CS25582 socket: a 5.0 AF hex's corner comes
0.21 from its body (0.60 across the flats), 0.44 inside the footprint's
courtyard; a round standoff or a 4.5 AF hex would leave more room. The
washers, which the assembly does not draw, go at the Pi's end: a DIN 125
M2.5 washer is 6.0 across and clears the socket's body by 0.10 at the
adapter's end, by 0.60 at the Pi's. From above, from the side and from the
front left:

<a href="output/renders/arty-pi-smt-above.png"><img src="output/renders/arty-pi-smt-above.png" width="100%" alt="The assembly on the bare SMT Raspmod seen from above"></a>

<a href="output/renders/arty-pi-smt-side.png"><img src="output/renders/arty-pi-smt-side.png" width="100%" alt="The assembly on the bare SMT Raspmod seen from the side, along the plate's X"></a>

<a href="output/renders/arty-pi-smt-angled.png"><img src="output/renders/arty-pi-smt-angled.png" width="100%" alt="The assembly on the bare SMT Raspmod seen from the front left, above"></a>

## The stack

From the Pi's top face up: its header body is 2.54 tall, the adapter's
socket 3.8 on it, so the adapter's underside is 6.34 above the Pi and its
top face 7.94. A right-angle 2x6 header on that face has its rows 1.27 and
3.81 higher; a right-angle 2x6 host socket stands its 5.0 body on 3.3 legs,
rows 4.53 and 7.07 above its own board. So the FPGA board's top face has
to be **4.68 above the Pi's**.

`BP-TT` gets there with the TT plate flat on the base plate and the
demoboard on the plate's own 8 mm standoffs, which puts its top face 12.58
up; the Pi on M2.5 x 6 standoffs over 0.5 washers is then 0.01 high. `BP-ARTY`
puts the Pi on M2.5 x 4, the shortest usual, and the Arty -- no holes,
rubber feet -- in four printed corner cups whose height, 4.89, follows.

The Pi's PCB thickness is not something Raspberry Pi Ltd publish; it is
measured off the Pi 5 drawing's 1:1 side elevation as 1.41. The Arty's
thickness (1.5) and its feet (3.7 tall, 8.7 across) come from Digilent's
rev C STEP model, and so do the heights of the Ethernet jack and the
micro-USB the assembly model stands on it. That model's Pmod sockets are
placeholder boxes, so that the Arty's sockets stand on 3.3 mm legs like the
demoboard's Wurth part is an assumption, stated on the sheet with what to
do if it is wrong.

## Which Pi

A Raspberry Pi 5 or 3B. The 3B+ and 4B carry a PoE header 8.5 mm tall
where the adapter sits 6.34 mm up, and the adapter is cut short enough to
clear every model's Ethernet and USB stack; `verify.py` checks both from
the Pi drawings' figures.

## Pin mapping

As drawn, `ACC-HAT-DRMOD` mates its plugs in mirror image with a host's
(pin 1 on pin 6, and the ports reversed): the copper is to be redone before
the board is made. Nothing on these sheets moves when it is -- the plugs'
positions and heights are what the plates are built to.
