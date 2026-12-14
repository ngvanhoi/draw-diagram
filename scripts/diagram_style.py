"""Lean matplotlib helpers calibrated to IEEE/ISCA/NeurIPS palettes, typography, and stroke scales."""

from __future__ import annotations

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, FancyBboxPatch, PathPatch, Polygon, Rectangle
from matplotlib.path import Path as MplPath

# 3-step typography & stroke hierarchy (calibrated for 7.0-7.6 in 2-col or 3.5 in 1-col figures)
FONT_L1 = 9.0   # Subfigure labels (a), (b) and top-level section headers
FONT_L2 = 8.0   # Block / module names
FONT_L3 = 7.0   # Ports, bus widths (/16), bandwidths, wire annotations

LW_AUX = 0.60   # Grids, dashed group frames, phase dividers
LW_BOX = 0.72   # Uniform thin box/module borders (#2B2B2B / #1A1A1A)
LW_WIRE = 0.90  # Primary signal/datapath wires

THEMES: dict[str, dict[str, str]] = {
    "hw_arch": {
        "neutral": "#FFFFFF", "gray": "#EAECEF", "memory": "#C4DCF0",
        "compute": "#F9ECC2", "io": "#C8DFBD", "control": "#EBC6C6",
        "emphasis": "#9BC0E2", "zone": "#F7F8FA",
        "stroke": "#2B2B2B", "muted": "#595959", "accent": "#C62828",
    },
    "academic_clean": {
        "neutral": "#F4F5F7", "white": "#FFFFFF", "blue": "#C8DDF0",
        "green": "#D2E5C8", "amber": "#F8E09B", "lavender": "#DEC6E3",
        "rose": "#EBC6C6", "emphasis": "#9BC0E2", "hero": "#2F6FB0",
        "zone": "#F7F8FA", "stroke": "#2B2B2B", "muted": "#595959", "accent": "#C62828",
    },
    "rtl_mono": {
        "neutral": "#FFFFFF", "light": "#F2F3F5", "mid": "#E0E3E8", "dark": "#374151",
        "compute": "#F2F3F5", "memory": "#E0E3E8", "io": "#FFFFFF",
        "control": "#D6DBE0", "emphasis": "#E0E3E8", "zone": "#FFFFFF",
        "stroke": "#1A1A1A", "muted": "#525252", "accent": "#1A1A1A",
    },
}

CHART_STYLES: list[tuple[str, str, str]] = [
    ("#D62728", "-", "o"), ("#1F77B4", "--", "s"), ("#E67E22", "-.", "^"),
    ("#009E73", ":", "v"), ("#17BECF", "-", "D"), ("#6B7280", "--", "x"),
]

BoxRect = tuple[float, float, float, float]
_THEME_NAME = "academic_clean"
_PAL: dict[str, str] = dict(THEMES["academic_clean"])


def set_theme(name: str = "academic_clean", overrides: dict[str, str] | None = None) -> dict[str, str]:
    global _THEME_NAME
    if name not in THEMES:
        raise ValueError(f"Unknown theme '{name}'; choose from {tuple(THEMES)}")
    _THEME_NAME = name
    _PAL.clear()
    _PAL.update(THEMES[name])
    if overrides:
        _PAL.update(overrides)
    return dict(_PAL)


