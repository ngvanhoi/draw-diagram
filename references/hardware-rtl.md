# Hardware Accelerator & RTL Diagram Guide

Calibrated directly from **Google TPU (ISCA 2017)**, **Eyeriss v2 (IEEE JETCAS)**, **Gemmini (DAC 2021)**, **IEEE JSSC**, and digital RTL/HLS specs.

## 1. Hardware Accelerator & SoC (`theme="hw_arch"`)

- **Palette & Uniform Border:** Use thin `#2B2B2B` (`0.72 pt`) borders with muted TPU/Eyeriss fills:
  - `compute` (`#F9ECC2` warm cream): PE arrays, MACs, ALUs, activation/pooling.
  - `memory` (`#C4DCF0` ice blue): Global Buffer (GLB), SRAM banks, Scratchpad, Accumulators, RF.
  - `io` (`#C8DFBD` sage green): Off-chip DRAM, PCIe/AXI DMA, NoC routers.
  - `control` (`#EBC6C6` dusty rose): Top controller, FSM, scheduler, arbiter.
  - `neutral` (`#FFFFFF` / `gray` `#EAECEF`): Auxiliary glue/datapath blocks.
- **TPU-Style Wide Bandwidth Arrows:** Use `draw_wide_arrow(ax, p1, p2, "32 GB/s", role="io", both_ends=True)` — keep `width=0.10–0.12 in` and put the bandwidth label **above** the ribbon (`label_pos="above"`), never crammed inside a narrow arrow.
- **Parameterized Arrays + Zoom-In Callout:** When drawing an `N×M` PE or Tile array (`16×12`), draw `2×2` or `3×3` corner cells with `draw_ellipsis` (3 crisp vector dots, Gemmini Fig. 2 style), highlight one cell with `draw_zoom_callout`, and expand its microarchitecture (`RF`, `MUX`, `×`, `+`, `Reg`) beside or below it.
- **Zero-Crossing Control Layout:** Place `Host / AXI DMA` adjacent to `Top Controller` (e.g., top-left) and `DRAM` aligned with `GLB` below it so control wires never cross high-bandwidth ribbon arrows or their labels.
- **HLS Streaming / Line Buffers:** Pair a 2D input feature grid + dashed sliding window with row-buffer banks (`Line Buffer`) to show spatial data reuse cleanly.

## 2. RTL / Digital Block Diagrams (`theme="rtl_mono"`)

- **Strict Geometry:** `hw_arch` and `rtl_mono` default to sharp 90° (`radius=0, rad=0`). Enclose top-level modules with a light dash-dot or dashed boundary only when showing chip/module I/O pads (e.g. `viterbi_top`), reserving **`>= 0.45 in` external I/O lead-in/lead-out wires** with explicit external pin labels at their tips.
- **Module Pins, Clock Triangles & Bus Widths:** Use `draw_rtl_block(...)` (`7.0 pt` pins aligned cleanly inside edges; any `clk*` port automatically receives a clock triangle notch `△`) and mark multi-bit buses with `draw_bus_slash(ax, x, y, "16")`.
- **Inline Alignment & Crossing Hygiene:**
  - Align inline pipeline blocks (`REG`, `MUX`, operators) to the exact pin coordinate (`reg_y = pin_y - 0.5 * reg_h`) so buses remain strictly `0°`/`90°`—never slanted.
  - Use `draw_register(ax, x, y, w, h, "REG")` with clock triangle `△` on pipeline boundaries.
  - Use `draw_mux(ax, x, y, w, h, "MUX")` with select signal entering the slanted side.
  - Use `draw_junction_dot` for real wire splits and place `draw_wire_jump` **strictly at verified `(x_cross, y_cross)` intersections** where two orthogonal wires actually cross (`clk`/`rst_n`).
- **Timing / Waveforms:** Align clock cycles with light vertical grid lines (`0.50 pt`), square `clk`, trapezoidal bus transitions with hex values (`0xEF52`), and latency span arrows.

## 3. Minimal Snippets (Calibrated to `7.4 in` IEEE 2-Col Width)

### A. Accelerator Top-Level + PE Zoom-In (`hw_arch`)
```python
from diagram_style import box_anchor, create_canvas, draw_box, draw_wide_arrow, draw_zoom_callout, ortho_arrow, save_diagram, set_theme

set_theme("hw_arch")
fig, ax = create_canvas(4.4, 2.8)
dram = draw_box(ax, 0.15, 1.15, 0.72, 0.68, "Off-Chip\nDRAM", role="io")
glb  = draw_box(ax, 1.45, 1.15, 0.85, 0.68, "GLB\nSRAM", role="memory")
arr  = draw_box(ax, 2.85, 1.05, 0.90, 0.88, "PE Array\n16×12", role="compute", title_bold=True)
pe_s = draw_box(ax, 3.38, 1.12, 0.28, 0.24, "PE", role="compute", fontsize=7.0)
zoom = draw_box(ax, 2.85, 0.15, 1.35, 0.65, "PE: MAC + RF", role="compute")
draw_wide_arrow(ax, box_anchor(dram, "right"), box_anchor(glb, "left"), "32 GB/s", role="io", both_ends=True)
draw_wide_arrow(ax, box_anchor(glb, "right"), (2.85, 1.49), "128 GB/s", role="memory")
draw_zoom_callout(ax, pe_s, zoom)
save_diagram(fig, "output/accel_zoom")
```

### B. RTL Datapath (`rtl_mono`)
```python
from diagram_style import create_canvas, draw_bus_slash, draw_register, draw_rtl_block, ortho_arrow, save_diagram, set_theme

set_theme("rtl_mono")
fig, ax = create_canvas(3.8, 1.8)
_, p1 = draw_rtl_block(ax, 0.2, 0.35, 1.05, 1.05, "bmu", left_ports=("rx[1:0]",), right_ports=("bm[1:0]",))
reg = draw_register(ax, 1.65, 0.65, 0.42, 0.45, "REG")
_, p2 = draw_rtl_block(ax, 2.50, 0.35, 1.05, 1.05, "acsu", left_ports=("bm_r",), right_ports=("pm[4:0]",))
ortho_arrow(ax, [p1["bm[1:0]"], (reg[0], reg[1] + 0.22)])
draw_bus_slash(ax, 1.44, p1["bm[1:0]"][1], "2")
ortho_arrow(ax, [(reg[0] + reg[2], reg[1] + 0.22), p2["bm_r"]])
save_diagram(fig, "output/rtl_datapath")
```
