# draw-diagram

An agent skill for drawing research-paper-grade structural diagrams (hardware accelerators, RTL block diagrams, system/ML pipelines, spatial grids) and 2D data charts using `matplotlib` or `.drawio`.

## Features & Themes

- **`hw_arch`** — Hardware accelerators and SoC diagrams (TPU/Eyeriss muted fills, thin `#2B2B2B` borders, wide bandwidth arrows, PE arrays, zoom callouts).
- **`rtl_mono`** — Digital hardware and RTL schematics (sharp 90° geometry, `#1A1A1A` borders, inner port pins with automatic clock triangle `△`, bus slashes, registers, MUXes, wire jumps).
- **`academic_clean`** — System/ML and video codec pipelines (muted fills, thin `#2B2B2B` borders, phase dividers, vertical neural bars).
- **`CHART_STYLES`** — 2D charts and rate-distortion small multiples (`create_rd_grid`, thin 4-sided axes, 2D grids, shared top legend).

## Structure

- `SKILL.md` — Skill entrypoint, domain/theme router, and universal design rules.
- `references/hardware-rtl.md` — Guidelines and snippets for `hw_arch` and `rtl_mono`.
- `references/system-ml.md` — Guidelines and snippets for `academic_clean` and `CHART_STYLES`.
- `scripts/diagram_style.py` — `matplotlib` theme setup and structural/RTL drawing primitives.
- `scripts/drawio_export.py` — `.drawio` XML exporter synced with the same themes.
- `scripts/check_diagram.py` — Automated verification for DPI/margins (PNG), overlaps/wire-crossing-text (SVG), and XML/overlaps (`.drawio`).

## Prerequisites

```bash
pip install matplotlib pillow
```

## Installation

Clone directly into your agent's skills directory:

```bash
# Antigravity
git clone https://github.com/ngvanhoi/draw-diagram.git ~/.gemini/config/skills/draw-diagram

# Claude Code
git clone https://github.com/ngvanhoi/draw-diagram.git ~/.claude/skills/draw-diagram
```
