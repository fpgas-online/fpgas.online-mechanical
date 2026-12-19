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


def test_cup_walls_under_the_adapter():
    # SMT: the board's tab at the Pi's USB end reaches over the Arty's near
    # cups, so those walls stop CUP_WALL_UNDER_ADAPTER under its underside;
    # the rest stand 2 over the Arty's top.  THT: its underside is 16.45,
    # far over walls of 10.11, so none is lowered.
    for st, full, lowered in ((SMT, 12.09, 3), (THT, 10.11, 0)):
        p = D.plate_for(st)
        adapters = [b for b in p.boxes if b.label == st.label]
        walls = [b for b in p.boxes if b.label == "Cup wall"]
        under = [w for w in walls if any(w.x0 < a.x1 and a.x0 < w.x1 and w.y0 < a.y1 and a.y0 < w.y1
                                         for a in adapters)]
        assert len([w for w in under if w.z1 < full]) == lowered
        assert all(w.z1 <= a.z0 - D.CUP_WALL_UNDER_ADAPTER + 0.001
                   for w in under for a in adapters)
        # ...and exactly that far: a wall capped lower still would pass the
        # bound above.
        assert all(w.z1 == round(a.z0 - D.CUP_WALL_UNDER_ADAPTER, 2)
                   for w in under if w.z1 < full for a in adapters)
        assert all(w.z1 == full for w in walls if w not in under)
