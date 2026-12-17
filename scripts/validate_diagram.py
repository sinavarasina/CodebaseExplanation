#!/usr/bin/env python3
"""Deterministic geometry, monochrome, and notation validator for .svg and .drawio diagrams.

Checks:
1. Strict monochrome palette (#000000 / #FFFFFF only) in attributes, inline styles,
   <style> CSS rules, and Draw.io HTML labels; zero gradients, shadows, or UML Note boxes.
2. No overlapping boxes and >= 24px clearance between non-touching boxes.
3. No edge segments crossing through non-endpoint, non-enclosing box interiors.
4. No collinear same-direction overlapping edges and >= 16px parallel-edge separation.
5. No ASCII pseudo-math in labels (SVG <text>/<tspan>/<foreignObject>, Draw.io values).

Supports compressed and multi-page Draw.io files (each page validated independently),
CSS-class-styled SVG (Mermaid), full SVG affine transforms, and multi-subpath paths.
Outputs compact PASS/FAIL lines to minimize LLM context token consumption.
"""

from __future__ import annotations

import argparse
import base64
import html
import math
import re
import sys
import xml.etree.ElementTree as ET
import zlib
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple
from urllib.parse import unquote

CLEARANCE_BOX_PX = 24.0
CLEARANCE_EDGE_PX = 16.0

ALLOWED_COLORS = {
    "", "none", "transparent", "inherit", "initial", "unset", "currentcolor",
    "black", "white", "#000", "#000000", "#fff", "#ffffff",
    "rgb(0,0,0)", "rgb(255,255,255)",
    "rgba(0,0,0,1)", "rgba(255,255,255,1)", "rgba(0,0,0,0)", "rgba(255,255,255,0)",
}

COLOR_KEYS = {
    "fill", "stroke", "color", "fillcolor", "strokecolor", "fontcolor",
    "labelbackgroundcolor", "labelbordercolor", "gradientcolor", "background",
    "background-color", "swimlanefillcolor",
}

HTML_COLOR_RE = re.compile(
    r"(?:background-color|background|color)\s*[:=]\s*[\"']?\s*"
    r"(#[0-9a-fA-F]{3,8}|rgba?\([^)]*\)|[a-zA-Z]+)",
    re.IGNORECASE,
)
HTML_TAG_RE = re.compile(r"<[^>]+>")

ASCII_MATH_PATTERNS = [
    (re.compile(r"<[ \t]*="), "use ≤"),
    (re.compile(r">[ \t]*="), "use ≥"),
    (re.compile(r"!="), "use ≠"),
    (re.compile(r"\d+[ \t]*\^[ \t]*[A-Za-z0-9]+"), "use superscript, e.g. 2³²"),
    (re.compile(r"<<[ \t]*[A-Za-z][\w \t-]*>>"), "use «...»"),
]

Matrix = Tuple[float, float, float, float, float, float]
IDENTITY: Matrix = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)
Point = Tuple[float, float]


@dataclass(frozen=True)
class Box:
    node_id: str
    x1: float
    y1: float
    x2: float
    y2: float
    is_label: bool = False

    @property
    def width(self) -> float:
        return self.x2 - self.x1

    @property
    def height(self) -> float:
        return self.y2 - self.y1

    @property
    def area(self) -> float:
        return max(0.0, self.width) * max(0.0, self.height)

    def contains(self, other: "Box", tol: float = 1.0) -> bool:
        return (
            self.x1 - tol <= other.x1
            and self.y1 - tol <= other.y1
            and self.x2 + tol >= other.x2
            and self.y2 + tol >= other.y2
        )


@dataclass(frozen=True)
class Segment:
    edge_id: str
    x1: float
    y1: float
    x2: float
    y2: float
    source_id: Optional[str] = None
    target_id: Optional[str] = None


# --------------------------------------------------------------------------- colors


def normalize_color(value: str) -> str:
    norm = value.strip().lower().replace("!important", "")

    def _rgb_norm(m: "re.Match[str]") -> str:
        # RGB channel percentages scale to 0-255; an alpha percentage scales to 0-1.
        parts = re.findall(r"[0-9.]+%?", m.group(0))
        nums = []
        for idx, p in enumerate(parts):
            if p.endswith("%"):
                f = float(p[:-1]) / 100.0
                f = round(f * 255) if idx < 3 else f
                nums.append(str(int(f)) if f == int(f) else str(f))
            else:
                nums.append(p)
        if len(nums) == 3:
            return "rgb(" + ",".join(nums) + ")"
        if len(nums) == 4:
            return "rgba(" + ",".join(nums) + ")"
        return m.group(0)

    norm = re.sub(r"rgba?\([^)]*\)", _rgb_norm, norm)
    return re.sub(r"\s+", "", norm)


