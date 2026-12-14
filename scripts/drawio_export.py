"""Lean draw.io (.drawio / mxGraphModel) builder calibrated to paper-measured palettes."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path

from diagram_style import auto_text_color, set_theme


class DrawioDiagram:
    """Build editable `.drawio` diagrams for System/ML, Hardware Accelerator, and RTL."""

    def __init__(
        self,
        width: int = 900,
        height: int = 540,
        *,
        theme: str = "academic_clean",
        overrides: dict[str, str] | None = None,
        page_name: str = "Diagram",
        rounded: bool | None = None,
        jump_style: str | None = None,
    ) -> None:
        self.pal = set_theme(theme, overrides)
        self.rounded = (theme == "academic_clean") if rounded is None else rounded
        self.jump_style = ("arc" if theme in ("hw_arch", "rtl_mono") else None) if jump_style is None else jump_style
        self._next_id = 2
        self._mxfile = ET.Element("mxfile", host="app.diagrams.net")
        diag = ET.SubElement(self._mxfile, "diagram", name=page_name, id="page-1")
        model = ET.SubElement(diag, "mxGraphModel", dx=str(width), dy=str(height), grid="1", gridSize="10", background="#FFFFFF")
        self._root = ET.SubElement(model, "root")
        ET.SubElement(self._root, "mxCell", id="0")
        ET.SubElement(self._root, "mxCell", id="1", parent="0")

    def _id(self, p: str) -> str:
        cid = f"{p}{self._next_id}"
        self._next_id += 1
        return cid

    def add_group(self, x: float, y: float, w: float, h: float, label: str = "", *, title_pos: str = "top_outside") -> str:
        cid = self._id("g")
        lbl_css = ("verticalLabelPosition=top;verticalAlign=bottom;align=center;spacingBottom=4;"
                   if title_pos == "top_outside" else "verticalAlign=top;align=left;spacingLeft=8;spacingTop=5;")
        r_css = "rounded=0;" if not self.rounded else "rounded=1;absoluteArcSize=1;arcSize=3;"
        style = (f"{r_css}whiteSpace=wrap;html=1;{lbl_css}fillColor=none;"
                 f"strokeColor={self.pal['muted']};strokeWidth=0.65;dashed=1;dashPattern=4 2.5;"
                 f"fontColor={self.pal['stroke']};fontFamily=Arial;fontSize=10.5;fontStyle=1;shadow=0;")
        cell = ET.SubElement(self._root, "mxCell", id=cid, value=label, style=style, vertex="1", parent="1")
        ET.SubElement(cell, "mxGeometry", x=f"{x:g}", y=f"{y:g}", width=f"{w:g}", height=f"{h:g}", **{"as": "geometry"})
        return cid

    def add_box(self, x: float, y: float, w: float, h: float, text: str, *, role: str = "neutral",
                kind: str = "box", fillcolor: str | None = None, edgecolor: str | None = None,
                lw: float = 0.75, fontsize: float = 10.5, parent: str = "1") -> str:
        fc = fillcolor if fillcolor is not None else self.pal.get(role, self.pal["neutral"])
        sc = edgecolor if edgecolor is not None else self.pal["stroke"]
        fg = auto_text_color(fc)
        shape_css = {
            "box": "rounded=0;" if not self.rounded else "rounded=1;absoluteArcSize=1;arcSize=3;",
            "mux": "shape=trapezoid;perimeter=trapezoidPerimeter;fixedSize=1;size=14;direction=south;",
            "mux_left": "shape=trapezoid;perimeter=trapezoidPerimeter;fixedSize=1;size=14;direction=north;",
            "operator": "ellipse;aspect=fixed;",
            "diamond": "rhombus;rounded=0;",
        }[kind]
        style = (f"{shape_css}whiteSpace=wrap;html=1;fillColor={fc};strokeColor={sc};strokeWidth={lw:g};"
                 f"fontColor={fg};fontFamily=Arial;fontSize={fontsize:g};fontStyle=0;shadow=0;")
        cid = self._id("n")
        cell = ET.SubElement(self._root, "mxCell", id=cid, value=text, style=style, vertex="1", parent=parent)
        ET.SubElement(cell, "mxGeometry", x=f"{x:g}", y=f"{y:g}", width=f"{w:g}", height=f"{h:g}", **{"as": "geometry"})
        return cid

    def add_text(self, x: float, y: float, w: float, h: float, text: str, *, align: str = "center",
                 fontsize: float = 9.5, color: str | None = None) -> str:
        cid = self._id("t")
        style = (f"text;html=1;strokeColor=none;fillColor=none;align={align};verticalAlign=middle;"
                 f"whiteSpace=wrap;fontColor={color or self.pal['stroke']};fontFamily=Arial;fontSize={fontsize:g};")
        cell = ET.SubElement(self._root, "mxCell", id=cid, value=text, style=style, vertex="1", parent="1")
        ET.SubElement(cell, "mxGeometry", x=f"{x:g}", y=f"{y:g}", width=f"{w:g}", height=f"{h:g}", **{"as": "geometry"})
        return cid

    def add_edge(self, src_id: str | None = None, dst_id: str | None = None, label: str = "", *,
                 semantic: str = "primary", dashed: bool = False, both_ends: bool = False,
                 exit_pt: tuple[float, float] | None = None, entry_pt: tuple[float, float] | None = None,
                 src_pt: tuple[float, float] | None = None, dst_pt: tuple[float, float] | None = None,
                 waypoints: list[tuple[float, float]] | None = None) -> str:
        is_dash = dashed or (semantic == "control")
        sc = self.pal["accent"] if semantic in ("accent", "train") else (self.pal["muted"] if is_dash else self.pal["stroke"])
        dash_css = "dashed=1;dashPattern=4 2.5;" if is_dash else ""
        arr_css = "startArrow=classic;startFill=1;endArrow=classic;endFill=1;" if both_ends else "endArrow=classic;endFill=1;"
        port_css = (f"exitX={exit_pt[0]:g};exitY={exit_pt[1]:g};exitDx=0;exitDy=0;" if exit_pt else "") + \
                   (f"entryX={entry_pt[0]:g};entryY={entry_pt[1]:g};entryDx=0;entryDy=0;" if entry_pt else "")
        jump_css = f"jumpStyle={self.jump_style};jumpSize=6;" if self.jump_style else ""
        style = (f"edgeStyle=orthogonalEdgeStyle;rounded={1 if self.rounded else 0};html=1;{arr_css}{port_css}{dash_css}{jump_css}"
                 f"labelBackgroundColor=#FFFFFF;strokeColor={sc};strokeWidth=0.95;fontColor={sc};fontFamily=Arial;fontSize=9.5;")
        cid = self._id("e")
        attrs = {"id": cid, "value": label, "style": style, "edge": "1", "parent": "1"}
        if src_id: attrs["source"] = src_id
        if dst_id: attrs["target"] = dst_id
        cell = ET.SubElement(self._root, "mxCell", **attrs)
        geom = ET.SubElement(cell, "mxGeometry", relative="1", **{"as": "geometry"})
        if src_pt: ET.SubElement(geom, "mxPoint", x=f"{src_pt[0]:g}", y=f"{src_pt[1]:g}", **{"as": "sourcePoint"})
        if dst_pt: ET.SubElement(geom, "mxPoint", x=f"{dst_pt[0]:g}", y=f"{dst_pt[1]:g}", **{"as": "targetPoint"})
        if waypoints:
            arr = ET.SubElement(geom, "Array", **{"as": "points"})
            for px, py in waypoints:
                ET.SubElement(arr, "mxPoint", x=f"{px:g}", y=f"{py:g}")
        return cid

    def save(self, path: str | Path) -> Path:
        out = Path(path).with_suffix(".drawio")
        out.parent.mkdir(parents=True, exist_ok=True)
        ET.indent(self._mxfile, space="  ")
        out.write_text(ET.tostring(self._mxfile, encoding="unicode"), encoding="utf-8")
        return out
