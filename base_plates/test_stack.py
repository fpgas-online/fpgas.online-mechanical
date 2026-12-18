"""The stack under each Raspmod, and the plate the generator builds on it.

The figures are the design's stack table (docs/superpowers/specs/
2026-12-19-bare-boards-design.md, "Constraints, from the data"): heights
above the Pi's top face, and for the Arty plate heights above the plate.

Run: uv run --no-project --with pytest python -m pytest base_plates/test_stack.py -q
"""

import dataclasses

from base_plates import design as D
from base_plates.stacks import DIRECT, SMT, THT


def test_stacks():
    assert (THT.adapter_under, THT.adapter_top, THT.plug_rows, THT.host_above_pi) == (11.04, 12.64, (7.23, 9.77), 2.70)
    assert (SMT.adapter_under, SMT.adapter_top, SMT.plug_rows, SMT.host_above_pi) == (6.34, 7.94, (9.21, 11.75), 4.68)
    assert (DIRECT.adapter_under, DIRECT.plug_rows, DIRECT.host_above_pi) == (6.34, (9.21, 11.75), 4.68)


def test_plates_in_memory():
    for st, cup_h, rows in ((THT, 2.91, (12.64, 15.18)), (SMT, 4.89, (14.62, 17.16))):
        p = D.plate_for(st)
        z = dict(p.levels)
        assert z["Plug rows"] == rows and z["Host socket rows"] == rows and p.residual == 0.0
        assert z["Cup ledge"] == cup_h
        plugs = [b for b in p.boxes if b.label.startswith("Plug P") and "pins" not in b.label and b.position == "A"]
        assert len(plugs) == 3
        adapter = next(b for b in p.boxes if b.label == st.label and b.position == "A")
        assert all((b.z1 <= adapter.z0 + 0.01) if st.plugs_under else (b.z0 >= adapter.z1 - 0.01) for b in plugs)


def test_direct_in_memory_is_plates_py():
    from base_plates.plates import PLATES
    p, q = D.plate_for(DIRECT), PLATES["arty-pi"]
    for f in ("key", "title", "subtitle", "boxes", "standoffs", "levels", "residual", "pi_positions", "made"):
        assert getattr(p, f) == getattr(q, f), f
    assert dataclasses.replace(p.spec, sources=q.spec.sources, notes=q.spec.notes) == q.spec