def auto_text_color(bg_hex: str) -> str:
    s = bg_hex.strip().lstrip("#")
    if len(s) != 6:
        return _PAL["stroke"]
    rgb = [int(s[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return "#FFFFFF" if (0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]) < 0.179 else _PAL["stroke"]


def _apply_rc() -> None:
    s = _PAL["stroke"]
    mpl.rcParams.update({
        "figure.facecolor": "#FFFFFF", "axes.facecolor": "#FFFFFF", "savefig.facecolor": "#FFFFFF",
        "savefig.dpi": 300, "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Helvetica", "Liberation Sans", "DejaVu Sans"],
        "mathtext.fontset": "dejavusans", "text.color": s, "axes.labelcolor": s,
        "xtick.color": s, "ytick.color": s, "svg.fonttype": "path", "pdf.fonttype": 42,
    })


def create_canvas(width_in: float, height_in: float):
    """Create a 1 data unit = 1 inch structural diagram canvas."""
    _apply_rc()
    fig, ax = plt.subplots(figsize=(width_in, height_in), dpi=300)
    ax.set_xlim(0.0, width_in)
    ax.set_ylim(0.0, height_in)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    return fig, ax


def create_rd_grid(rows: int = 1, cols: int = 2, *, width_in: float = 7.0, height_in: float | None = None,
                   sharex: bool = True, top_pad: float = 0.74):
    """Create a small-multiples figure grid with thin 4-sided axes and 2D grids."""
    _apply_rc()
    h = height_in or max(2.4, rows * 2.2 + 0.55)
    fig, axes = plt.subplots(rows, cols, figsize=(width_in, h), dpi=300, sharex=sharex, squeeze=False)
    for ax in axes.flat:
        for sp in ax.spines.values():
            sp.set_visible(True); sp.set_color("#4B5563"); sp.set_linewidth(0.68)
        ax.tick_params(axis="both", which="major", colors=_PAL["stroke"], labelsize=FONT_L2, length=3.0, width=0.60)
        ax.minorticks_on()
        ax.grid(True, which="major", color="#E5E7EB", ls="-", lw=0.50, zorder=0)
        ax.grid(True, which="minor", color="#F3F4F6", ls=":", lw=0.40, zorder=0)
        ax.set_axisbelow(True)
    fig.subplots_adjust(left=0.09, right=0.98, top=top_pad, bottom=0.14, wspace=0.24, hspace=0.34)
    return fig, axes


def box_anchor(box: BoxRect, side: str, offset: float = 0.0) -> tuple[float, float]:
    x, y, w, h = box
    return {
        "top": (x + 0.5 * w + offset, y + h), "bottom": (x + 0.5 * w + offset, y),
        "left": (x, y + 0.5 * h + offset), "right": (x + w, y + 0.5 * h + offset),
        "center": (x + 0.5 * w, y + 0.5 * h),
    }[side]


def _draw_lines(ax, cx: float, cy: float, text: str, fs: float, z: int, color: str,
                bold: bool = False, title_bold: bool = False, rotate: float = 0.0) -> None:
    if not text:
        return
    lines = text.split("\n")
    dy_px = fs * 1.22 * (ax.figure.dpi / 72.0)
    inv = ax.transData.inverted()
    lh = abs(inv.transform((0, dy_px))[1] - inv.transform((0, 0))[1])
    top_y = cy + 0.5 * (len(lines) - 1) * lh
    for i, ln in enumerate(lines):
        fw = "bold" if (bold or (title_bold and i == 0)) else "normal"
        ax.text(cx, top_y - i * lh if len(lines) > 1 else cy, ln, ha="center", va="center",
                fontsize=(fs if i == 0 else max(FONT_L3, fs - 0.5)), fontweight=fw, color=color,
                rotation=rotate, rotation_mode="anchor", zorder=z)


def draw_box(ax, x: float, y: float, w: float, h: float, text: str = "", *, role: str = "neutral",
             facecolor: str | None = None, edgecolor: str | None = None, lw: float = LW_BOX,
             radius: float | None = None, ls: str = "-", fontsize: float = FONT_L2,
             bold: bool = False, title_bold: bool = False, rotate: float = 0.0, zorder: int = 3) -> BoxRect:
    fc = facecolor if facecolor is not None else _PAL.get(role, _PAL["neutral"])
    ec = edgecolor if edgecolor is not None else _PAL["stroke"]
    r = (0.0 if _THEME_NAME in ("hw_arch", "rtl_mono") else 0.03) if radius is None else radius
    if r <= 1e-6:
        ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, lw=lw, ls=ls, zorder=zorder))
    else:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0.0,rounding_size={r}",
                                    facecolor=fc, edgecolor=ec, lw=lw, ls=ls, zorder=zorder))
    _draw_lines(ax, x + 0.5 * w, y + 0.5 * h, text, fontsize, zorder + 1, auto_text_color(fc),
                bold=bold, title_bold=title_bold, rotate=rotate)
    return (x, y, w, h)