def is_monochrome_color(value: str) -> bool:
    return normalize_color(value) in ALLOWED_COLORS


def _split_light_dark(value: str) -> Optional[Tuple[str, str]]:
    """Split CSS `light-dark(<light>, <dark>)` at its top-level comma."""
    v = value.strip()
    if not v.lower().startswith("light-dark(") or not v.endswith(")"):
        return None
    inner, depth = v[len("light-dark("):-1], 0
    for idx, ch in enumerate(inner):
        depth += ch == "("
        depth -= ch == ")"
        if ch == "," and depth == 0:
            return inner[:idx].strip(), inner[idx + 1:].strip()
    return None


def color_violation(value: str, light_only: bool = False) -> bool:
    """True when `value` is not monochrome. `light-dark()` resolves to its light branch
    only when the SVG root forces `color-scheme: light`; otherwise both branches count."""
    pair = _split_light_dark(value)
    if pair is None:
        return not is_monochrome_color(value)
    branches = pair[:1] if light_only else pair
    return any(not is_monochrome_color(b) for b in branches)


def is_visible_paint(value: Optional[str]) -> bool:
    return value is not None and normalize_color(value) not in ("", "none", "transparent")


def parse_style_map(style_str: str) -> Dict[str, str]:
    out: Dict[str, str] = {}
    for item in style_str.split(";"):
        item = item.strip()
        if not item:
            continue
        if "=" in item:
            k, v = item.split("=", 1)
            out[k.strip().lower()] = v.strip()
        elif ":" in item:
            k, v = item.split(":", 1)
            out[k.strip().lower()] = v.strip()
    return out


def label_ascii_math(text: str) -> Optional[str]:
    """Return the first ASCII pseudo-math violation found in a diagram label."""
    for pattern, name in ASCII_MATH_PATTERNS:
        m = pattern.search(text)
        if m:
            return f"'{m.group(0)}' ({name})"
    return None


# --------------------------------------------------------------------------- geometry


def boxes_overlap_strict(a: Box, b: Box, eps: float = 1.0) -> bool:
    if a.contains(b) or b.contains(a):
        return False
    ox = min(a.x2, b.x2) - max(a.x1, b.x1)
    oy = min(a.y2, b.y2) - max(a.y1, b.y1)
    return ox > eps and oy > eps


def boxes_clearance_violation(
    a: Box, b: Box, min_gap: float = CLEARANCE_BOX_PX, eps: float = 1.0
) -> bool:
    """True when boxes neither overlap, enclose, nor touch, but sit closer than min_gap.
    Separation is the Euclidean distance between nearest sides/corners; exactly touching
    boxes (shared edge, e.g. memory grid cells) are exempt."""
    if a.contains(b) or b.contains(a):
        return False
    ox = min(a.x2, b.x2) - max(a.x1, b.x1)
    oy = min(a.y2, b.y2) - max(a.y1, b.y1)
    if ox > eps and oy > eps:
        return False  # real overlap is reported by boxes_overlap_strict
    gap = math.hypot(max(0.0, -ox), max(0.0, -oy))
    return eps < gap < min_gap


def segment_intersects_box_interior(seg: Segment, box: Box, inset: float = 2.0) -> bool:
    bx1, by1, bx2, by2 = box.x1 + inset, box.y1 + inset, box.x2 - inset, box.y2 - inset
    if bx1 >= bx2 or by1 >= by2:
        return False
    dx = seg.x2 - seg.x1
    dy = seg.y2 - seg.y1
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, seg.x1 - bx1), (dx, bx2 - seg.x1), (-dy, seg.y1 - by1), (dy, by2 - seg.y1)):
        if abs(p) < 1e-9:
            if q < 0:
                return False
        else:
            r = q / p
            if p < 0:
                if r > t1:
                    return False
                t0 = max(t0, r)
            else:
                if r < t0:
                    return False
                t1 = min(t1, r)
    return t1 - t0 > 1e-4


def _axis_overlap(a1: float, a2: float, b1: float, b2: float) -> float:
    return min(max(a1, a2), max(b1, b2)) - max(min(a1, a2), min(b1, b2))


