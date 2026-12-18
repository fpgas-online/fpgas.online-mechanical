"""The bare SMT Raspmod's mechanical data, from its KiCad board file.

GENERATED FILE -- do not edit by hand.
Regenerate with::

    uv run --no-project python accessories/extract.py

A bare board: no nets and no routing, only the parts that fix where it sits.
The SMT 2x20 socket on the underside goes onto the Raspberry
Pi's header, the three right-angle Pmod plugs lie along the lower edge,
on the component side, pins out past it, and two M2.5 holes
take standoffs to the Pi.  Read from the board file at commit acbcc17
of the fork's bare-boards branch.

Coordinates follow :mod:`tools.schema`: origin at the lower-left corner of the
board, X right, Y up, viewed from the component side, millimetres.

There is no ``PORT_PINS``: with no nets there is no port map to give.
"""

from __future__ import annotations

from tools.schema import BoardSpec, Feature, Hole, Outline, PmodHeader, Source

#: Raspberry Pi 40-pin header pin -> (the Pi's name for it, the board's net
#: it lands on).  The board has no nets, so every net is empty; the Pi's
#: names are the ``pinfunction`` KiCad's Raspberry Pi symbol gives each pin,
#: read from the original Raspmod's board file, since the bare board's pads
#: carry none.
PI_HEADER: dict[int, tuple[str, str]] = {
    1: ('3V3', ''),
    2: ('5V', ''),
    3: ('SDA_I2C1/GPIO02', ''),
    4: ('5V', ''),
    5: ('SCL_I2C1/GPIO03', ''),
    6: ('GND', ''),
    7: ('GPCLK0/GPIO04', ''),
    8: ('GPIO14/UART_TXD', ''),
    9: ('GND', ''),
    10: ('GPIO15/UART_RXD', ''),
    11: ('GPIO17/SPI1_~{CE1}', ''),
    12: ('GPIO18/SPI1_~{CE0}/PCM_CLK/PWM0', ''),
    13: ('GPIO27/SDIO_DAT3', ''),
    14: ('GND', ''),
    15: ('GPIO22/SDIO_CLK', ''),
    16: ('GPIO23/SDIO_CMD', ''),
    17: ('3V3', ''),
    18: ('GPIO24/SDIO_DAT0', ''),
    19: ('MOSI_SPI0/GPIO10', ''),
    20: ('GND', ''),
    21: ('MISO_SPI0/GPIO09', ''),
    22: ('GPIO25/SDIO_DAT1', ''),
    23: ('SCLK_SPI0/GPIO11', ''),
    24: ('~{CE0}_SPI0/GPIO08', ''),
    25: ('GND', ''),
    26: ('~{CE1}_SPI0/GPIO07', ''),
    27: ('ID_SD_I2C0/GPIO00', ''),
    28: ('ID_SC_I2C0/GPIO01', ''),
    29: ('GPCLK1/GPIO05', ''),
    30: ('GND', ''),
    31: ('GPCLK2/GPIO06', ''),
    32: ('GPIO12/PWM0', ''),
    33: ('GPIO13/PWM1', ''),
    34: ('GND', ''),
    35: ('GPIO19/SPI1_MISO/PCM_FS', ''),
    36: ('GPIO16/SPI1_~{CE2}', ''),
    37: ('GPIO26/SDIO_DAT2', ''),
    38: ('GPIO20/SPI1_MOSI/PCM_DIN/PWM1', ''),
    39: ('GND', ''),
    40: ('GPIO21/SPI1_SCLK/PCM_DOUT', ''),
}

#: Where the Pi's pins 1 and 2 come through J1, in board coordinates: the
#: point the board is placed on a Pi by.  Pin 1 is the right-hand end of the
#: upper row, pin 2 below it, and the rows run along X on the 2.54 pitch.
PI_PIN1 = (76.63, 27.04)
PI_PIN2 = (76.63, 24.5)