def draw_group(ax, x: float, y: float, w: float, h: float, label: str = "", *,
               title_pos: str = "top_outside", facecolor: str | None = None,
               edgecolor: str | None = None, lw: float = LW_AUX, ls=(0, (4, 2.5)),
               fontsize: float = FONT_L2, zorder: int = 1) -> BoxRect:
    fc = facecolor if facecolor is not None else "none"
    ec = edgecolor if edgecolor is not None else _PAL["muted"]
    r = 0.0 if _THEME_NAME in ("hw_arch", "rtl_mono") else 0.04
    if r <= 1e-6:
        ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, lw=lw, ls=ls, zorder=zorder))
    else:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0.0,rounding_size={r}",
                                    facecolor=fc, edgecolor=ec, lw=lw, ls=ls, zorder=zorder))
    if label:
        if title_pos == "top_outside":
            ax.text(x + 0.5 * w, y + h + 0.04, label, ha="center", va="bottom",
                    fontsize=fontsize, fontweight="bold", color=_PAL["stroke"], zorder=zorder + 1)
        elif title_pos == "top_tab":
            ax.text(x + 0.04, y + h + 0.04, label, ha="left", va="bottom",
                    fontsize=fontsize, fontweight="bold", color=_PAL["stroke"], zorder=zorder + 1)
        else:
            ax.text(x + 0.09, y + h - 0.08, label, ha="left", va="top",
                    fontsize=fontsize, fontweight="bold", color=_PAL["stroke"], zorder=zorder + 1)
    return (x, y, w, h)


def draw_subfigure_label(ax, cx: float, y: float, text: str, *, fontsize: float = FONT_L1) -> None:
    """Draw standard IEEE subfigure caption centered below a panel."""
    ax.text(cx, y, text, ha="center", va="top", fontsize=fontsize, fontweight="bold", color=_PAL["stroke"], zorder=7)


def _arrow_head(ax, p0: tuple[float, float], p1: tuple[float, float], color: str,
                head_len: float, head_hw: float, z: int) -> None:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    d = (dx * dx + dy * dy) ** 0.5
    if d <= 1e-6:
        return
    ux, uy = dx / d, dy / d
    nx, ny = -uy, ux
    notch = (p1[0] - ux * head_len * 0.65, p1[1] - uy * head_len * 0.65)
    wl = (p1[0] - ux * head_len + nx * head_hw, p1[1] - uy * head_len + ny * head_hw)
    wr = (p1[0] - ux * head_len - nx * head_hw, p1[1] - uy * head_len - ny * head_hw)
    ax.add_patch(Polygon([p1, wl, notch, wr], closed=True, facecolor=color, edgecolor="none", zorder=z))


def ortho_arrow(ax, pts: list[tuple[float, float]], *, rad: float | None = None, color: str | None = None,
                semantic: str = "primary", lw: float = LW_WIRE, ls: str | None = None,
                head_len: float = 0.075, head_hw: float = 0.034, both_ends: bool = False, zorder: int = 4) -> None:
    if len(pts) < 2:
        return
    eff_ls = ls if ls is not None else ("--" if semantic == "control" else "-")
    c = color if color is not None else (
        _PAL["accent"] if semantic in ("accent", "train") else (_PAL["muted"] if semantic == "control" or eff_ls != "-" else _PAL["stroke"])
    )
    r_cfg = (0.0 if _THEME_NAME in ("hw_arch", "rtl_mono") else 0.045) if rad is None else rad
    work = list(pts)
    for idx, seg_a, seg_b in ((0, pts[1], pts[0]) if both_ends else (-99, (0, 0), (0, 0)), (-1, pts[-2], pts[-1])):
        if idx == -99:
            continue
        dx, dy = seg_b[0] - seg_a[0], seg_b[1] - seg_a[1]
        d = (dx * dx + dy * dy) ** 0.5
        if d > 1e-6:
            trim = min(head_len * 0.55, 0.35 * d)
            work[idx] = (seg_b[0] - dx / d * trim, seg_b[1] - dy / d * trim)

    if len(work) == 2 or r_cfg <= 1e-6:
        ax.plot([p[0] for p in work], [p[1] for p in work], color=c, lw=lw, ls=eff_ls, solid_capstyle="butt", zorder=zorder)
    else:
        verts, codes = [work[0]], [MplPath.MOVETO]
        for i in range(1, len(work) - 1):
            ax0, ay0 = work[i - 1]; bx, by = work[i]; cx0, cy0 = work[i + 1]
            d1, d2 = ((bx - ax0) ** 2 + (by - ay0) ** 2) ** 0.5, ((cx0 - bx) ** 2 + (cy0 - by) ** 2) ** 0.5
            if d1 <= 1e-6 or d2 <= 1e-6:
                continue
            r = min(r_cfg, 0.42 * d1, 0.42 * d2)
            verts.extend([(bx - (bx - ax0) / d1 * r, by - (by - ay0) / d1 * r), (bx, by),
                          (bx + (cx0 - bx) / d2 * r, by + (cy0 - by) / d2 * r)])
            codes.extend([MplPath.LINETO, MplPath.CURVE3, MplPath.CURVE3])
        verts.append(work[-1]); codes.append(MplPath.LINETO)
        ax.add_patch(PathPatch(MplPath(verts, codes), facecolor="none", edgecolor=c, lw=lw, ls=eff_ls,
                               capstyle="round", joinstyle="round", zorder=zorder))
    _arrow_head(ax, pts[-2], pts[-1], c, head_len, head_hw, zorder + 1)
    if both_ends:
        _arrow_head(ax, pts[1], pts[0], c, head_len, head_hw, zorder + 1)


