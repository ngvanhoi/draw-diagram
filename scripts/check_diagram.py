#!/usr/bin/env python3
"""Lean sanity checker for rendered diagrams (PNG DPI/margins, SVG text overlap/bounds, .drawio XML)."""

from __future__ import annotations

import argparse
import html
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    Image = None  # type: ignore[assignment]

SVG_NS = "http://www.w3.org/2000/svg"
XLINK_NS = "http://www.w3.org/1999/xlink"


def _mat_mul(m1, m2):
    a1, b1, c1, d1, e1, f1 = m1
    a2, b2, c2, d2, e2, f2 = m2
    return (a1 * a2 + c1 * b2, b1 * a2 + d1 * b2, a1 * c2 + c1 * d2, b1 * c2 + d1 * d2, a1 * e2 + c1 * f2 + e1, b1 * e2 + d1 * f2 + f1)


def _parse_tfm(expr: str | None):
    mat = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)
    for fn, raw in re.findall(r"(translate|scale|rotate|matrix)\(([^)]+)\)", expr or ""):
        n = [float(x) for x in re.split(r"[\s,]+", raw.strip()) if x]
        if fn == "translate":
            m = (1.0, 0.0, 0.0, 1.0, n[0], n[1] if len(n) > 1 else 0.0)
        elif fn == "scale":
            m = (n[0], 0.0, 0.0, n[1] if len(n) > 1 else n[0], 0.0, 0.0)
        elif fn == "rotate":
            ca, sa = math.cos(math.radians(n[0])), math.sin(math.radians(n[0]))
            m = _mat_mul((1, 0, 0, 1, n[1], n[2]), _mat_mul((ca, sa, -sa, ca, 0, 0), (1, 0, 0, 1, -n[1], -n[2]))) if len(n) == 3 else (ca, sa, -sa, ca, 0, 0)
        elif fn == "matrix" and len(n) == 6:
            m = tuple(n)
        else:
            continue
        mat = _mat_mul(mat, m)
    return mat


def _apply(mat, x: float, y: float):
    a, b, c, d, e, f = mat
    return (a * x + c * y + e, b * x + d * y + f)


def _pts(d: str):
    nums = [float(v) for v in re.findall(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", d)]
    return [(nums[i], nums[i + 1]) for i in range(0, len(nums) - 1, 2)]


def check_png(png_path: Path, min_dpi: float = 300.0):
    errs = []
    if not png_path.exists():
        return [f"Missing PNG: {png_path}"], "missing"
    if png_path.stat().st_size < 5_000:
        errs.append(f"Suspiciously small PNG ({png_path.stat().st_size} B)")
    if Image is None:
        return errs + ["Pillow missing (pip install pillow)"], f"{png_path.stat().st_size // 1024} KB"
    with Image.open(png_path) as im:
        w, h = im.size
        dpi = im.info.get("dpi", (0, 0))
        dx, dy = (dpi[0], dpi[1]) if isinstance(dpi, tuple) else (float(dpi), float(dpi))
        info = f"{w}x{h}px @ {dx:.0f} DPI"
        if dx < min_dpi - 1.0 or dy < min_dpi - 1.0:
            errs.append(f"DPI below {min_dpi:.0f}: {dpi}")
        px = im.convert("RGB").load()
        clipped = sum(1 for x in range(w) for y in (0, 1, h - 2, h - 1) if min(px[x, y]) < 250) + \
                  sum(1 for y in range(2, h - 2) for x in (0, 1, w - 2, w - 1) if min(px[x, y]) < 250)
        if clipped:
            errs.append(f"Edge clipping ({clipped} non-white 2px border pixels)")
    return errs, info


def _seg_hits_rect(p1, p2, rx0: float, ry0: float, rx1: float, ry1: float) -> bool:
    x1, y1 = p1; x2, y2 = p2
    if max(x1, x2) < rx0 or min(x1, x2) > rx1 or max(y1, y2) < ry0 or min(y1, y2) > ry1:
        return False
    if (rx0 <= x1 <= rx1 and ry0 <= y1 <= ry1) or (rx0 <= x2 <= rx1 and ry0 <= y2 <= ry1):
        return True
    dx, dy = x2 - x1, y2 - y1
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, x1 - rx0), (dx, rx1 - x1), (-dy, y1 - ry0), (dy, ry1 - y1)):
        if abs(p) < 1e-9:
            if q < 0: return False
        else:
            r = q / p
            if p < 0:
                if r > t1: return False
                t0 = max(t0, r)
            else:
                if r < t0: return False
                t1 = min(t1, r)
    return t0 <= t1


