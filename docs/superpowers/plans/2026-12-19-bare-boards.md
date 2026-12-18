# Two Bare Raspmod Boards Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Two bare adapter boards in the fork — a through-hole socket with the Pmod plugs under the board, and the Adafruit 2187 socket with the plugs on top — each the socket, three plugs and two holes on a fully rounded outline, plus a checked Pi + adapter + Arty render of each in the mechanical repository.

**Architecture:** In the fork, `scripts/make_boards.py` builds both boards with KiCad 10's `pcbnew` inside the Docker image the fork already uses, from a table of outlines and parts; `scripts/check_boards.py` proves the committed boards by regenerating them and by direct geometric assertions, and `kicad-cli` gives DRC and renders. In the mechanical repository, `accessories/extract.py` reads the two boards at a pinned commit into data modules; the plate generator's stack becomes a `Stack` parameter so each board's BP-ARTY-shaped plate is built in memory; the existing assembly builder, interference check and renderer then draw each.

**Tech Stack:** Python 3 via `uv run --no-project`; KiCad 10.0.6 in Docker (`scripts/kicad10.sh`, image `kicad/kicad:10.0-full`, `pcbnew` SWIG API, `kicad-cli`); CadQuery and the repo's `tools/render_solids.py`; `make check`.

**Spec:** `tmp/scratch/2026-12-19-bare-boards-design.md` in this worktree (Task 3 commits it as `docs/superpowers/specs/2026-12-19-bare-boards-design.md` on the mechanical branch, with this plan beside it under `docs/superpowers/plans/`).

## Global Constraints

