"""The bare Raspmod boards' data modules hold the values their spec states.

The modules are generated from the fork's board files by
``accessories/extract.py``; these tests pin what that extraction must give,
so a change of commit that moves a hole or a plug shows up here.

Run: uv run --no-project --with pytest python -m pytest accessories/test_bare_boards.py -q
"""

from accessories.raspmod_smt import PI_PIN1 as S1, RASPMOD_SMT
from accessories.raspmod_tht import PI_PIN1 as T1, RASPMOD_THT


def test_extents():
    assert RASPMOD_THT.outline.extent() == (0.0, 0.0, 85.0, 29.5)
    assert RASPMOD_SMT.outline.extent() == (0.0, 0.0, 85.0, 31.3)


def test_outline_is_one_loop():
    # The assembly walks the edges in order (base_plates/assembly.py's
    # outline_solid): each must start where the last ended, round to the first.
    for spec in (RASPMOD_THT, RASPMOD_SMT):
        edges = spec.outline.edges
        for e, f in zip(edges, edges[1:] + edges[:1]):
            assert (e[3], e[4]) == (f[1], f[2])


def test_radii():
    for spec, concave in ((RASPMOD_THT, 1), (RASPMOD_SMT, 2)):
        arcs = [e for e in spec.outline.edges if e[0] == "arc"]
        assert sorted({e[5] for e in arcs}) == [1.0, 2.0]
        # A concave fillet sweeps clockwise on a CCW outline.
        assert sum(1 for e in arcs if e[5] == 1.0 and e[7] == 0) == concave


def test_holes_against_pin1():
    for spec, p1 in ((RASPMOD_THT, T1), (RASPMOD_SMT, S1)):
        got = sorted((round(h.x - p1[0], 2), round(h.y - p1[1], 2)) for h in spec.holes)
        assert got == [(-53.13, -1.23), (4.87, -1.23)]
        assert all(h.dia == 2.75 for h in spec.holes)


def test_plugs():
    for spec in (RASPMOD_THT, RASPMOD_SMT):
        cx = [p.cx for p in sorted(spec.pmods, key=lambda p: p.cx)]
        assert [round(b - a, 2) for a, b in zip(cx, cx[1:])] == [22.86, 22.86]
        assert all(round(p.cy, 2) == 4.13 and p.role == "plug" for p in spec.pmods)


def test_socket():
    for spec, p1 in ((RASPMOD_THT, T1), (RASPMOD_SMT, S1)):
        s = next(f for f in spec.features if f.key == "socket")
        assert s.pins == (20, 2) and s.pin1 == p1 and s.side == "bottom"
        assert spec.outline.thickness == 1.6