def check_svg(svg_path: Path):
    if not svg_path.exists():
        return [f"Missing SVG: {svg_path}"], 0, 0
    svg_text = svg_path.read_text(encoding="utf-8")
    comments = {g: html.unescape(r).strip() for g, r in re.findall(
        r'<g\s+id="(text_\d+)">(?:\s*<g\s+id="patch_\d+">.*?</g>)?\s*<!--\s*(.*?)\s*-->', svg_text, re.DOTALL)}
    root = ET.fromstring(svg_text)
    vx, vy, vw, vh = [float(v) for v in root.attrib.get("viewBox", "0 0 0 0").split()[:4]]
    path_pts = {
        p.attrib["id"]: [_apply(_parse_tfm(p.attrib.get("transform")), px, py) for px, py in _pts(p.attrib.get("d", ""))]
        for defs in root.iter(f"{{{SVG_NS}}}defs") for p in defs.findall(f"{{{SVG_NS}}}path") if p.attrib.get("id")
    }
    boxes = []
    for elem in root.iter(f"{{{SVG_NS}}}g"):
        gid = elem.attrib.get("id", "")
        if not gid.startswith("text_"):
            continue
        has_halo = any(ch.tag.rsplit("}", 1)[-1] == "g" and ch.attrib.get("id", "").startswith("patch_") for ch in elem)
        pts = []
        def walk(node, pmat):
            cm = _mat_mul(pmat, _parse_tfm(node.attrib.get("transform")))
            for ch in node:
                tag = ch.tag.rsplit("}", 1)[-1]
                if tag == "g" and not ch.attrib.get("id", "").startswith("patch_"):
                    walk(ch, cm)
                elif tag == "use":
                    pid = (ch.attrib.get(f"{{{XLINK_NS}}}href") or ch.attrib.get("href", "")).lstrip("#")
                    um = _mat_mul(cm, _parse_tfm(ch.attrib.get("transform")))
                    ux, uy = float(ch.attrib.get("x", "0")), float(ch.attrib.get("y", "0"))
                    if ux or uy:
                        um = _mat_mul(um, (1, 0, 0, 1, ux, uy))
                    pts.extend(_apply(um, lx, ly) for lx, ly in path_pts.get(pid, []))
        walk(elem, (1, 0, 0, 1, 0, 0))
        if pts:
            boxes.append((comments.get(gid, gid), min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts), has_halo))

    wires = []
    for elem in root.iter(f"{{{SVG_NS}}}g"):
        gid = elem.attrib.get("id", "")
        if not (gid.startswith("line2d_") or gid.startswith("patch_")):
            continue
        for pel in elem.findall(f"{{{SVG_NS}}}path"):
            st, da = pel.attrib.get("style", "").lower(), pel.attrib.get("d", "")
            if "stroke:" not in st or "stroke: #ffffff" in st or "z" in da.lower():
                continue
            if gid.startswith("patch_") and "fill: none" not in st:
                continue
            wpts = _pts(da)
            if len(wpts) >= 2:
                length = sum(math.hypot(wpts[k + 1][0] - wpts[k][0], wpts[k + 1][1] - wpts[k][1]) for k in range(len(wpts) - 1))
                if length >= 16.0:
                    wires.append(wpts)

    errs, overlaps = [], 0
    for txt, x0, y0, x1, y1, _ in boxes:
        if x0 < vx - 1.0 or y0 < vy - 1.0 or x1 > vx + vw + 1.0 or y1 > vy + vh + 1.0:
            errs.append(f"Out of viewBox: '{txt}'")
    for i in range(len(boxes)):
        t1, ax0, ay0, ax1, ay1, _ = boxes[i]
        for j in range(i + 1, len(boxes)):
            t2, bx0, by0, bx1, by1, _ = boxes[j]
            ow, oh = min(ax1, bx1) - max(ax0, bx0), min(ay1, by1) - max(ay0, by0)
            if ow > 1.5 and oh > 1.5:
                overlaps += 1
                errs.append(f"Text overlap ({ow:.1f}x{oh:.1f} pt): '{t1}' <-> '{t2}'")
    for txt, x0, y0, x1, y1, has_halo in boxes:
        if has_halo or len(txt.strip("$ ")) <= 2:
            continue
        ix0, iy0, ix1, iy1 = x0 + 0.8, y0 + 0.8, x1 - 0.8, y1 - 0.8
        if ix1 <= ix0 or iy1 <= iy0:
            continue
        for wpts in wires:
            if any(_seg_hits_rect(wpts[k], wpts[k + 1], ix0, iy0, ix1, iy1) for k in range(len(wpts) - 1)):
                overlaps += 1
                errs.append(f"Wire crosses text: '{txt}'")
                break
    return errs, len(boxes), overlaps