- Tab frame: x' along the header, y' up from the plug edge; KiCad board coordinates `kicad_x = 78.6 + x'`, `kicad_y = 73.1 − y'`. Pi header pin 1 at (57.28, 27.04), pin 2 at (57.28, 24.50), pin 39 at (9.02, 27.04).
- Outline SMT, counter-clockwise, (vertex, radius): `(−19.35, 0) R2`, `(65.65, 0) R2`, `(65.65, 31.3) R2`, `(7.15, 31.3) R1`, `(7.15, 29.0) R1 concave`, `(0.65, 29.0) R2`, `(0.65, 22.0) R1 concave`, `(−19.35, 22.0) R2`.
- Outline THT, counter-clockwise: `(−19.35, 0) R2`, `(65.65, 0) R2`, `(65.65, 29.5) R2`, `(0.65, 29.5) R2`, `(0.65, 22.0) R1 concave`, `(−19.35, 22.0) R2`.
- Holes `H1` (4.15, 25.81), `H2` (62.15, 25.81), footprint `RaspmodDirect:MountingHole_2.75mm_M2.5_Land6.2`, both boards.
- Plug pad fields, both boards: pads at x' `{1.44, 3.98, 6.52, 9.06, 11.60, 14.14}`, `{24.30 … 37.00}`, `{47.16 … 59.86}` (step 2.54) by y' `{2.86, 5.40}`. SMT: `RaspmodDirect:PinHeader_2x06_P2.54mm_PMODPeriph2B_TopRA_Mirror`, pad 1 at (14.14, 5.40), (37.00, 5.40), (59.86, 5.40), rotation −90, F.Cu. THT: `TinyTapeout:PinHeader_2x06_P2.54mm_PMODPeriph2B_UNDER`, F.Cu unflipped, rotated so its twelve pads are exactly the field above (pad 1 wherever that puts it; the README records it).
- Socket SMT: `RaspmodDirect:PinSocket_2x20_P2.54mm_SMD_CS25582_Under` at (57.28, 27.04) rotation −90, F.Cu (its pads are on the back by construction). Socket THT: the image's `/usr/share/kicad/footprints/Connector_PinSocket_2.54mm.pretty` `PinSocket_2x20_P2.54mm_Vertical`, flipped to B.Cu, placed so pad 1 is at (57.28, 27.04), pad 2 at (57.28, 24.50), pad 39 at (9.02, 27.04).
- Nothing else on either board: no tracks, vias, zones, copper graphics, nets, schematic. Silk: one text, `Raspmod THT v0` or `Raspmod SMT v0`, 1.5 mm, at (30, 15); title block title the same, rev `v0`, date `2026-12-19`, company `mithro/tinytapeout-demoboard-to-raspi`.
- Every pad and courtyard ≥ 0.5 from the outline except the plugs' courtyards, which cross the plug edge by design. 1.6 mm, two layers, design settings copied from `TTDB_2_Raspi.kicad_pro`.
- Stacks (above the Pi's top face): THT `adapter_under 11.04`, `adapter_top 12.64`, plug rows `(7.23, 9.77)`, `host_above_pi 2.70`, adapter-to-Pi standoff `M2.5 x 11 F/F`; SMT and the present DIRECT `6.34`, `7.94`, `(9.21, 11.75)`, `4.68`, `M2.5 x 6 F/F over a 0.5 washer`. Host rows `(4.53, 7.07)`, plug rows from the face `(1.27, 3.81)`, `PI_HEADER_BODY 2.54`, `PI_HEADER_H 8.5`.
- Fork branch `bare-boards` off `direct-gpio` at `49f2fe6`; mechanical branch `bare-boards-3d` off `arty-pi-3d` at `1325f10` (PR #59's head); its PR opens after #59 merges.
- Hooks and conventions: Python only as `uv run --no-project [--with …] python <file>`; nothing under `/tmp` (use `./tmp/`); no `2>/dev/null`; commits ≤ 15 files / 400 added lines, messages ending in the two attribution lines; source before outputs; never force-push; generated board files, SVGs and PNGs over the cap are left uncommitted for the owner. Mechanical: `flock /home/tim/github/fpgas-online/fpgas.online-mechanical/tmp/render.lock make check` green before push; regenerating `base_plates/plates.py` must leave it byte-identical.
- Each pull request gets an independent review by a `general-purpose` agent with the checkout at head, the diff from the merge base via git, `gh pr view`/`gh pr diff`, and a shell; a commit after the review is unreviewed.

## Review Focus

1. A flipped footprint's pads land mirrored about the footprint origin: the THT socket's pad 2 could end at y' 29.58 instead of 24.50 and still look right from above. Task 1's checker asserts pads 1, 2 and 39 by position.
2. The `_UNDER` plug's model path is a KiCad 6 `.wrl` the image cannot resolve, so a render could silently show bare pads. Task 2 checks the rendered PNGs for the plug bodies below the board (pixel rows under the board edge in the side-on render are not background).
3. An arc resolved the wrong way round stays inside the bounding box: `kicad_extract.outline` already checks the mid-point, and Task 3's test asserts the concave corners' arcs exist with radius 1.0 (two for SMT, one for THT).
4. Plugs under the board put the near leg on the row nearest the board: Task 4's test asserts THT plug rows `(7.23, 9.77)` above the Pi and that the lower one meets host row 4.53 at `host_above_pi 2.70` (residual 0.00), and Task 5's joint check (`PLUG_REACH`) must pass for THT.
5. The parametrised plate generator must not move BP-ARTY: Task 4 regenerates `plates.py` and diffs it byte for byte.

---

## Phase 1: the fork

### Task 1: The generator and the checker

**Files:**
- Create: `scripts/make_boards.py` (runs under `scripts/kicad10.sh py`)
- Create: `scripts/check_boards.py` (host Python)
- Create: `boards/tht/fp-lib-table`, `boards/smt/fp-lib-table`
- Modify: `scripts/kicad10.sh` (new `boards` and `boards-verify` cases)
- Generated, not committed by the builder: `boards/tht/raspmod-tht.kicad_pcb`, `boards/tht/raspmod-tht.kicad_pro`, `boards/smt/raspmod-smt.kicad_pcb`, `boards/smt/raspmod-smt.kicad_pro`

**Interfaces:**
- Produces: `make_boards.py` with `BOARDS = {"tht": Board(...), "smt": Board(...)}` where `Board` has `name`, `outline: list[tuple[float, float, float]]` (x', y', radius), `socket: Placement`, `plugs: list[Placement]`, `holes: list[Placement]`, `silk: str`; `Placement(lib, name, x, y, rot, flip)`; `main(out_dir: Path = ROOT / "boards")`; CLI `python3 scripts/make_boards.py [--out DIR]`.
- Produces: `check_boards.py` with `check(board_dir: Path, regenerated_dir: Path) -> None`, CLI `uv run --no-project python scripts/check_boards.py tmp/boards` after `scripts/kicad10.sh boards tmp/boards`.
- `kicad10.sh boards [DIR]` runs the generator into DIR (default `boards`); `kicad10.sh boards-verify` regenerates into `tmp/boards` and runs the checker on the host.

- [ ] **Step 1: Write the failing checker**

`scripts/check_boards.py`, reusing `scripts/check_direct.py`'s text readers (`outline`, `footprint`, `pads`, `block_end`-style helpers; import what fits, copy what does not). Tests, each a function raising `SystemExit` with the figure that failed:

```python
EXPECT = {
  "tht": dict(outline=[(-19.35,0,2),(65.65,0,2),(65.65,29.5,2),(0.65,29.5,2),(0.65,22.0,1),(-19.35,22.0,2)],
              socket=("Connector_PinSocket_2.54mm:PinSocket_2x20_P2.54mm_Vertical", "B.Cu"),
              plug=("TinyTapeout:PinHeader_2x06_P2.54mm_PMODPeriph2B_UNDER", "F.Cu"), silk="Raspmod THT v0"),
  "smt": dict(outline=[(-19.35,0,2),(65.65,0,2),(65.65,31.3,2),(7.15,31.3,1),(7.15,29.0,1),(0.65,29.0,2),(0.65,22.0,1),(-19.35,22.0,2)],
              socket=("RaspmodDirect:PinSocket_2x20_P2.54mm_SMD_CS25582_Under", "F.Cu"),
              plug=("RaspmodDirect:PinHeader_2x06_P2.54mm_PMODPeriph2B_TopRA_Mirror", "F.Cu"), silk="Raspmod SMT v0"),
}
def test_outline(board, key):       # exactly len(outline) gr_line + len(outline) gr_arc on Edge.Cuts;
                                    # each arc tangent to its two sides, radius as EXPECT (±0.01), its
                                    # mid-point outside the polygon for a convex corner and inside for a concave one
def test_socket(board, key):        # J1: lib id and layer as EXPECT; pad "1" at (57.28, 27.04), "2" at (57.28, 24.50), "39" at (9.02, 27.04) (±0.01)
def test_plugs(board, key):         # J2, J3, J4: lib id and layer; the set of 12 pad centres equals the field in Global Constraints (±0.01)
def test_holes(board):              # H1 (4.15, 25.81), H2 (62.15, 25.81), lib id, drill 2.75
def test_nothing_else(board):       # footprints == {J1,J2,J3,J4,H1,H2}; no segment/via/zone; no gr_* on copper layers; exactly one gr_text on F.SilkS with EXPECT silk
def test_edge_clearance(board):     # every pad of J1, H1, H2 and their courtyard ≥ 0.5 from the outline (inside_outline/edge_distance as check_direct.py has them)
def test_regenerated(board_dir, regen_dir):  # the committed .kicad_pcb equals the regenerated one after dropping lines matching r'^\s*\(uuid "' from both
def test_project(board_dir):        # .kicad_pro parses as JSON and board.design_settings.rules equals TTDB_2_Raspi.kicad_pro's
```

- [ ] **Step 2: Run it to see it fail**

Run: `uv run --no-project python scripts/check_boards.py tmp/boards`
Expected: FAIL, `boards/tht/raspmod-tht.kicad_pcb` not found.

- [ ] **Step 3: Write `scripts/make_boards.py`**

`pcbnew` only, run inside the image. For each board: `pcbnew.BOARD()`; design settings via `board.GetDesignSettings()` from the JSON of `TTDB_2_Raspi.kicad_pro` (`rules`, `defaults`, netclass clearance 0.2 min); `board.SetCopperLayerCount(2)`; thickness 1.6; title block. Footprints by `pcbnew.FootprintLoad(lib_dir, name)` — the fork's `RaspmodDirect.pretty` and `tinytapeout-kicad-libs/footprints/TinyTapeout.pretty` under `/work`, the image's `/usr/share/kicad/footprints/Connector_PinSocket_2.54mm.pretty`; set reference, `SetPosition(VECTOR2I_MM)`, `SetOrientationDegrees`, `Flip(position, …)` where `flip`; for the `_UNDER` plug rewrite each model's `m_Filename` from `${KICAD6_3DMODEL_DIR}/….wrl` to `${KICAD10_3DMODEL_DIR}/Connector_PinHeader_2.54mm.3dshapes/PinHeader_2x06_P2.54mm_Horizontal.step`. Outline: for each vertex with radius r, the tangent points r along each side and a `PCB_SHAPE` arc through the corner's mid-point (the arithmetic `make_direct.outline_polygon` uses, generalised to a radius per vertex and to concave corners, which are the same construction); lines between tangent points. Deterministic uuids: `item.m_Uuid = pcbnew.KIID(str(uuid.uuid5(NS, f"{board}/{ref or kind}/{n}")))` if SWIG allows assignment, else leave them and rely on the checker's uuid-blind comparison. `pcbnew.SaveBoard(path, board)`; write the `.kicad_pro` as JSON (`board.design_settings` copied from the fork's project) and the `fp-lib-table` pointing at `${KIPRJMOD}/../../RaspmodDirect.pretty` and `${KIPRJMOD}/../../tinytapeout-kicad-libs/footprints/TinyTapeout.pretty`.

- [ ] **Step 4: Add the `kicad10.sh` cases and generate**

`boards)` → `run python3 scripts/make_boards.py --out "${2:-boards}"`; `boards-verify)` → `run python3 scripts/make_boards.py --out tmp/boards` then `uv run --no-project python scripts/check_boards.py tmp/boards` on the host (the checker is host Python; `uv` is not in the image).
Run: `scripts/kicad10.sh boards && scripts/kicad10.sh boards-verify`
Expected: both boards written; every test passes; the final line `tht, smt: ok`.

- [ ] **Step 5: Commit the sources**

```bash
git checkout -b bare-boards 49f2fe6
git add scripts/make_boards.py scripts/check_boards.py scripts/kicad10.sh boards/tht/fp-lib-table boards/smt/fp-lib-table
git commit   # "boards: two bare boards, THT and SMT, generated with pcbnew and checked"
```
The `.kicad_pcb` and `.kicad_pro` files stay in the working tree (over the cap).

### Task 2: DRC, renders, README, push

**Files:**
- Modify: `scripts/kicad10.sh` (`boards-check`, `boards-images`)
- Modify: `README.md` (a section "Two bare boards")
- Generated, not committed by the builder: `images/raspmod-tht-{top,bottom,iso}.png`, `images/raspmod-smt-{top,bottom,iso}.png`

**Interfaces:**
- Consumes: Task 1's boards and `kicad10.sh` cases.
- Produces: `boards-check` writing `tmp/drc-tht.txt`, `tmp/drc-smt.txt`; `boards-images` writing the six PNGs; `scripts/check_boards.py` gains `test_drc(report)` (no `[error]`… no line containing `Severity: error`, as `kicad-cli pcb drc` reports) and `test_render(png, board)`.

- [ ] **Step 1: Write the failing tests**

In `check_boards.py`: `test_drc(path)` reads the report and fails on any error-severity violation other than none; `test_render(path, key)` opens the side-on render (`--rotate 90,0,0`-style view added to `boards-images` as `images/raspmod-<key>-side.png`, 1600x900) with Pillow and asserts that for `tht` there are non-background pixels below the board's lower edge row (plugs under) and for `smt` none below it but some above (plugs on top). Run: `uv run --no-project --with pillow python scripts/check_boards.py tmp/boards --images`. Expected: FAIL, reports and renders missing.

- [ ] **Step 2: Add the cases**

`boards-check)` → `kicad-cli pcb drc --severity-all -o tmp/drc-<key>.txt boards/<key>/raspmod-<key>.kicad_pcb` for both; `boards-images)` → `kicad-cli pcb render` top, bottom, iso (`--rotate -35,0,30 --perspective`) and side (`--rotate 90,0,0`) per board, 1600x900, `--quality high --floor --background opaque`, into `images/`.
Run: `scripts/kicad10.sh boards-check && scripts/kicad10.sh boards-images && uv run --no-project --with pillow python scripts/check_boards.py tmp/boards --images`
Expected: no DRC errors (warnings about missing nets/schematic parity are not errors; if DRC reports "unconnected items" as errors for the netless pads, exclude that one rule in the `.kicad_pro` with a comment saying why); renders show the plugs under (THT) and on top (SMT), the THT socket under the tab, the SMT board's notch; test passes.

- [ ] **Step 3: Look at the renders**

Read each PNG. The THT board: socket body under the tab, plugs under the body with pins past the plug edge, straight tab edge, rounded corners everywhere. The SMT board: notch, plugs on top. Fix the `_UNDER` model's offset/rotation in `make_boards.py` if the plug model floats or points the wrong way, regenerate, re-check.

- [ ] **Step 4: README**

A section "Two bare boards (`boards/`)": what each is, the stack table from the spec, where pin 1 of each footprint lands, the fab limits the radii meet, the Rev0 50 x 50 note, how to regenerate (`scripts/kicad10.sh boards`, `boards-verify`, `boards-check`, `boards-images`), and the six images.

- [ ] **Step 5: Commit, push, draft PR**

```bash
git add scripts/kicad10.sh scripts/check_boards.py README.md
git commit   # "boards: DRC, renders and a README section for the two bare boards"
git push -u origin bare-boards
gh pr create --draft --base main --title "Two bare boards: THT socket with plugs under, SMT socket with plugs on top" --body-file tmp/pr_body.md
```
Then the independent review of the PR (Global Constraints), fixes, re-review.

### Gate: the owner's commit

The builder stops here and hands the owner one script, `tmp/commit_bare_boards.sh`, that on `bare-boards` stages and commits `boards/tht/*.kicad_pcb|*.kicad_pro`, `boards/smt/*.kicad_pcb|*.kicad_pro` (one commit, message prepared) and `images/raspmod-*.png` (a second), under the owner's own override, and pushes. The owner reports the head; it becomes `COMMIT_BARE`. The reviewer re-checks that head (the two commits are generated files the checker already proved).

---

## Phase 2: the mechanical repository

### Task 3: Read the boards into data modules

**Files:**
- Create: `docs/superpowers/specs/2026-12-19-bare-boards-design.md`, `docs/superpowers/plans/2026-12-19-bare-boards.md` (copies of the spec and this plan)
- Modify: `accessories/extract.py`
- Modify: `Makefile` (`fetch`: `git -C tmp/src/tinytapeout-demoboard-to-raspi-direct fetch --quiet origin` when the clone exists; `data`: unchanged, `extract.py` writes all four modules)
- Create (generated): `accessories/raspmod_tht.py`, `accessories/raspmod_smt.py`
- Test: `accessories/test_bare_boards.py`

**Interfaces:**
- Produces: `RASPMOD_THT`, `RASPMOD_SMT: BoardSpec` with `outline.edges` (lines and arcs), `outline.corner_radius = 2.0`, `holes` (two `Hole`s, `kind="mount"`), `pmods` (three `PmodHeader`s, `role="plug"`, labels `P1 P2 P3` by increasing `cx`), one `Feature` `key="socket"` with `pins=(20, 2)` and `pin1`; module constants `PI_PIN1 = (76.63, 27.04)`, `PI_PIN2 = (76.63, 24.5)`, `PI_HEADER` (pin → (function, "")).
- Produces: `extract.py` `BARE = (Variant(key="raspmod-tht", path="boards/tht/raspmod-tht.kicad_pcb", …), Variant(key="raspmod-smt", …))` with `COMMIT_BARE`; `Variant` gains `path` (default `BOARD_PATH`) and `bare: bool`.

- [ ] **Step 1: Write the failing test**

```python
# accessories/test_bare_boards.py
from accessories.raspmod_tht import RASPMOD_THT, PI_PIN1 as T1
from accessories.raspmod_smt import RASPMOD_SMT, PI_PIN1 as S1
def test_extents():
    assert RASPMOD_THT.outline.extent() == (0.0, 0.0, 85.0, 29.5)
    assert RASPMOD_SMT.outline.extent() == (0.0, 0.0, 85.0, 31.3)
def test_radii():
    for spec, concave in ((RASPMOD_THT, 1), (RASPMOD_SMT, 2)):
        arcs = [e for e in spec.outline.edges if e[0] == "arc"]
        assert sorted({e[5] for e in arcs}) == [1.0, 2.0]
        assert sum(1 for e in arcs if e[5] == 1.0 and e[7] == 0) == concave   # a concave fillet sweeps clockwise on a CCW outline
def test_holes_against_pin1():
    for spec, p1 in ((RASPMOD_THT, T1), (RASPMOD_SMT, S1)):
        got = sorted((round(h.x - p1[0], 2), round(h.y - p1[1], 2)) for h in spec.holes)
        assert got == [(-53.13, -1.23), (4.87, -1.23)] and all(h.dia == 2.75 for h in spec.holes)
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
```

Run: `uv run --no-project python -m pytest accessories/test_bare_boards.py -q` — Expected: FAIL, no module `raspmod_tht`.

- [ ] **Step 2: Extend `extract.py`**

A bare variant skips `PORTS`' hosts and the net check, reads J2–J4 with `kicad_extract.pmod(..., label=f"P{n}")` ordered by `cx`, reads H1/H2 with `kicad_extract.hole`, keeps the socket feature with `pins=(20, 2)` and `pin1` as `DIRECT` does, accepts several radii (`corner_radius = max(radii)`), and renders `holes=(Hole(...), ...)` into the module (extend `render()`; `ORIGINAL` and `DIRECT` render `holes=()`, so their files must not change — `make data` then `git diff --exit-code accessories/raspmod.py accessories/raspmod_direct.py`). The `pinned_board` call uses the variant's `path`. `main()` runs `(ORIGINAL, DIRECT, *BARE)`.

- [ ] **Step 3: Run**

`make fetch` (the clone gains the `bare-boards` commits), `make data`, then the test. Expected: PASS, and the two existing modules unchanged.

- [ ] **Step 4: Commit**

Two commits: the spec and plan; then `accessories/extract.py`, `Makefile`, the test and the two generated modules (count lines; if the modules push the commit over 400 lines, the generated modules go in a third commit of their own, which is under the cap on its own).

### Task 4: The stack as a parameter

**Files:**
- Modify: `base_plates/stack.py` (`Stack`, `DIRECT`, `THT`, `SMT`)
- Modify: `base_plates/design.py` (`stack`, `pi_map`, `common_boxes`, `arty_plate` take `st: Stack = DIRECT`; `plate_for(st) -> Plate`)
- Test: `base_plates/test_stack.py`

**Interfaces:**
- Produces: `Stack(adapter: BoardSpec, socket_h: float, plugs_under: bool, standoff: str, label: str)` frozen dataclass with properties `adapter_under`, `adapter_top` (`+ adapter.outline.thickness`), `plug_rows: tuple[float, float]` (above the Pi's top face: `adapter_top + r` on top, `adapter_under − r` under, sorted ascending), `host_above_pi` (`plug_rows[0] − HOST_ROWS[0]`), `pi_pin1`, `pi_pin2` (from the adapter's socket feature's `pin1` and `pins`/pitch: pin 2 is 2.54 below pin 1), `edge_to_plug_face`. `label`: `"ACC-HAT-DRMOD"` for `DIRECT` (so `plates.py` is unchanged), the spec's title otherwise.
- Produces: `design.plate_for(st: Stack) -> model.Plate` with `key = f"arty-pi-{st.key}"` for the bare stacks (`Stack.key` = the adapter spec's key minus `raspmod-`: `tht`, `smt`), boxes from `arty_plate(pi_t, src, arty, st)`, `fits=()`, `excluded=()`, `residual = z["residual"]`, `spec = BoardSpec(... family="baseplate", outline=Outline(w, h, 4.0, PLATE_T), holes=...)` exactly as `PLATE_TEMPLATE` would render.
- Consumes: Task 3's specs.

- [ ] **Step 1: Write the failing tests**

```python
# base_plates/test_stack.py
from base_plates.stack import DIRECT, THT, SMT
from base_plates import design as D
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
        adapter = next(b for b in p.boxes if b.label == st.label and b.position == "A")
        assert all((b.z1 <= adapter.z0 + 0.01) if st.plugs_under else (b.z0 >= adapter.z1 - 0.01) for b in plugs)
```
And the byte-identity check: `uv run --no-project --with cadquery python base_plates/design.py && git diff --exit-code base_plates/plates.py`.
Run the tests: Expected FAIL (`Stack` missing).

- [ ] **Step 2: Implement**

`stack.py`: the dataclass and three instances; keep `SOCKET_H`, `ADAPTER_UNDER` as `DIRECT`'s figures. `design.py`: thread `st` through; module constants `ADAPTER_T`, `ADAPTER_TOP`, `HOST_ABOVE_PI`, `EDGE_TO_PLUG_FACE`, `PLUG_NEAR_ROW` become `DIRECT`'s properties so the template output is unchanged; `common_boxes` with `plugs_under`: plug body `z0 = socket_top − PLUG_BODY, z1 = socket_top`, pins box `plug_rows[0] − 0.32 .. plug_rows[1] + 0.32`; the adapter box label `st.label`; `plate_for` mirrors `PLATE_TEMPLATE` into `model.Plate`/`Box`/`Standoff`/`BoardSpec`/`Hole` objects.

- [ ] **Step 3: Run**

Tests PASS; `plates.py` regenerated byte-identical (`git diff --exit-code`).

- [ ] **Step 4: Commit** — `stack.py`, `design.py`, the test.

### Task 5: Build and render the two assemblies

**Files:**
- Modify: `base_plates/assembly.py` (`adapter_parts(plate, st, pin_xs, pin_ys)`, `build(plate, st=DIRECT)`, `outline_solid(spec, to_plate, z0, z1)`, adapter standoffs)
- Modify: `base_plates/export_step.py` (`main()` over `[(P.PLATES["arty-pi"], DIRECT, step=True), (plate_for(THT), THT, step=False), (plate_for(SMT), SMT, step=False)]`)
- Modify: the README that shows PR #59's renders (`grep -rl arty-pi-above` over `*.md`), two new paragraphs and six images
- Generated, not committed by the builder: `base_plates/output/renders/arty-pi-tht-{above,side,angled}.png`, `arty-pi-smt-{…}.png`

**Interfaces:**
- Consumes: Task 4's `plate_for`, `Stack`; Task 3's specs' `outline.edges` and `holes`.
- Produces: `outline_solid(spec, to_plate, z0, z1)` — a CadQuery solid: the spec's `edges` walked in order into a closed wire (lines; arcs by `radiusArc` with the sign from `ccw`, `large_arc` asserted 0), mapped through `to_plate` (the half turn: `(x, y) → (a.x1 − x, a.y1 − y)`), extruded `z0..z1`. Parts: `"<label>"` group `adapter-board`; `"Adapter standoff H1/H2"` group `standoff`, hex, across-flats `STANDOFF_AF`, from `pi_top` to `socket_top`, brass; socket from the plate's box; plugs under or on top.
- `MAY_OVERLAP` gains nothing: the adapter standoffs touch the Pi and the adapter but do not share volume.

- [ ] **Step 1: Write the failing check**

`export_step.py` already raises when parts overlap or joints are short; make `main()` iterate the three assemblies and name each run's outputs by `plate.key`. Run: `uv run --no-project --with cadquery --with pillow --with numpy python base_plates/export_step.py`. Expected: FAIL, `build()` does not accept a stack / `adapter_parts` cannot find the box labelled `Raspmod, THT bare`.

- [ ] **Step 2: Implement**

As the Interfaces say. The adapter's pin holes and the two mounting holes drilled through `outline_solid`. Plugs under: pins `pin_z(x, leg_y, row_z − PIN/2, a.z0)` and `pin_y(x, row_z, leg_y − PIN/2, field.y1)`, bodies from the plate's boxes as now. The STEP is written for the default only; the renders for all three.

- [ ] **Step 3: Run and look**

Run the command; expected: three lines `arty-pi: … none overlapping …`, `arty-pi-tht: …`, `arty-pi-smt: …`, nine PNGs, and `base_plates/output/arty-pi.step` byte-identical to before (`git diff --exit-code base_plates/output/arty-pi.step`; `settle_step_styles` keeps it deterministic). Read the six new PNGs: the THT assembly shows the Pi standing on its 4 mm standoffs, the adapter 11.04 above the Pi on two tall standoffs, plugs under it into the Arty's hosts, the Arty in cups 1.98 shorter than the SMT's; the SMT assembly shows the notch.

- [ ] **Step 4: README paragraphs and commit**

Commit `assembly.py`, `export_step.py`, the README; the PNGs stay for the owner (binary, but the commit-size hook counts files: 6 PNGs in one commit is fine if the owner prefers to let the builder commit them — they are left, as the convention here has been).

### Task 6: Check, push, review

- [ ] **Step 1:** `flock /home/tim/github/fpgas-online/fpgas.online-mechanical/tmp/render.lock make check` green (new PNGs referenced by the README must exist for `check_docs_images.py`, so the owner's commit of the renders, or the builder's if the owner says so, precedes the push).
- [ ] **Step 2:** push `bare-boards-3d`; open its PR as a draft against `main` once PR #59 has merged (until then, the branch waits; say so in the hand-back).
- [ ] **Step 3:** independent review of the whole branch at head (Global Constraints); fix loop; ledger.