def draw_rtl_block(ax, x: float, y: float, w: float, h: float, title: str, *,
                   left_ports: tuple[str, ...] = (), right_ports: tuple[str, ...] = (),
                   top_ports: tuple[str, ...] = (), bottom_ports: tuple[str, ...] = (),
                   role: str = "neutral", lw: float = LW_BOX, fontsize: float = FONT_L2,
                   port_fs: float = FONT_L3, zorder: int = 3) -> tuple[BoxRect, dict[str, tuple[float, float]]]:
    """Draw a sharp RTL module with inner pin labels and return (rect, {port: (px, py)})."""
    fc = _PAL.get(role, _PAL["neutral"])
    ec = _PAL["stroke"]
    fg = auto_text_color(fc)
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, lw=lw, zorder=zorder))
    title_y = y + h - 0.11 if (left_ports or right_ports or top_ports) else y + 0.5 * h
    ax.text(x + 0.5 * w, title_y, title, ha="center", va="center", fontsize=fontsize, fontweight="bold", color=fg, zorder=zorder + 1)
    pins: dict[str, tuple[float, float]] = {}
    y_hi = y + h - (0.25 if title else 0.10)
    y_lo = y + (0.24 if bottom_ports else 0.10)
    for side, ports in (("left", left_ports), ("right", right_ports)):
        for i, p in enumerate(ports):
            py = 0.5 * (y_hi + y_lo) if len(ports) == 1 else y_hi - i * (y_hi - y_lo) / (len(ports) - 1)
            px = x if side == "left" else x + w
            pins[p] = (px, py)
            is_clk = p.lower().startswith("clk")
            if is_clk:
                cw, ch = 0.055, 0.042
                sx = 1.0 if side == "left" else -1.0
                ax.add_patch(Polygon([(px, py - ch), (px + sx * cw, py), (px, py + ch)],
                                     closed=False, facecolor="none", edgecolor=ec, lw=0.72, zorder=zorder + 1))
            pad_x = 0.085 if is_clk else 0.045
            ax.text(px + (pad_x if side == "left" else -pad_x), py, p,
                    ha=("left" if side == "left" else "right"), va="center", fontsize=port_fs, color=fg, zorder=zorder + 1)
    for side, ports in (("top", top_ports), ("bottom", bottom_ports)):
        for i, p in enumerate(ports):
            px = x + 0.5 * w if len(ports) == 1 else x + 0.22 + i * (w - 0.44) / (len(ports) - 1)
            py = (y + h) if side == "top" else y
            pins[p] = (px, py)
            is_clk = p.lower().startswith("clk")
            if is_clk:
                cw, ch = 0.045, 0.055
                sy = -1.0 if side == "top" else 1.0
                ax.add_patch(Polygon([(px - cw, py), (px, py + sy * ch), (px + cw, py)],
                                     closed=False, facecolor="none", edgecolor=ec, lw=0.72, zorder=zorder + 1))
            pad_y = 0.085 if is_clk else 0.045
            ax.text(px, py + (-pad_y if side == "top" else pad_y), p,
                    ha="center", va=("top" if side == "top" else "bottom"), fontsize=port_fs, color=fg, zorder=zorder + 1)
    return (x, y, w, h), pins


def draw_bus_slash(ax, x: float, y: float, width_label: str = "", *, size: float = 0.040,
                   fontsize: float = FONT_L3, offset: tuple[float, float] = (0.0, 0.085),
                   color: str | None = None, zorder: int = 6) -> None:
    c = color or _PAL["stroke"]
    ax.plot([x - size, x + size], [y - size, y + size], color=c, lw=0.80, zorder=zorder)
    if width_label:
        ax.text(x + offset[0], y + offset[1], width_label, ha="center", va="center", fontsize=fontsize, color=c, zorder=zorder + 1)