def check_drawio(path: Path):
    if not path.exists():
        return [f"Missing draw.io file: {path}"], 0, 0
    try:
        root = ET.fromstring(path.read_text(encoding="utf-8"))
    except ET.ParseError as exc:
        return [f"Invalid XML: {exc}"], 0, 0
    cells = list(root.iter("mxCell"))
    ids, verts, edges, errs = set(), [], [], []
    for c in cells:
        cid = c.attrib.get("id", "")
        if not cid:
            errs.append("Empty mxCell id"); continue
        if cid in ids:
            errs.append(f"Duplicate id: {cid}")
        ids.add(cid)
        if c.attrib.get("vertex") == "1" and not c.attrib.get("style", "").startswith("text;"):
            g = c.find("mxGeometry")
            if g is not None:
                x, y, w, h = float(g.attrib.get("x", 0)), float(g.attrib.get("y", 0)), float(g.attrib.get("width", 0)), float(g.attrib.get("height", 0))
                verts.append((c.attrib.get("value", cid), x, y, x + w, y + h, c.attrib.get("parent", "1")))
        elif c.attrib.get("edge") == "1":
            edges.append((cid, c.attrib.get("source", ""), c.attrib.get("target", "")))
    for eid, s, t in edges:
        if s and s not in ids: errs.append(f"Edge {eid} missing source {s}")
        if t and t not in ids: errs.append(f"Edge {eid} missing target {t}")
    overlaps = 0
    for i in range(len(verts)):
        v1, ax0, ay0, ax1, ay1, p1 = verts[i]
        for j in range(i + 1, len(verts)):
            v2, bx0, by0, bx1, by1, p2 = verts[j]
            if p1 != p2: continue
            ow, oh = min(ax1, bx1) - max(ax0, bx0), min(ay1, by1) - max(ay0, by0)
            if ow > 2.0 and oh > 2.0:
                a_area, b_area = (ax1 - ax0) * (ay1 - ay0), (bx1 - bx0) * (by1 - by0)
                if (ow * oh) >= 0.85 * min(a_area, b_area) and max(a_area, b_area) > 1.5 * min(a_area, b_area):
                    continue
                overlaps += 1
                errs.append(f"Vertex overlap: '{v1}' <-> '{v2}'")
    return errs, len(verts), overlaps


def main() -> int:
    ap = argparse.ArgumentParser(description="Sanity checker for PNG/SVG/.drawio diagrams.")
    ap.add_argument("--path", required=True)
    ap.add_argument("--min-dpi", type=float, default=300.0)
    ap.add_argument("--png-only", action="store_true")
    args = ap.parse_args()
    target = Path(args.path)
    if target.is_file() and target.suffix == ".drawio":
        errs, nv, ov = check_drawio(target)
        print(f"[{'PASS' if not errs else 'FAIL'}] {target.name} | draw.io | vertices={nv} | overlaps={ov}")
        for e in errs: print(f"  [ERR] {e}")
        return 1 if errs else 0
    stems = sorted({p.with_suffix("") for p in target.iterdir() if p.suffix in ({".png"} if args.png_only else {".png", ".svg"})}) if target.is_dir() else [target.with_suffix("")]
    rc = 0
    for s in stems:
        pe, info = check_png(s.with_suffix(".png"), args.min_dpi)
        se, nl, ov = ([], 0, 0) if args.png_only else check_svg(s.with_suffix(".svg"))
        errs = pe + se
        print(f"[{'PASS' if not errs else 'FAIL'}] {s.name} | {info} | labels={nl} | overlaps={ov}")
        for e in errs: print(f"  [ERR] {e}"); rc = 1
    return rc


if __name__ == "__main__":
    sys.exit(main())