def same_direction_collinear_overlap(
    a: Segment, b: Segment, pos_tol: float = 1.5, min_overlap: float = 3.0
) -> bool:
    a_h = abs(a.y1 - a.y2) <= pos_tol and abs(a.x2 - a.x1) > min_overlap
    b_h = abs(b.y1 - b.y2) <= pos_tol and abs(b.x2 - b.x1) > min_overlap
    if a_h and b_h and abs(a.y1 - b.y1) <= pos_tol:
        if (a.x2 - a.x1) * (b.x2 - b.x1) > 0 and _axis_overlap(a.x1, a.x2, b.x1, b.x2) >= min_overlap:
            return True
    a_v = abs(a.x1 - a.x2) <= pos_tol and abs(a.y2 - a.y1) > min_overlap
    b_v = abs(b.x1 - b.x2) <= pos_tol and abs(b.y2 - b.y1) > min_overlap
    if a_v and b_v and abs(a.x1 - b.x1) <= pos_tol:
        if (a.y2 - a.y1) * (b.y2 - b.y1) > 0 and _axis_overlap(a.y1, a.y2, b.y1, b.y2) >= min_overlap:
            return True
    return False


def parallel_edges_too_close(
    a: Segment, b: Segment, min_sep: float = CLEARANCE_EDGE_PX,
    pos_tol: float = 1.5, min_overlap: float = 3.0,
) -> bool:
    """True when two same-orientation edges with overlapping spans run closer than min_sep
    (distinct from the exact-collinear case, which is reported separately)."""
    a_h = abs(a.y1 - a.y2) <= pos_tol and abs(a.x2 - a.x1) > min_overlap
    b_h = abs(b.y1 - b.y2) <= pos_tol and abs(b.x2 - b.x1) > min_overlap
    if a_h and b_h and pos_tol < abs(a.y1 - b.y1) < min_sep:
        if _axis_overlap(a.x1, a.x2, b.x1, b.x2) >= min_overlap:
            return True
    a_v = abs(a.x1 - a.x2) <= pos_tol and abs(a.y2 - a.y1) > min_overlap
    b_v = abs(b.x1 - b.x2) <= pos_tol and abs(b.y2 - b.y1) > min_overlap
    if a_v and b_v and pos_tol < abs(a.x1 - b.x1) < min_sep:
        if _axis_overlap(a.y1, a.y2, b.y1, b.y2) >= min_overlap:
            return True
    return False


def _segments_from_points(
    pts: Sequence[Point], edge_id: str, src: Optional[str] = None, tgt: Optional[str] = None,
    min_len: float = 1.0,
) -> List[Segment]:
    out = []
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        if math.hypot(x2 - x1, y2 - y1) > min_len:
            out.append(Segment(edge_id, x1, y1, x2, y2, src, tgt))
    return out


# --------------------------------------------------------------------------- draw.io


def load_drawio_models(path: Path) -> Tuple[List[Tuple[str, ET.Element]], List[str]]:
    """Return (page_name, mxGraphModel) pairs, inflating compressed <diagram> payloads."""
    issues: List[str] = []
    root = ET.parse(path).getroot()
    if root.tag == "mxGraphModel":
        return [("page-1", root)], issues

    models: List[Tuple[str, ET.Element]] = []
    diagrams = list(root.iter("diagram"))
    for idx, diag in enumerate(diagrams, start=1):
        name = diag.attrib.get("name") or f"page-{idx}"
        model = diag.find("mxGraphModel")
        if model is None:
            payload = (diag.text or "").strip()
            if not payload:
                issues.append(f"EMPTY_DIAGRAM page={name}")
                continue
            try:
                raw = zlib.decompress(base64.b64decode(payload), -15)
                model = ET.fromstring(unquote(raw.decode("utf-8")))
            except (ValueError, zlib.error, ET.ParseError) as exc:
                issues.append(f"UNREADABLE_DIAGRAM page={name} ({type(exc).__name__})")
                continue
        models.append((name, model))

    if not diagrams:
        model = root.find(".//mxGraphModel")
        if model is not None:
            models.append(("page-1", model))
    return models, issues


def _drawio_label_text(value: str, is_html: bool) -> str:
    if not is_html:
        return value
    return html.unescape(HTML_TAG_RE.sub(" ", value))