def draw_register(ax, x: float, y: float, w: float, h: float, label: str = "REG", *,
                  clk_side: str = "bottom", role: str = "neutral", lw: float = LW_BOX,
                  fontsize: float = FONT_L3, zorder: int = 4) -> BoxRect:
    fc = _PAL.get(role, _PAL["neutral"])
    ec = _PAL["stroke"]
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, lw=lw, zorder=zorder))
    if clk_side == "bottom":
        cw, ch, cx = min(0.08, 0.28 * w), min(0.07, 0.22 * h), x + 0.5 * w
        ax.add_patch(Polygon([(cx - cw, y), (cx, y + ch), (cx + cw, y)], closed=False, facecolor="none", edgecolor=ec, lw=0.70, zorder=zorder + 1))
    else:
        cw, ch, cy = min(0.07, 0.28 * w), min(0.08, 0.26 * h), y + 0.25 * h
        ax.add_patch(Polygon([(x, cy - ch), (x + cw, cy), (x, cy + ch)], closed=False, facecolor="none", edgecolor=ec, lw=0.70, zorder=zorder + 1))
    if label:
        _draw_lines(ax, x + 0.5 * w, y + (0.56 * h if clk_side == "bottom" else 0.5 * h), label, fontsize, zorder + 1, auto_text_color(fc))
    return (x, y, w, h)


def draw_mux(ax, x: float, y: float, w: float, h: float, label: str = "", *, orientation: str = "right",
             taper: float = 0.22, role: str = "neutral", lw: float = LW_BOX, fontsize: float = FONT_L3, zorder: int = 3) -> BoxRect:
    fc = _PAL.get(role, _PAL["neutral"])
    dy = max(0.0, min(0.4 * h, taper * h))
    verts = [(x, y), (x + w, y + dy), (x + w, y + h - dy), (x, y + h)] if orientation == "right" else [(x, y + dy), (x + w, y), (x + w, y + h), (x, y + h - dy)]
    ax.add_patch(Polygon(verts, closed=True, facecolor=fc, edgecolor=_PAL["stroke"], lw=lw, joinstyle="miter", zorder=zorder))
    _draw_lines(ax, x + 0.5 * w, y + 0.5 * h, label, fontsize, zorder + 1, auto_text_color(fc))
    return (x, y, w, h)


def draw_operator(ax, cx: float, cy: float, symbol: str = "+", *, radius: float = 0.10,
                  lw: float = LW_BOX, fontsize: float = 8.5, zorder: int = 5) -> BoxRect:
    ax.add_patch(Circle((cx, cy), radius, facecolor="#FFFFFF", edgecolor=_PAL["stroke"], lw=lw, zorder=zorder))
    ax.text(cx, cy, symbol, ha="center", va="center", fontsize=fontsize, color=_PAL["stroke"], zorder=zorder + 1)
    return (cx - radius, cy - radius, 2 * radius, 2 * radius)


