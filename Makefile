# Regenerate everything from the sources.
#
# The repository groups by subject: each family's directory owns its data,
# its extractor and its sheets, the mounting plate sits under tinytapeout/,
# and tools/ holds the machinery that belongs to no subject.  README.md says
# which families there are.
#
# The upstream inputs live under tmp/ and are not committed: run `make fetch`
# once to get them, then `make` to rebuild the data and every drawing.

UV := uv run --no-project
# Writing a PDF now normalises it, which needs pypdf.
DRAW := $(UV) --with pillow --with pypdf
EXTRACT := $(UV) --with ezdxf --with pdfplumber

# The direct Raspmod's fork is cloned at a branch that moves; its board is
# read at this commit, COMMIT_DIRECT in accessories/extract.py, and the
# checkout is left there so what is on disk is what the sheet cites.  The
# bare boards are on another branch of the same fork and are read with
# git show at COMMIT_BARE, so the clone is fetched on every run to bring in
# a commit pinned since it was made; the checkout does not move.
RASPMOD_DIRECT_COMMIT := $(shell sed -n 's/^COMMIT_DIRECT = "\(.*\)"$$/\1/p' accessories/extract.py)

.PHONY: all data diagrams check fetch clean

all: check

## fetch: download the upstream sources into tmp/ (needs network)
fetch:
	tools/fetch_raspberry_pi.sh
	tools/fetch_raspberry_pi_camera.sh
	@test -d tmp/src/tt-demo-pcb || git clone --quiet \
		https://github.com/TinyTapeout/tt-demo-pcb tmp/src/tt-demo-pcb
	@test -d tmp/src/tt123-demo-pcb || git clone --quiet \
		https://github.com/TinyTapeout/tt123-demo-pcb tmp/src/tt123-demo-pcb
	tools/fetch_fpga.sh
	tools/fetch_orangepi_pc.sh
	tools/fetch_acorn.sh
	tools/fetch_pmod_pin1.sh
	@test -d tmp/src/tinytapeout-demoboard-to-raspi || git clone --quiet \
		https://github.com/psychogenic/tinytapeout-demoboard-to-raspi \
		tmp/src/tinytapeout-demoboard-to-raspi
	@test -n "$(RASPMOD_DIRECT_COMMIT)" || { echo "no COMMIT_DIRECT in accessories/extract.py" >&2; exit 1; }
	@test -d tmp/src/tinytapeout-demoboard-to-raspi-direct || { git clone --quiet \
		--branch direct-gpio \
		https://github.com/mithro/tinytapeout-demoboard-to-raspi \
		tmp/src/tinytapeout-demoboard-to-raspi-direct && \
		git -C tmp/src/tinytapeout-demoboard-to-raspi-direct checkout --quiet \
		$(RASPMOD_DIRECT_COMMIT); }
	@test -d tmp/src/tinytapeout-demoboard-to-raspi-direct && \
		git -C tmp/src/tinytapeout-demoboard-to-raspi-direct fetch --quiet origin || true

## data: re-extract the mechanical database from those sources
data:
	$(UV) python tinytapeout/extract.py
	$(EXTRACT) python raspberry_pi/extract.py
	$(UV) --with pdfplumber python raspberry_pi_camera/extract.py
	$(UV) --with pdfplumber --with pillow --with numpy python raspberry_pi_camera/verify.py
	$(EXTRACT) --with cadquery python fpga/extract.py
	$(UV) --with cadquery --with pdfplumber python raspberry_pi_camera/arty_revc.py
	$(UV) python accessories/extract.py
	$(UV) python tinytapeout/mounting_plate/design.py
	$(EXTRACT) python fpga/light_pipe/design.py
	$(UV) python tinytapeout/pmod_pin1/extract.py
	$(UV) --with pdfplumber --with cadquery python base_plates/design.py

## diagrams: render every sheet as SVG, PDF and PNG, plus the cut files
## and the docs site's pictures, of the sheets and of no sheet
diagrams:
	$(DRAW) python tools/generate_diagrams.py
	$(DRAW) python tools/docs_images.py
	$(UV) --with ezdxf python tinytapeout/mounting_plate/export_dxf.py
	$(UV) --with cadquery python tinytapeout/camera_holder/export_step.py
	$(UV) --with ezdxf python tinytapeout/camera_holder/export_dxf.py
	$(UV) --with cadquery python fpga/light_pipe/export_step.py
	$(UV) --with cadquery --with pillow --with numpy python base_plates/export_step.py
	$(DRAW) python tools/update_readme.py
	$(UV) python accessories/compare.py

## check: the things that have caught real defects
check: diagrams
	$(DRAW) python tools/check_sheets.py
	$(UV) python tinytapeout/mounting_plate/verify.py
	$(UV) --with pypdf python raspberry_pi_camera/verify_optics.py
	$(UV) python tinytapeout/camera_holder/verify.py
	$(UV) python raspberry_pi/verify_orangepi_pc.py
	$(UV) python fpga/light_pipe/verify.py
	$(UV) python base_plates/verify.py
	$(UV) --with pytest python -m pytest accessories/test_bare_boards.py base_plates/test_stack.py -q
	$(DRAW) python tools/check_balloons.py
	$(UV) --with pillow python tools/check_leader_arrows.py
	$(UV) --with pdfplumber --with pillow python tools/check_drill_template.py
	$(UV) --with pypdf --with pillow python tools/check_pdfs.py
	$(DRAW) python tools/check_docs_images.py

# Every output/ directory is build product: `make clean && make diagrams`
# restores every file in them byte for byte, since
# tools/reproducible.py pins the clocks and tool version strings the formats
# would otherwise stamp in.  So remove them outright rather than picking off
# extensions one at a time -- and remove all of them: a directory left off
# this list is a family whose output `make clean` quietly keeps.
clean:
	rm -rf accessories/output raspberry_pi/output fpga/output \
	       fpga/light_pipe/output raspberry_pi_camera/output \
	       tinytapeout/output tinytapeout/mounting_plate/output \
	       tinytapeout/camera_holder/output \
	       tinytapeout/pmod_pin1/output base_plates/output