def parse_drawio_model(model: ET.Element, page_tag: str) -> Tuple[List[Box], List[Segment], List[str]]:
    issues: List[str] = []
    cells: Dict[str, ET.Element] = {}
    for cell in model.iter("mxCell"):
        cid = cell.attrib.get("id")
        if cid:
            cells[cid] = cell

    if not [c for c in cells if c not in ("0", "1")]:
        issues.append(f"EMPTY_DIAGRAM{page_tag} (zero cells)")
        return [], [], issues

    origin_cache: Dict[str, Point] = {}

    def get_origin(cid: Optional[str], depth: int = 0) -> Point:
        """Absolute top-left of cell `cid` (container origin for its children)."""
        if not cid or cid not in cells or depth > 64:
            return (0.0, 0.0)
        if cid in origin_cache:
            return origin_cache[cid]
        cell = cells[cid]
        px, py = get_origin(cell.attrib.get("parent"), depth + 1)
        geom = cell.find("mxGeometry")
        if geom is not None and geom.attrib.get("relative") != "1" and cell.attrib.get("edge") != "1":
            px += float(geom.attrib.get("x", "0"))
            py += float(geom.attrib.get("y", "0"))
        origin_cache[cid] = (px, py)
        return px, py

    boxes: List[Box] = []
    abs_boxes: Dict[str, Box] = {}
    styles: Dict[str, Dict[str, str]] = {}

    for cid, cell in cells.items():
        if cid in ("0", "1"):
            continue
        raw_style = cell.attrib.get("style", "")
        style = parse_style_map(raw_style)
        styles[cid] = style
        for k, v in style.items():
            if k in COLOR_KEYS and not is_monochrome_color(v):
                issues.append(f"NON_MONOCHROME{page_tag} cell={cid} {k}={v}")
            if k == "shadow" and v == "1":
                issues.append(f"FORBIDDEN_SHADOW{page_tag} cell={cid}")
        if style.get("shape") == "note":
            issues.append(f"FORBIDDEN_NOTE_BOX{page_tag} cell={cid}")

        value = cell.attrib.get("value", "")
        if value:
            is_html = style.get("html") == "1"
            if is_html:
                for m in HTML_COLOR_RE.finditer(value):
                    if not is_monochrome_color(m.group(1)):
                        issues.append(f"NON_MONOCHROME{page_tag} cell={cid} label-html {m.group(0)}")
            violation = label_ascii_math(_drawio_label_text(value, is_html))
            if violation:
                issues.append(f"ASCII_MATH{page_tag} cell={cid} {violation}")

        geom = cell.find("mxGeometry")
        if geom is None or cell.attrib.get("vertex") != "1" or geom.attrib.get("relative") == "1":
            continue
        w = float(geom.attrib.get("width", "0"))
        h = float(geom.attrib.get("height", "0"))
        if w <= 0 or h <= 0:
            continue
        x, y = get_origin(cid)
        first_token = raw_style.split(";", 1)[0].strip().lower()
        is_label = first_token in ("text", "edgelabel") or (
            normalize_color(style.get("strokecolor", "")) == "none"
            and normalize_color(style.get("fillcolor", "none")) in ("none", "")
        )
        box = Box(cid, x, y, x + w, y + h, is_label)
        abs_boxes[cid] = box
        boxes.append(box)

    segments: List[Segment] = []

    def endpoint(box_id: Optional[str], style: Dict[str, str], prefix: str) -> Optional[Point]:
        if not box_id or box_id not in abs_boxes:
            return None
        b = abs_boxes[box_id]
        try:
            fx = float(style[f"{prefix}x"])
            fy = float(style[f"{prefix}y"])
            return (b.x1 + fx * b.width, b.y1 + fy * b.height)
        except (KeyError, ValueError):
            return ((b.x1 + b.x2) / 2.0, (b.y1 + b.y2) / 2.0)

    for cid, cell in cells.items():
        if cell.attrib.get("edge") != "1":
            continue
        geom = cell.find("mxGeometry")
        if geom is None:
            continue
        style = styles.get(cid, {})
        src, tgt = cell.attrib.get("source"), cell.attrib.get("target")
        ox, oy = get_origin(cell.attrib.get("parent"))
        pts: List[Point] = []

        src_pt = geom.find("mxPoint[@as='sourcePoint']")
        start = endpoint(src, style, "exit")
        if start is not None:
            pts.append(start)
        elif src_pt is not None and "x" in src_pt.attrib and "y" in src_pt.attrib:
            pts.append((ox + float(src_pt.attrib["x"]), oy + float(src_pt.attrib["y"])))

        arr = geom.find("Array[@as='points']")
        if arr is not None:
            for pt in arr.findall("mxPoint"):
                pts.append((ox + float(pt.attrib.get("x", "0")), oy + float(pt.attrib.get("y", "0"))))

        tgt_pt = geom.find("mxPoint[@as='targetPoint']")
        end = endpoint(tgt, style, "entry")
        if end is not None:
            pts.append(end)
        elif tgt_pt is not None and "x" in tgt_pt.attrib and "y" in tgt_pt.attrib:
            pts.append((ox + float(tgt_pt.attrib["x"]), oy + float(tgt_pt.attrib["y"])))

        segments.extend(_segments_from_points(pts, cid, src, tgt))

    return boxes, segments, issues