def draw_wide_arrow(ax, p1: tuple[float, float], p2: tuple[float, float], label: str = "", *,
                    width: float = 0.10, role: str = "memory", facecolor: str | None = None,
                    fontsize: float = FONT_L3, label_pos: str = "above", both_ends: bool = False, zorder: int = 3) -> None:
    """Draw a sleek TPU-style wide bandwidth ribbon arrow with label outside above/beside by default."""
    fc = facecolor or _PAL.get(role, _PAL["neutral"])
    ec = _PAL["stroke"]
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    L = (dx * dx + dy * dy) ** 0.5
    if L <= 1e-6:
        return
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    hw, ahw, hl = 0.5 * width, 0.92 * width, min(0.11, 0.32 * L)
    pts = []
    if both_ends:
        pts.extend([(p1[0], p1[1]), (p1[0] + ux * hl + nx * ahw, p1[1] + uy * hl + ny * ahw), (p1[0] + ux * hl + nx * hw, p1[1] + uy * hl + ny * hw)])
    else:
        pts.append((p1[0] + nx * hw, p1[1] + ny * hw))
    pts.extend([
        (p2[0] - ux * hl + nx * hw, p2[1] - uy * hl + ny * hw),
        (p2[0] - ux * hl + nx * ahw, p2[1] - uy * hl + ny * ahw),
        (p2[0], p2[1]),
        (p2[0] - ux * hl - nx * ahw, p2[1] - uy * hl - ny * ahw),
        (p2[0] - ux * hl - nx * hw, p2[1] - uy * hl - ny * hw),
    ])
    if both_ends:
        pts.extend([(p1[0] + ux * hl - nx * hw, p1[1] + uy * hl - ny * hw), (p1[0] + ux * hl - nx * ahw, p1[1] + uy * hl - ny * ahw)])
    else:
        pts.append((p1[0] - nx * hw, p1[1] - ny * hw))
    ax.add_patch(Polygon(pts, closed=True, facecolor=fc, edgecolor=ec, lw=0.65, zorder=zorder))
    if label:
        mx, my = 0.5 * (p1[0] + p2[0]), 0.5 * (p1[1] + p2[1])
        if label_pos == "inside":
            ax.text(mx, my, label, ha="center", va="center", fontsize=fontsize, color=auto_text_color(fc), zorder=zorder + 1)
        elif abs(dy) >= abs(dx):
            ax.text(mx + ahw + 0.04, my, label, ha="left", va="center", fontsize=fontsize, color=ec, zorder=zorder + 1)
        else:
            dy_off = ahw + 0.04 if label_pos == "above" else -(ahw + 0.04)
            ax.text(mx, my + dy_off, label, ha="center", va=("bottom" if label_pos == "above" else "top"),
                    fontsize=fontsize, color=ec, zorder=zorder + 1)


def draw_zoom_callout(ax, src_rect: BoxRect, dst_rect: BoxRect, *, color: str | None = None,
                      lw: float = 0.85, zorder: int = 5) -> None:
    """Draw a dashed highlight around src_rect and tangent zoom rays framing dst_rect."""
    c = color or _PAL["accent"]
    sx, sy, sw, sh = src_rect
    dx, dy, dw, dh = dst_rect
    pad = 0.03
    sx0, sy0, sx1, sy1 = sx - pad, sy - pad, sx + sw + pad, sy + sh + pad
    ax.add_patch(Rectangle((sx0, sy0), sx1 - sx0, sy1 - sy0, facecolor="none", edgecolor=c, lw=lw, ls="--", zorder=zorder))
    scx, scy = 0.5 * (sx0 + sx1), 0.5 * (sy0 + sy1)
    dcx, dcy = dx + 0.5 * dw, dy + 0.5 * dh
    if abs(dcx - scx) >= abs(dcy - scy) and (dy + dh > sy0 and dy < sy1):
        rays = [((sx1, sy1), (dx, dy + dh)), ((sx1, sy0), (dx, dy))] if dcx >= scx else [((sx0, sy1), (dx + dw, dy + dh)), ((sx0, sy0), (dx + dw, dy))]
    elif dy + dh <= sy0:
        rays = [((sx0, sy0), (dx, dy + dh)), ((sx1, sy0), (dx + dw, dy + dh))]
    elif dy >= sy1:
        rays = [((sx0, sy1), (dx, dy)), ((sx1, sy1), (dx + dw, dy))]
    elif dcx >= scx:
        rays = [((sx0, sy1), (dx, dy + dh)), ((sx1, sy0), (dx + dw, dy))]
    else:
        rays = [((sx0, sy0), (dx, dy)), ((sx1, sy1), (dx + dw, dy + dh))]
    for a, b in rays:
        ax.plot([a[0], b[0]], [a[1], b[1]], color=c, lw=0.75, ls="--", zorder=zorder)


def draw_junction_dot(ax, x: float, y: float, *, radius: float = 0.028, color: str | None = None, zorder: int = 6) -> None:
    ax.add_patch(Circle((x, y), radius, facecolor=color or _PAL["stroke"], edgecolor="none", zorder=zorder))


def draw_ellipsis(ax, cx: float, cy: float, *, vertical: bool = False, spacing: float = 0.045,
                 radius: float = 0.011, color: str | None = None, zorder: int = 5) -> None:
    c = color or _PAL["stroke"]
    for d in (-spacing, 0.0, spacing):
        px, py = (cx, cy + d) if vertical else (cx + d, cy)
        ax.add_patch(Circle((px, py), radius, facecolor=c, edgecolor="none", zorder=zorder))


