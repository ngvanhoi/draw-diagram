---
name: draw-diagram
description: >-
  Draw clean, research-paper-grade structural diagrams (system/ML pipelines, hardware
  accelerators, RTL block diagrams, spatial grids) and 2D data charts using matplotlib or
  draw.io. Use whenever creating or redrawing publication figures with muted paper-measured
  themes, domain-specific primitives, clean orthogonal routing, and visual verification.
  Not for dense 50+ node auto-laid-out graphs, biological pathways, KiCad PCB schematics,
  or photorealistic/3D artwork.
---

# Draw Diagram (`draw-diagram`)

Create publication-ready figures for papers, theses, and technical reports using [scripts/diagram_style.py](./scripts/diagram_style.py) (`matplotlib`) or [scripts/drawio_export.py](./scripts/drawio_export.py) (`.drawio`).

- **Dependencies:** `pip install matplotlib pillow`

## Limitations & Out of Scope

- **Scale:** Built for manually composed figures (`<= 25` primary blocks) and 2D data charts; use `Graphviz`/`NetworkX` for 50+ node auto-layout graphs.
- **Out of scope:** Biological receptor pathways (`BioRender`), PCB/schematic EDA (`KiCad`), or 3D/photorealistic renders.

---

## 1. Choose Domain, Theme & Reference Guide

Pick **one** theme via `set_theme(name)` and read the matching domain reference before drawing:

| Domain | Theme | Key Conventions | Reference |
| :--- | :--- | :--- | :--- |
| **Hardware Accelerator / SoC** | `hw_arch` | TPU/Eyeriss muted fills (`compute`, `memory`, `io`, `control`) + thin `#2B2B2B` borders, wide bandwidth arrows, `PE` array with `⋯`/`⋮`, zoom callout | [references/hardware-rtl.md](./references/hardware-rtl.md) |
| **RTL / Digital Hardware** | `rtl_mono` | Sharp 90° (`radius=0, rad=0`), `#1A1A1A` borders, inner port pins (`draw_rtl_block`), bus slashes (`/16`), registers (`▷`), MUX, wire jumps | [references/hardware-rtl.md](./references/hardware-rtl.md) |
| **System / ML / Video Codec** | `academic_clean` | TCSVT/HiFiC muted fills + thin `#2B2B2B` borders, `neutral`/`blue`/`emphasis`/`accent`, phase dividers, vertical neural bars | [references/system-ml.md](./references/system-ml.md) |
| **2D Charts & RD Curves** | `academic_clean` + `CHART_STYLES` | Small multiples (`create_rd_grid`), thin 4-sided axes, 2D grids, `↑`/`↓` titles, 3-channel curves, shared top legend | [references/system-ml.md](./references/system-ml.md) |

---

## 2. Six Universal Design Rules

1. **Uniform Thin Neutral Borders + Muted Paper Fills:** Never use loud Office-style colored borders around boxes. Use **one uniform thin border** (`#2B2B2B` / `#1A1A1A`, `LW_BOX = 0.72 pt`) with low-saturation paper fills (`~78–86%` lightness).
2. **Strict 3-Step Typography & Stroke Scales:** Design at real venue width (`~3.5 in` 1-col or `~7.2–7.6 in` 2-col IEEE) using only 3 font sizes (`FONT_L1=9 pt` subfigure captions below panels, `FONT_L2=8 pt` block labels, `FONT_L3=7 pt` pins/ports/labels—never smaller) and 3 stroke weights (`0.60 pt` aux/dashed < `0.72 pt` boxes < `0.90 pt` wires, sleek arrowheads `0.075 x 0.034`).
3. **Tight Proportions & Open Background:** Size boxes snugly around text (`~0.34 in` 1-line, `~0.48 in` 2-line, `~0.64 in` 3-line)—avoid oversized empty boxes. Do not wrap entire subfigures in giant dashed frames; leave white breathing room and place `(a)`, `(b)` captions below.
4. **Domain-Accurate Geometry:** Sharp 90° (`radius=0, rad=0`) for hardware/RTL; subtle `0.03 in` corners for system/ML; trapezoids (`draw_mux`) for MUXes or Encoders/Decoders; rotated vertical bars for CNN stacks.
5. **Whitespace Labels & Semantic Arrows:** Place bandwidths (`32 GB/s`) and wire labels cleanly above/beside arrows (`halo=False`). Use solid dark for primary dataflow, dashed gray for control, and at most one crimson `accent` flow for training/callout focus.
6. **Verify Visually:** Run `check_diagram.py`, then inspect the rendered `.png` via `read_file` at target scale. Fix any cramped label, touching arrow, or unbalanced spacing before finishing.