def parse_drawio(path: Path) -> Tuple[List[Tuple[List[Box], List[Segment]]], List[str]]:
    models, issues = load_drawio_models(path)
    if not models and not issues:
        issues.append("EMPTY_DIAGRAM (no <diagram> or <mxGraphModel> found)")
    pages = []
    for name, model in models:
        page_tag = f" page={name}" if len(models) > 1 else ""
        boxes, segments, page_issues = parse_drawio_model(model, page_tag)
        issues.extend(page_issues)
        pages.append((boxes, segments))
    return pages, issues


# --------------------------------------------------------------------------- SVG


def _mat_mul(m: Matrix, n: Matrix) -> Matrix:
    a1, b1, c1, d1, e1, f1 = m
    a2, b2, c2, d2, e2, f2 = n
    return (
        a1 * a2 + c1 * b2, b1 * a2 + d1 * b2,
        a1 * c2 + c1 * d2, b1 * c2 + d1 * d2,
        a1 * e2 + c1 * f2 + e1, b1 * e2 + d1 * f2 + f1,
    )


def _apply(m: Matrix, x: float, y: float) -> Point:
    a, b, c, d, e, f = m
    return (a * x + c * y + e, b * x + d * y + f)


def parse_svg_transform(transform: str) -> Matrix:
    m = IDENTITY
    for name, args in re.findall(r"(\w+)\s*\(([^)]*)\)", transform or ""):
        v = [float(t) for t in re.findall(r"[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?", args)]
        name = name.lower()
        if name == "translate" and v:
            t: Matrix = (1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0.0)
        elif name == "scale" and v:
            t = (v[0], 0, 0, v[1] if len(v) > 1 else v[0], 0, 0)
        elif name == "rotate" and v:
            r = math.radians(v[0])
            t = (math.cos(r), math.sin(r), -math.sin(r), math.cos(r), 0, 0)
            if len(v) == 3:
                t = _mat_mul(_mat_mul((1, 0, 0, 1, v[1], v[2]), t), (1, 0, 0, 1, -v[1], -v[2]))
        elif name == "matrix" and len(v) == 6:
            t = (v[0], v[1], v[2], v[3], v[4], v[5])
        elif name == "skewx" and v:
            t = (1, 0, math.tan(math.radians(v[0])), 1, 0, 0)
        elif name == "skewy" and v:
            t = (1, math.tan(math.radians(v[0])), 0, 1, 0, 0)
        else:
            continue
        m = _mat_mul(m, t)
    return m


_PATH_ARITY = {"m": 2, "l": 2, "h": 1, "v": 1, "c": 6, "s": 4, "q": 4, "t": 2, "a": 7, "z": 0}


def parse_svg_path_points(d: str) -> Tuple[List[List[Point]], int]:
    """Split a path into straight polylines (raw coordinates). Curves break polylines
    and are counted as skipped; the current point still advances to their end point."""
    tokens = re.findall(r"[MmLlHhVvZzCcQqSsAaTt]|[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?", d or "")
    polylines: List[List[Point]] = []
    current: List[Point] = []
    skipped = 0
    cx = cy = sx = sy = 0.0
    cmd = ""
    i = 0

    def flush() -> None:
        nonlocal current
        if len(current) > 1:
            polylines.append(current)
        current = []

    while i < len(tokens):
        tok = tokens[i]
        if tok.isalpha():
            cmd = tok
            i += 1
            if cmd in "Zz":
                if current:
                    current.append((sx, sy))
                cx, cy = sx, sy
                flush()
                continue
            if cmd.lower() in "cqsta":
                skipped += 1
        if not cmd:
            i += 1
            continue
        arity = _PATH_ARITY[cmd.lower()]
        if i + arity > len(tokens) or any(tokens[j].isalpha() for j in range(i, i + arity)):
            i += 1
            continue
        vals = [float(tokens[j]) for j in range(i, i + arity)]
        i += arity
        rel = cmd.islower()
        lc = cmd.lower()
        if lc == "m":
            flush()
            cx, cy = (cx + vals[0], cy + vals[1]) if rel else (vals[0], vals[1])
            sx, sy = cx, cy
            current = [(cx, cy)]
            cmd = "l" if rel else "L"
        elif lc == "l":
            cx, cy = (cx + vals[0], cy + vals[1]) if rel else (vals[0], vals[1])
            current.append((cx, cy))
        elif lc == "h":
            cx = cx + vals[0] if rel else vals[0]
            current.append((cx, cy))
        elif lc == "v":
            cy = cy + vals[0] if rel else vals[0]
            current.append((cx, cy))
        else:  # curve: advance current point, break polyline
            flush()
            ex, ey = vals[-2], vals[-1]
            cx, cy = (cx + ex, cy + ey) if rel else (ex, ey)
            current = [(cx, cy)]
    flush()
    return polylines, skipped