def draw_wire_jump(ax, x: float, y: float, *, radius: float = 0.038, vertical: bool = False,
                   color: str | None = None, lw: float = LW_WIRE, zorder: int = 5) -> None:
    c = color or _PAL["stroke"]
    if not vertical:
        ax.plot([x - radius * 0.95, x + radius * 0.95], [y, y], color="#FFFFFF", lw=lw + 2.2, solid_capstyle="butt", zorder=zorder)
        ax.add_patch(Arc((x, y), 2 * radius, 2 * radius, angle=0, theta1=0, theta2=180, color=c, lw=lw, zorder=zorder + 1))
    else:
        ax.plot([x, x], [y - radius * 0.95, y + radius * 0.95], color="#FFFFFF", lw=lw + 2.2, solid_capstyle="butt", zorder=zorder)
        ax.add_patch(Arc((x, y), 2 * radius, 2 * radius, angle=0, theta1=270, theta2=90, color=c, lw=lw, zorder=zorder + 1))


def draw_phase_divider(ax, x0: float, x1: float, y: float, *, top_label: str = "", bottom_label: str = "",
                       align: str = "right", fontsize: float = FONT_L2, zorder: int = 2) -> None:
    ax.plot([x0, x1], [y, y], color=_PAL["muted"], lw=0.75, ls=(0, (4, 2.5)), zorder=zorder)
    tx = x1 - 0.04 if align == "right" else (x0 + 0.04 if align == "left" else 0.5 * (x0 + x1))
    if top_label:
        ax.text(tx, y + 0.04, top_label, ha=align, va="bottom", fontsize=fontsize, fontweight="bold", color=_PAL["stroke"], zorder=zorder + 1)
    if bottom_label:
        ax.text(tx, y - 0.04, bottom_label, ha=align, va="top", fontsize=fontsize, fontweight="bold", color=_PAL["stroke"], zorder=zorder + 1)


def draw_edge_label(ax, x: float, y: float, text: str, *, fontsize: float = FONT_L3, color: str | None = None,
                    ha: str = "center", va: str = "center", halo: bool = False, zorder: int = 6) -> None:
    kw = {"bbox": {"facecolor": "#FFFFFF", "edgecolor": "none", "pad": 1.0}} if halo else {}
    ax.text(x, y, text, ha=ha, va=va, fontsize=fontsize, color=color or _PAL["stroke"], zorder=zorder, **kw)


def draw_legend_box(ax, x: float, y: float, items: list[tuple[str, str, str]], *, fontsize: float = FONT_L3,
                    line_len: float = 0.28, row_gap: float = 0.20, pad: float = 0.08, zorder: int = 7) -> BoxRect:
    if not items:
        return (x, y, 0.0, 0.0)
    w = pad * 2 + line_len + 0.08 + max(0.65, max(len(lbl) for lbl, _, _ in items) * fontsize * 0.0080)
    h = pad * 2 + max(1, len(items) - 1) * row_gap + 0.14
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.0,rounding_size=0.03",
                                facecolor="#FFFFFF", edgecolor=_PAL["muted"], lw=0.65, zorder=zorder))
    top_y = y + h - pad - 0.07
    for idx, (lbl, col, ls) in enumerate(items):
        ry = top_y - idx * row_gap
        ax.plot([x + pad, x + pad + line_len], [ry, ry], color=col, lw=LW_WIRE, ls=ls, zorder=zorder + 1)
        _arrow_head(ax, (x + pad, ry), (x + pad + line_len, ry), col, 0.075, 0.034, zorder + 2)
        ax.text(x + pad + line_len + 0.07, ry, lbl, ha="left", va="center", fontsize=fontsize, color=_PAL["stroke"], zorder=zorder + 1)
    return (x, y, w, h)


def save_diagram(fig, stem: str | Path, *, dpi: int = 300, export_pdf: bool = False) -> tuple[Path, Path]:
    out = Path(stem).with_suffix("")
    out.parent.mkdir(parents=True, exist_ok=True)
    png_path, svg_path = out.with_suffix(".png"), out.with_suffix(".svg")
    fig.savefig(png_path, dpi=dpi, facecolor="#FFFFFF", pad_inches=0.05)
    fig.savefig(svg_path, facecolor="#FFFFFF", pad_inches=0.05)
    if export_pdf:
        fig.savefig(out.with_suffix(".pdf"), facecolor="#FFFFFF", pad_inches=0.05)
    plt.close(fig)
    return png_path, svg_path
