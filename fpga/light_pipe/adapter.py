"""Arty A7 Ethernet LED light pipe adapter.

GENERATED FILE -- do not edit by hand.
Regenerate with::

    uv run --no-project --with ezdxf --with pdfplumber \\
        python fpga/light_pipe/design.py

Jack frame, used by every dimension here: origin on the jack's centre plane,
in its front face, at the board's top surface.  X runs back into the board,
Y across it and Z up.  ``JACK_FACE_X`` and ``JACK_CENTRE_Y`` put that frame on
the Arty A7 of ``fpga/boards.py``.

The part is symmetric about Y = 0.  One cheek, bore, pocket, roof slot and
skirt are given; the other of each is its mirror image.
"""

from __future__ import annotations

from tools.schema import BoardSpec, Outline, Source


#: The jack the adapter clips onto, and where it is.
JACK_PART = '08B0-1X1T-36-F'
JACK_DESIGNATOR = 'J9'
JACK_ON_SHEET = 'sheet 8 of 12 (ETHERNET): J9 is 08B0-1X1T-36-F'
SHIELD_W = 16.31
SHIELD_H = 13.49
BODY_D = 25.53
SPRING_PROUD = 1.4
SPRING_PROUD_TOL = 0.51
#: How far the LED windows stand in front of the face the cheeks
#: land on, and the plane the pipe tips are set from: that figure at
#: maximum material.
WINDOW_PROUD = 0.64
WINDOW_FACE_X = -0.894
SPRING_TOP_LEN = 6.35
FACE_TO_PEG = 7.75
#: Bel's title block, on a three-decimal inch dimension.
BEL_TOL = 0.254

#: Measured off Bel's front view, whose plot scale is recovered per
#: axis from the two overall dimensions it states.  The axes agree
#: to 0.58 %; figures from this
#: may be off by the first figure below (the axes' disagreement over
#: the housing, plus a line's width), and are given the second.
READ_ERR = 0.152
READ_TOL = 0.2
PLOT_ANISO = 0.99420

#: One LED window, as distances from the jack's centre plane and the
#: board's top surface.  The other is its mirror.
WINDOW_Y0, WINDOW_Y1 = 5.04, 7.92
WINDOW_Z0, WINDOW_Z1 = 10.632, 13.204

#: The opening a plug goes through, and the keyway its latch enters.
APERTURE_Y, APERTURE_Z0, APERTURE_Z1 = 6.56, 3.02, 10.64
KEYWAY_Y, KEYWAY_Z0, KEYWAY_Z1 = 3.32, 10.64, 12.461

#: The EMI springs: the side pair is what grips the skirts, the top
#: pair is what the roof's slots clear.
SIDE_SPRING_Y, SIDE_SPRING_Z0, SIDE_SPRING_Z1 = 9.18, 7.945, 8.803
TOP_SPRING_Y0, TOP_SPRING_Y1, TOP_SPRING_Z = 2.92, 4.12, 14.519

#: The jack on the Arty A7, from Digilent's DXF: the centre line and
#: front face of the frame above, in board coordinates.
BOARD_KEY = 'arty-a7'
JACK_CENTRE_Y = 44.0
#: From the DXF's board locks and Bel's stated 7.75, so good to
#: Bel's own +/-0.254 -- except that Digilent's own plot of the same
#: jack disagrees by the figure below, which is what JACK_FACE_TOL
#: is widened to.
JACK_FACE_X = -0.101
JACK_FACE_TOL = 0.628
JACK_FACE_FROM_PLOT = 0.4, 0.527
PLOT_DISAGREEMENT = 0.628
PEG_X = 7.649
PEG_SPACING_DXF = 16.104
PEG_SPACING_BEL = 16.13

#: The light pipe, every figure read off Bivar's drawing.
PIPE_PART = 'PLP2-4MM'
PIPE_SERIES = 'PLP2'
PIPE_LEN = 4.0
PIPE_DIA = 2.8
PIPE_RIB_DIA = 3.1
FLANGE_DIA = 3.3
FLANGE_T = 0.8
PIPE_HOLE = 2.92
PIPE_HOLE_PLUS, PIPE_HOLE_MINUS = 0.08, 0.05
PANEL_MIN, PANEL_MAX = 1.19, 2.36
PIPE_MATERIAL = 'polycarbonate, 94V-0, clear'
PIPE_ON_SHEET = 'PLP2-4MM is on the offering list, 4 mm (0.157"); Bivar PLP2-XXX rev Y; material polycarbonate, 94V-0, clear'

#: The bore: a cylinder at 45 degrees in the X-Z plane, rising
#: forwards.  Along its axis z - x does not change, so the plane the
#: pipe's tip lies on and the plane its flange seats on are two
#: values of z - x.  (BORE_X, BORE_Z) is the tip's centre.
BORE_ANGLE = 45.0
BORE_Y = 6.48
BORE_X, BORE_Z = -2.184, 12.08
BORE_DIA = 3.2
PRESS_DIA, PRESS_LEN = 2.92, 2.0
ENTRY_K = 14.264
FACET_K = 19.921
FACET_X, FACET_Z = -5.012, 14.908