Compound = Tuple[Optional[str], Set[str], Optional[str]]
CssRule = Tuple[List[Compound], Dict[str, str]]


def _parse_compound(text: str) -> Optional[Compound]:
    if not text:
        return None
    tag_m = re.match(r"^([a-zA-Z][\w-]*|\*)", text)
    tag = tag_m.group(1).lower() if tag_m and tag_m.group(1) != "*" else None
    ids = re.findall(r"#([\w-]+)", text)
    classes = set(re.findall(r"\.([\w-]+)", text))
    return (tag, classes, ids[0] if ids else None)


def parse_css(root: ET.Element, issues: List[str], light_only: bool = False) -> List[CssRule]:
    """Parse <style> blocks into simple descendant-selector rules; report non-monochrome colors."""
    rules: List[CssRule] = []
    for elem in root.iter():
        if _strip_ns(elem.tag) != "style" or not (elem.text or "").strip():
            continue
        css = re.sub(r"/\*.*?\*/", "", elem.text, flags=re.S)
        for sel_text, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
            props: Dict[str, str] = {}
            for decl in body.split(";"):
                if ":" not in decl:
                    continue
                prop, val = decl.split(":", 1)
                prop, val = prop.strip().lower(), val.strip()
                props[prop] = val
                if prop in COLOR_KEYS and color_violation(val, light_only):
                    issues.append(f"NON_MONOCHROME css selector={sel_text.strip()[:40]} {prop}={val}")
            for selector in sel_text.split(","):
                selector = selector.strip()
                if not selector or selector.startswith("@") or ":" in selector or "[" in selector:
                    continue
                parts = [p for p in re.split(r"[\s>+~]+", selector) if p]
                chain = [c for c in (_parse_compound(p) for p in parts) if c is not None]
                if chain:
                    rules.append((chain, props))
    return rules


def _compound_matches(comp: Compound, info: Compound) -> bool:
    tag, classes, eid = comp
    etag, eclasses, eeid = info
    return (tag is None or tag == etag) and classes <= eclasses and (eid is None or eid == eeid)


def _selector_matches(chain: List[Compound], info: Compound, ancestors: List[Compound]) -> bool:
    if not _compound_matches(chain[-1], info):
        return False
    idx = len(ancestors) - 1
    for comp in reversed(chain[:-1]):
        while idx >= 0 and not _compound_matches(comp, ancestors[idx]):
            idx -= 1
        if idx < 0:
            return False
        idx -= 1
    return True


def _strip_ns(tag: str) -> str:
    return tag.split("}", 1)[-1].lower() if isinstance(tag, str) else ""


def _floats(text: str) -> List[float]:
    return [float(v) for v in re.findall(r"[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?", text or "")]