RASPMOD_SMT = BoardSpec(
    key='raspmod-smt',
    title='Raspmod, bare SMT',
    subtitle="Raspmod SMT v0: the direct Raspmod's mechanics alone, with mounting holes, unrouted",
    family="accessory",
    front_edge="bottom",
    outline=Outline(width=85.0, height=31.3,
                    corner_radius=2.0, thickness=1.6,
                    edges=(
                        ('line', 0.0, 20.0, 0.0, 2.0),
                        ('arc', 0.0, 2.0, 2.0, 0.0, 2.0, 0, 1),
                        ('line', 2.0, 0.0, 83.0, 0.0),
                        ('arc', 83.0, 0.0, 85.0, 2.0, 2.0, 0, 1),
                        ('line', 85.0, 2.0, 85.0, 29.3),
                        ('arc', 85.0, 29.3, 83.0, 31.3, 2.0, 0, 1),
                        ('line', 83.0, 31.3, 27.5, 31.3),
                        ('arc', 27.5, 31.3, 26.5, 30.3, 1.0, 0, 1),
                        ('line', 26.5, 30.3, 26.5, 30.0),
                        ('arc', 26.5, 30.0, 25.5, 29.0, 1.0, 0, 0),
                        ('line', 25.5, 29.0, 22.0, 29.0),
                        ('arc', 22.0, 29.0, 20.0, 27.0, 2.0, 0, 1),
                        ('line', 20.0, 27.0, 20.0, 23.0),
                        ('arc', 20.0, 23.0, 19.0, 22.0, 1.0, 0, 0),
                        ('line', 19.0, 22.0, 2.0, 22.0),
                        ('arc', 2.0, 22.0, 0.0, 20.0, 2.0, 0, 1),
                    )),
    holes=(
        Hole(x=23.5, y=25.81, dia=2.75, label='H1', kind='mount', keepout_dia=None),
        Hole(x=81.5, y=25.81, dia=2.75, label='H2', kind='mount', keepout_dia=None),
    ),
    pmods=(
        PmodHeader(key='p1_plug', label='P1', designator='J2', edge='bottom', role='plug',
                   side='top',
                   cx=27.14, cy=4.13, pin1_x=33.49, pin1_y=5.4,
                   body_x0=18.99, body_y0=-7.7, body_x1=35.29, body_y1=6.85),
        PmodHeader(key='p2_plug', label='P2', designator='J3', edge='bottom', role='plug',
                   side='top',
                   cx=50.0, cy=4.13, pin1_x=56.35, pin1_y=5.4,
                   body_x0=41.85, body_y0=-7.7, body_x1=58.15, body_y1=6.85),
        PmodHeader(key='p3_plug', label='P3', designator='J4', edge='bottom', role='plug',
                   side='top',
                   cx=72.86, cy=4.13, pin1_x=79.21, pin1_y=5.4,
                   body_x0=64.71, body_y0=-7.7, body_x1=81.01, body_y1=6.85),
    ),
    features=(
        Feature(key='socket', label='40-way socket J1 onto the Raspberry Pi GPIO, 2x20 SMT, underside', kind='header',
                designator='J1', x0=25.95, y0=20.59, x1=79.05, y1=30.95,
                note="Pin 1 at (76.63, 27.04), the right-hand end of the upper row. Courtyard of the SMT socket on the underside, 3.8 mm tall; the Pi's pins come up through the plated holes.", side='bottom', number=1, pins=(20, 2), pin1=(76.63, 27.04)),
    ),
    sources=(
        Source(label='KiCad board file',
               ref='https://github.com/mithro/tinytapeout-demoboard-to-raspi  boards/smt/raspmod-smt.kicad_pcb @ acbcc17',
               note='title block: Raspmod SMT v0 rev v0, dated 2026-12-19, mithro/tinytapeout-demoboard-to-raspi; branch bare-boards, made by scripts/make_boards.py'),
        Source(label='What it is',
               ref='https://github.com/mithro/tinytapeout-demoboard-to-raspi/blob/bare-boards/README.md',
               note='J1 the Pi socket, J2 to J4 right-angle Pmod plugs on top, H1 and H2 M2.5 mounting holes; no nets, no tracks'),
        Source(label='Pin names',
               ref='https://github.com/psychogenic/tinytapeout-demoboard-to-raspi  TTDB_2_Raspi.kicad_pcb @ 2c2e3db',
               note="J1's pinfunction on the original Raspmod: KiCad's Raspberry Pi symbol"),
        Source(label='Socket',
               ref='https://www.adafruit.com/product/2187',
               note='Adafruit 2187, Kaweei CS25582-40G-M36-0A: 3.8 mm tall, pins through the PCB'),
    ),
    notes=(
        "Sits on a Raspberry Pi's 40-pin header by the socket J1 on its underside, component side up, and lies flat beside the FPGA board: the three right-angle plugs go sideways into its Pmod hosts.",
        'PLUG rows are right-angle 2x6 headers on the component side, pins out past the lower edge, on the 22.86 mm host pitch.',
        'H1 and H2 are 2.75 mm unplated holes for M2.5 standoffs to the Pi.',
        "Bare: no nets and no routing. PI_HEADER in accessories/raspmod_smt.py names the Pi's pins only.",
    ),
)