#: The cheek: the block the bore runs through, cut off at the facet.
CHEEK_X0, CHEEK_X1 = -6.427, 0.0
CHEEK_Y0, CHEEK_Y1 = 4.08, 9.99
CHEEK_Z0, CHEEK_Z1 = 11.09, 16.377

#: The light pocket in the cheek's back face, open at the bottom: it
#: keeps the adapter off the LED window and lets the window see the
#: end of the pipe.
POCKET_X0, POCKET_X1 = -3.365, 0.0
POCKET_Y0, POCKET_Y1 = 4.83, 8.13
POCKET_Z0, POCKET_Z1 = 11.09, 13.354

#: The roof over the jack, which joins the two cheeks and the two
#: skirts, and the slot in it that clears a top EMI spring.
ROOF_X0, ROOF_X1 = 0.0, 10.0
ROOF_Y1 = 9.99
ROOF_Z0, ROOF_Z1 = 14.477, 16.377
SLOT_X0, SLOT_X1 = 0.0, 7.3
SLOT_Y0, SLOT_Y1 = 2.64, 4.4

#: The skirt down the side of the jack: the jack's own side EMI
#: spring bears on it, and that is what holds the adapter on.
SKIRT_X0, SKIRT_X1 = 0.0, 10.0
SKIRT_Y0, SKIRT_Y1 = 8.59, 9.99
SKIRT_Z0, SKIRT_Z1 = 6.95, 16.377

#: The envelope, for the sheet's views and for anything designing a
#: box around the board.
WIDTH, DEPTH, HEIGHT = 19.98, 16.427, 9.427

#: The clearances the design was built to, which verify.py checks the
#: finished geometry against.
CLEARANCES = {
    'plug aperture': 0.45,
    'pipe tip to the LED window at maximum material': 0.3,
    'bore to cheek inner face': 0.8,
    'bore to cheek outer face': 1.8,
    'skirt to shield': 0.3,
    'side EMI spring deflection': 0.3,
    'roof to shield': 0.86,
    'roof slot to top EMI spring': 0.28,
    'flange rim to the edge of its seat': 0.35,
}


ADAPTER = BoardSpec(
    key="arty-ethernet-light-pipe",
    title="Arty A7 Ethernet Light Pipe",
    subtitle="Clips over J9 and carries its two LEDs to a face you can see from above",
    family="lightpipe",
    body="enclosure",
    front_edge="left",
    outline=Outline(width=16.427, height=19.98, z_height=9.427),
    tolerance="printed +/-0.20   bores: see note on the press fit",
    sources=(
        Source(label="Board schematic",
               ref="https://digilent.com/reference/_media/reference/programmable-logic/arty-a7/arty_a7_sch.pdf",
               note="Digilent, Arty A7 rev E.0, sheet 8 of 12 (ETHERNET): J9 is 08B0-1X1T-36-F."),
        Source(label="Jack drawing",
               ref="https://www.belfuse.com/media/drawings/products/magjack%20ICMs/dr-mag-08b0-1x1t-36-f.pdf",
               note="Bel 08B01X1T36-F rev E; its text is outlines, so STATED figures are typed from it, and MEASURED figures are scaled off its front and side views."),
        Source(label="Board drawing",
               ref="https://digilent.com/reference/_media/reference/programmable-logic/arty-a7/arty_a7.zip",
               note="Digilent, Arty_A7_DXF.DXF: board locks 16.104 apart against Bel's 16.13; centre plane y = 44.0, and through Bel's 7.75 the front face x = -0.101 +/-0.628, which is how far Digilent's own plot of the jack disagrees."),
        Source(label="Light pipe drawing",
               ref="https://www.bivar.com/parts_content/Datasheets/PLP2-XXX.pdf",
               note="Bivar PLP2-XXX rev Y, read as text: Ø2.8 pipe on Ø3.1 ribs, Ø3.3 x 0.8 flange, Ø0.115 in hole, 0.047-0.093 in panel."),
    ),
    notes=(
        "J9's LED windows stand 0.64 mm proud of the face the cheeks land on, so the pipe tips are set from the window, at maximum material.",
        "Nothing holds the adapter on but J9's own side EMI springs, 1.4 +/-0.51 proud of a 16.31 +/-0.254 shield, bearing on the skirts: deflected 0.33 mm at minimum material and 1.6 at maximum, the shield never touching.",
        "Print upside down, on the top face: the facets and the bores are then 45 degree overhangs and nothing needs support.",
        "The press fit is Bivar's Ø2.92 +0.08/-0.05 and that governs, not the general tolerance; ream it if the printed hole comes out undersize.",
        "A plug and a plain boot pass under the cheeks; a snagless boot standing proud of the plug's own top face within 7 mm of the jack will foul them.",
        "STATED is Bel's own dimension, +/-0.254; MEASURED is read off its geometry, +/-0.20 (a reading may be 0.15 out); DERIVED is worked out from those and Bivar's pipe.",
    ),
)