def parse_svg(path: Path) -> Tuple[List[Box], List[Segment], List[str]]:
    issues: List[str] = []
    root = ET.parse(path).getroot()
    root_style = parse_style_map(root.attrib.get("style", ""))
    light_only = normalize_color(root_style.get("color-scheme", "")) == "light"

    def bad(value: str) -> bool:
        return color_violation(value, light_only)

    rules = parse_css(root, issues, light_only)

    boxes: List[Box] = []
    segments: List[Segment] = []
    skipped_curves = 0
    counter = [0]

    def bbox(m: Matrix, pts: Iterable[Point]) -> Tuple[float, float, float, float]:
        tp = [_apply(m, x, y) for x, y in pts]
        xs, ys = [p[0] for p in tp], [p[1] for p in tp]
        return min(xs), min(ys), max(xs), max(ys)

    def walk(elem: ET.Element, m: Matrix, inherited: Dict[str, str], ancestors: List[Compound]) -> None:
        nonlocal skipped_curves
        tag = _strip_ns(elem.tag)
        if tag in ("lineargradient", "radialgradient"):
            issues.append(f"FORBIDDEN_GRADIENT tag={tag}")
            return
        if tag in ("defs", "marker", "filter", "style", "title", "desc", "metadata", "clippath", "mask", "symbol"):
            return

        counter[0] += 1
        eid = elem.attrib.get("id") or f"{tag}_{counter[0]}"
        info: Compound = (tag, set(elem.attrib.get("class", "").split()), elem.attrib.get("id"))

        # Effective paint: inherited < presentation attribute < CSS rule < inline style
        props = dict(inherited)
        for attr in ("fill", "stroke", "color"):
            val = elem.attrib.get(attr)
            if val is not None:
                props[attr] = val
                if bad(val):
                    issues.append(f"NON_MONOCHROME elem={eid} {attr}={val}")
        for chain, rprops in rules:
            if _selector_matches(chain, info, ancestors):
                props.update({k: v for k, v in rprops.items() if k in ("fill", "stroke")})
        style_map = parse_style_map(elem.attrib.get("style", ""))
        for k, v in style_map.items():
            if k in ("fill", "stroke"):
                props[k] = v
            if k in COLOR_KEYS and bad(v):
                issues.append(f"NON_MONOCHROME elem={eid} style.{k}={v}")

        mm = _mat_mul(m, parse_svg_transform(elem.attrib.get("transform", "")))
        stroked = is_visible_paint(props.get("stroke"))
        filled = is_visible_paint(props.get("fill", "black"))

        try:
            if tag == "rect" and stroked:
                w, h = float(elem.attrib.get("width", "0")), float(elem.attrib.get("height", "0"))
                x, y = float(elem.attrib.get("x", "0")), float(elem.attrib.get("y", "0"))
                if w > 8 and h > 8:
                    boxes.append(Box(eid, *bbox(mm, [(x, y), (x + w, y), (x, y + h), (x + w, y + h)])))
            elif tag in ("circle", "ellipse") and stroked:
                cx, cy = float(elem.attrib.get("cx", "0")), float(elem.attrib.get("cy", "0"))
                rx = float(elem.attrib.get("r", elem.attrib.get("rx", "0")))
                ry = float(elem.attrib.get("r", elem.attrib.get("ry", "0")))
                if rx >= 8 and ry >= 8:
                    boxes.append(Box(eid, *bbox(mm, [(cx - rx, cy - ry), (cx + rx, cy + ry)])))
            elif tag == "polygon" and stroked:
                c = _floats(elem.attrib.get("points", ""))
                pts = list(zip(c[0::2], c[1::2]))
                if len(pts) >= 4:
                    x1, y1, x2, y2 = bbox(mm, pts)
                    if x2 - x1 > 12 and y2 - y1 > 12:
                        boxes.append(Box(eid, x1, y1, x2, y2))
            elif tag == "line" and stroked:
                p1 = _apply(mm, float(elem.attrib.get("x1", "0")), float(elem.attrib.get("y1", "0")))
                p2 = _apply(mm, float(elem.attrib.get("x2", "0")), float(elem.attrib.get("y2", "0")))
                segments.extend(_segments_from_points([p1, p2], eid, min_len=2.0))
            elif tag == "polyline" and stroked:
                c = _floats(elem.attrib.get("points", ""))
                pts = [_apply(mm, x, y) for x, y in zip(c[0::2], c[1::2])]
                segments.extend(_segments_from_points(pts, eid, min_len=2.0))
            elif tag == "path" and stroked and not filled:
                polylines, skipped = parse_svg_path_points(elem.attrib.get("d", ""))
                skipped_curves += skipped
                for poly in polylines:
                    pts = [_apply(mm, x, y) for x, y in poly]
                    segments.extend(_segments_from_points(pts, eid, min_len=2.0))
        except ValueError:
            pass

        if tag in ("text", "tspan"):
            for label in ((elem.text or "").strip(), (elem.tail or "").strip()):
                violation = label_ascii_math(label) if label else None
                if violation:
                    issues.append(f"ASCII_MATH elem={eid} {violation}")
        elif tag == "foreignobject":
            label = " ".join(t.strip() for t in elem.itertext() if t.strip())
            violation = label_ascii_math(label) if label else None
            if violation:
                issues.append(f"ASCII_MATH elem={eid} {violation}")
            for child in elem.iter():
                cstyle = parse_style_map(child.attrib.get("style", ""))
                for k, v in cstyle.items():
                    if k in COLOR_KEYS and bad(v):
                        issues.append(f"NON_MONOCHROME elem={eid} html-style.{k}={v}")
            return

        child_inherited = {k: props[k] for k in ("fill", "stroke") if k in props}
        for child in elem:
            walk(child, mm, child_inherited, ancestors + [info])

    walk(root, IDENTITY, {}, [])

    # Drop the full-canvas background rect if present
    if len(boxes) > 1:
        max_area = max(b.area for b in boxes)
        boxes = [b for b in boxes if not (b.area == max_area and all(b.contains(o) for o in boxes if o is not b))]

    if skipped_curves:
        issues.append(f"WARN: SKIPPED_CURVES {skipped_curves} (curve commands not geometrically verified; inspect visually)")
    if not boxes and not segments:
        issues.append("WARN: NO_GEOMETRY (no stroked boxes/edges recognized; geometry unverified, inspect visually)")
    if any(i.startswith("NON_MONOCHROME") and "light-dark(" in i for i in issues):
        issues.append("WARN: LIGHT_DARK_COLORS (re-export Draw.io SVG with --svg-theme light)")
    return boxes, segments, issues


