# System, ML Architecture & Quantitative Chart Guide

Calibrated directly from **IEEE TCSVT**, **IEEE JETCAS**, **NeurIPS HiFiC**, and **IEEE JSTSP**.

## 1. System & Deep Learning Architectures (`theme="academic_clean"`)

- **Color Budget & Uniform `#2B2B2B` Borders (`0.72 pt`):**
  - Baseline / standard encoder blocks: `neutral` (`#F4F5F7`) or `white` (`#FFFFFF`).
  - Supporting modules: 1–2 muted paper tones (`blue` `#C8DDF0`, `green` `#D2E5C8`, `amber` `#F8E09B`, `lavender` `#DEC6E3`).
  - Highlighted proposed block: `emphasis` (`#9BC0E2` soft sky with dark bold text, TCSVT style) or `hero` (`#2F6FB0` with white text).
- **Two-Phase Training vs. Deployment:** Separate differentiable training/proxy paths (top lane, `semantic="accent"` `#C62828` arrows) from deployment/inference (bottom lane, solid `#2B2B2B` arrows) using `draw_phase_divider(...)` and `draw_legend_box(...)`.
- **Compact Neural Stacks:** Use rotated vertical bars (`draw_box(..., rotate=90)`, width `~0.24 in`) + `draw_operator` (`+`, `C`) for skips/concat, and `draw_mux(..., orientation="right"|"left")` for Encoder/Decoder trapezoids.
- **Spatial Grids:** Use `Rectangle` grids or `imshow` frame crops to depict CTU/tile partitions, QP maps, or residual maps directly.

## 2. Quantitative Plots & RD Curves (`create_rd_grid` + `CHART_STYLES`)

- **Small Multiples:** Use `create_rd_grid(rows, cols, width_in=7.0)` for multi-metric (`PSNR ↑`, `MS-SSIM ↑`, `LPIPS ↓`, `FID ↓`) or multi-dataset plots:
  - Thin 4-sided frame (`0.68 pt`), subtle 2D major/minor gridlines.
  - **One shared legend** centered above all panels (`fig.legend(..., loc="upper center", bbox_to_anchor=(0.5, 0.96), ncol=...)`)—never repeat identical legends inside every subplot.
  - Encode curves across **3 channels** via `CHART_STYLES[i] = (color, linestyle, marker)` (`#D62728`, `#1F77B4`, `#E67E22`, `#009E73`, `#17BECF`, `#6B7280`).
  - Place direction arrows (`↑` higher better, `↓` lower better) directly in subplot titles.

## 3. Minimal Snippets

### A. Two-Phase Architecture (`academic_clean`)
```python
from diagram_style import box_anchor, create_canvas, draw_box, draw_edge_label, draw_legend_box, draw_mux, draw_phase_divider, ortho_arrow, save_diagram, set_theme

pal = set_theme("academic_clean")
fig, ax = create_canvas(6.8, 2.6)
x0  = draw_box(ax, 0.25, 0.95, 0.90, 0.65, "Input\n$I_t$", role="white")
net = draw_box(ax, 1.65, 0.95, 1.15, 0.65, "Proposed\nDAQ Net", role="emphasis", bold=True)
pe  = draw_mux(ax, 3.45, 1.60, 0.90, 0.62, "Proxy\nEnc", orientation="right", role="blue")
pd  = draw_mux(ax, 4.70, 1.60, 0.90, 0.62, "Proxy\nDec", orientation="left", role="blue")
draw_phase_divider(ax, 3.15, 6.55, 1.32, top_label="Training Stage", bottom_label="Applying Stage")
he  = draw_mux(ax, 3.45, 0.35, 0.90, 0.62, "HEVC\nEnc", orientation="right", role="green")
hd  = draw_mux(ax, 4.70, 0.35, 0.90, 0.62, "HEVC\nDec", orientation="left", role="green")
ortho_arrow(ax, [box_anchor(x0, "right"), box_anchor(net, "left")])
ortho_arrow(ax, [box_anchor(net, "right", 0.12), (3.15, 1.91), box_anchor(pe, "left")], semantic="accent")
ortho_arrow(ax, [box_anchor(pe, "right"), box_anchor(pd, "left")], semantic="accent")
ortho_arrow(ax, [box_anchor(net, "right", -0.12), (3.15, 0.66), box_anchor(he, "left")])
ortho_arrow(ax, [box_anchor(he, "right"), box_anchor(hd, "left")])
draw_edge_label(ax, 3.20, 0.48, "QP Map")
draw_legend_box(ax, 5.78, 1.80, [("Train", pal["accent"], "-"), ("Infer", pal["stroke"], "-")])
save_diagram(fig, "output/two_phase_ml")
```

### B. Small Multiples RD Curves
```python
from diagram_style import CHART_STYLES, create_rd_grid, save_diagram, set_theme

set_theme("academic_clean")
fig, axes = create_rd_grid(1, 2, width_in=6.8, height_in=2.7, top_pad=0.72)
bpp = [0.1, 0.2, 0.3, 0.4]
for i, (name, psnr, lpips) in enumerate([("Proposed", [32.4, 34.6, 36.1, 37.2], [0.06, 0.045, 0.036, 0.030]),
                                        ("HEVC Anchor", [31.0, 33.2, 34.8, 36.0], [0.22, 0.175, 0.145, 0.125])]):
    c, ls, mk = CHART_STYLES[i]
    axes[0, 0].plot(bpp, psnr, color=c, ls=ls, marker=mk, ms=4.2, lw=1.3, label=name)
    axes[0, 1].plot(bpp, lpips, color=c, ls=ls, marker=mk, ms=4.2, lw=1.3)
axes[0, 0].set_title("PSNR (dB) ↑", fontsize=8.5); axes[0, 1].set_title("LPIPS ↓", fontsize=8.5)
for ax in axes.flat: ax.set_xlabel("Bitrate (bpp)", fontsize=8.0)
h, l = axes[0, 0].get_legend_handles_labels()
fig.legend(h, l, loc="upper center", bbox_to_anchor=(0.5, 0.96), ncol=2, frameon=True, edgecolor="#D1D5DB", fontsize=7.8)
save_diagram(fig, "output/rd_curves", export_pdf=True)
```