# --------------------------------------------------------------------------- validation


def validate_geometry(boxes: Sequence[Box], segments: Sequence[Segment]) -> List[str]:
    issues: List[str] = []

    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i], boxes[j]
            if boxes_overlap_strict(a, b):
                issues.append(f"OVERLAP_BOX {a.node_id} <-> {b.node_id}")
            elif not (a.is_label or b.is_label) and boxes_clearance_violation(a, b):
                issues.append(f"CLEARANCE_BOX {a.node_id} <-> {b.node_id} (< {CLEARANCE_BOX_PX:.0f}px gap)")

    for seg in segments:
        for box in boxes:
            if box.node_id in (seg.source_id, seg.target_id):
                continue
            ep1_in = box.x1 - 2 <= seg.x1 <= box.x2 + 2 and box.y1 - 2 <= seg.y1 <= box.y2 + 2
            ep2_in = box.x1 - 2 <= seg.x2 <= box.x2 + 2 and box.y1 - 2 <= seg.y2 <= box.y2 + 2
            if ep1_in and ep2_in:
                continue  # container enclosing both endpoints
            if (ep1_in or ep2_in) and seg.source_id is None and seg.target_id is None:
                continue  # SVG edge terminating at the perimeter of an unlinked node
            if segment_intersects_box_interior(seg, box):
                issues.append(
                    f"EDGE_CROSSES_BOX edge={seg.edge_id} box={box.node_id} "
                    f"seg=({seg.x1:.0f},{seg.y1:.0f})->({seg.x2:.0f},{seg.y2:.0f})"
                )

    reported = set()
    for i in range(len(segments)):
        for j in range(i + 1, len(segments)):
            a, b = segments[i], segments[j]
            if a.edge_id == b.edge_id:
                continue
            pair = tuple(sorted((a.edge_id, b.edge_id)))
            if pair in reported:
                continue
            if same_direction_collinear_overlap(a, b):
                reported.add(pair)
                issues.append(f"OVERLAP_EDGE {pair[0]} <-> {pair[1]}")
            elif parallel_edges_too_close(a, b):
                reported.add(pair)
                issues.append(f"CLEARANCE_EDGE {pair[0]} <-> {pair[1]} (< {CLEARANCE_EDGE_PX:.0f}px separation)")
    return issues


def validate_file(path: Path) -> List[str]:
    ext = path.suffix.lower()
    try:
        if ext in (".drawio", ".xml"):
            pages, issues = parse_drawio(path)
            for boxes, segments in pages:
                issues.extend(validate_geometry(boxes, segments))
        elif ext == ".svg":
            boxes, segments, issues = parse_svg(path)
            issues.extend(validate_geometry(boxes, segments))
        else:
            return [f"UNSUPPORTED_FORMAT {path.name}"]
    except ET.ParseError as exc:
        return [f"XML_PARSE_ERROR {exc}"]
    return sorted(set(issues))


def _print_warnings(warnings: List[str]) -> None:
    for warn in warnings[:5]:
        print(f"  WARN: {warn.removeprefix('WARN: ')}")
    if len(warnings) > 5:
        print(f"  ... ({len(warnings) - 5} more warnings)")


def main(argv: Sequence[str]) -> int:
    parser = argparse.ArgumentParser(description="Validate .svg / .drawio diagrams for monochrome, geometry, and notation rules.")
    parser.add_argument("files", nargs="+", type=Path, help="Diagram files (.svg or .drawio)")
    args = parser.parse_args(argv)

    overall_rc = 0
    for fpath in args.files:
        if not fpath.exists():
            print(f"FAIL: {fpath} (FILE_NOT_FOUND)")
            overall_rc = 1
            continue
        issues: List[str] = []
        warnings: List[str] = []
        for raw in validate_file(fpath):
            (warnings if raw.startswith("WARN:") else issues).append(raw)
        if not issues:
            print(f"PASS: {fpath}")
        else:
            overall_rc = 1
            print(f"FAIL: {fpath} ({len(issues)} issues)")
            for issue in issues[:30]:
                print(f"  - {issue}")
            if len(issues) > 30:
                print(f"  - ... ({len(issues) - 30} more)")
        _print_warnings(warnings)
    return overall_rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
