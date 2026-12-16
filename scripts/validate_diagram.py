#!/usr/bin/env python3
"""Deterministic geometry and monochrome validator for .svg and .drawio diagrams.

Checks:
1. Strict monochrome palette (#000000 / #FFFFFF only; zero hue colors/gradients/shadows).
2. No overlapping sibling node bounding boxes.
3. No edge segments crossing through non-endpoint, non-enclosing node interiors.
4. No collinear same-direction overlapping segments between distinct edges.

Outputs ultra-compact PASS/FAIL lines to minimize LLM context token consumption.
"""

from __future__ import annotations

import argparse
import math
import re
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

ALLOWED_COLORS = {
    "",
    "none",
    "transparent",
    "inherit",
    "currentcolor",
    "black",
    "white",
    "#000",
    "#000000",
    "#fff",
    "#ffffff",
    "rgb(0,0,0)",
    "rgb(255,255,255)",
    "rgba(0,0,0,1)",
    "rgba(255,255,255,1)",
    "rgba(0,0,0,0)",
    "rgba(255,255,255,0)",
}

COLOR_KEYS = {
    "fill",
    "stroke",
    "color",
    "fillcolor",
    "strokecolor",
    "fontcolor",
    "labelbackgroundcolor",
    "labelbordercolor",
    "gradientcolor",
    "background",
}


@dataclass(frozen=True)
class Box:
    node_id: str
    x1: float
    y1: float
    x2: float
    y2: float
    parent_id: Optional[str] = None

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


def normalize_color(value: str) -> str:
    norm = value.strip().lower().replace("!important", "")
    # Normalize modern space-separated rgb()/rgba() syntax to comma form before
    # the generic whitespace strip would fuse the numbers together; percentage
    # components (e.g. alpha 100%) are converted to their 0-1 decimal form.
    def _rgb_norm(m: "re.Match[str]") -> str:
        parts = re.findall(r"[0-9.]+%?", m.group(0))
        nums = []
        for p in parts:
            if p.endswith("%"):
                f = float(p[:-1]) / 100.0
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
    norm = normalize_color(value)
    if norm in ALLOWED_COLORS:
        return True
    if norm.startswith("url("):
        return False
    return False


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


def boxes_overlap_strict(a: Box, b: Box, eps: float = 1.0) -> bool:
    if a.contains(b) or b.contains(a):
        return False
    ox = min(a.x2, b.x2) - max(a.x1, b.x1)
    oy = min(a.y2, b.y2) - max(a.y1, b.y1)
    return ox > eps and oy > eps


def boxes_clearance_violation(a: Box, b: Box, min_gap: float = 24.0, eps: float = 1.0) -> bool:
    """True when sibling boxes neither overlap, enclose, nor touch, but sit closer
    than min_gap. Separation is the Euclidean distance between the nearest box
    corners/sides; exactly touching boxes (shared edge, e.g. memory grid cells) are exempt."""
    if a.contains(b) or b.contains(a):
        return False
    ox = min(a.x2, b.x2) - max(a.x1, b.x1)
    oy = min(a.y2, b.y2) - max(a.y1, b.y1)
    if ox > eps and oy > eps:
        return False  # actual overlap is reported by boxes_overlap_strict
    gap_x = max(0.0, -ox)
    gap_y = max(0.0, -oy)
    gap = math.hypot(gap_x, gap_y)
    return eps < gap < min_gap


ASCII_MATH_PATTERNS = [
    (re.compile(r"<[ \t]*="), "ASCII '<='"),
    (re.compile(r">[ \t]*="), "ASCII '>='"),
    (re.compile(r"\d+[ \t]*\^[ \t]*[A-Za-z0-9]+"), "ASCII caret exponent"),
]


def label_ascii_math(text: str) -> Optional[str]:
    """Return the first ASCII pseudo-math violation found in a diagram label."""
    for pattern, name in ASCII_MATH_PATTERNS:
        m = pattern.search(text)
        if m:
            return f"{name} '{m.group(0)}'"
    return None


def segment_intersects_box_interior(seg: Segment, box: Box, inset: float = 2.0) -> bool:
    bx1 = box.x1 + inset
    by1 = box.y1 + inset
    bx2 = box.x2 - inset
    by2 = box.y2 - inset
    if bx1 >= bx2 or by1 >= by2:
        return False

    dx = seg.x2 - seg.x1
    dy = seg.y2 - seg.y1
    t0, t1 = 0.0, 1.0
    checks = [
        (-dx, seg.x1 - bx1),
        (dx, bx2 - seg.x1),
        (-dy, seg.y1 - by1),
        (dy, by2 - seg.y1),
    ]
    for p, q in checks:
        if abs(p) < 1e-9:
            if q < 0:
                return False
        else:
            r = q / p
            if p < 0:
                if r > t1:
                    return False
                if r > t0:
                    t0 = r
            else:
                if r < t0:
                    return False
                if r < t1:
                    t1 = r
    return t1 - t0 > 1e-4


def same_direction_collinear_overlap(
    a: Segment, b: Segment, pos_tol: float = 1.5, min_overlap: float = 3.0
) -> bool:
    # Check horizontal segments
    a_horiz = abs(a.y1 - a.y2) <= pos_tol and abs(a.x2 - a.x1) > min_overlap
    b_horiz = abs(b.y1 - b.y2) <= pos_tol and abs(b.x2 - b.x1) > min_overlap
    if a_horiz and b_horiz and abs(a.y1 - b.y1) <= pos_tol:
        same_dir = (a.x2 - a.x1) * (b.x2 - b.x1) > 0
        if same_dir:
            ov = min(max(a.x1, a.x2), max(b.x1, b.x2)) - max(min(a.x1, a.x2), min(b.x1, b.x2))
            if ov >= min_overlap:
                return True

    # Check vertical segments
    a_vert = abs(a.x1 - a.x2) <= pos_tol and abs(a.y2 - a.y1) > min_overlap
    b_vert = abs(b.x1 - b.x2) <= pos_tol and abs(b.y2 - b.y1) > min_overlap
    if a_vert and b_vert and abs(a.x1 - b.x1) <= pos_tol:
        same_dir = (a.y2 - a.y1) * (b.y2 - b.y1) > 0
        if same_dir:
            ov = min(max(a.y1, a.y2), max(b.y1, b.y2)) - max(min(a.y1, a.y2), min(b.y1, b.y2))
            if ov >= min_overlap:
                return True

    return False


def parse_drawio(path: Path) -> Tuple[List[Box], List[Segment], List[str]]:
    issues: List[str] = []
    tree = ET.parse(path)
    root = tree.getroot()

    cells: Dict[str, ET.Element] = {}
    for cell in root.iter("mxCell"):
        cid = cell.attrib.get("id")
        if cid:
            cells[cid] = cell

    # Compute absolute coordinates by walking parent chain
    abs_boxes: Dict[str, Box] = {}

    def get_origin(cid: Optional[str]) -> Tuple[float, float]:
        if not cid or cid in ("0", "1") or cid not in cells:
            return (0.0, 0.0)
        if cid in abs_boxes:
            return (abs_boxes[cid].x1, abs_boxes[cid].y1)
        cell = cells[cid]
        geom = cell.find("mxGeometry")
        px, py = get_origin(cell.attrib.get("parent"))
        if geom is not None and geom.attrib.get("relative") != "1":
            x = float(geom.attrib.get("x", "0"))
            y = float(geom.attrib.get("y", "0"))
            return (px + x, py + y)
        return (px, py)

    boxes: List[Box] = []
    segments: List[Segment] = []

    for cid, cell in cells.items():
        if cid in ("0", "1"):
            continue
        style = parse_style_map(cell.attrib.get("style", ""))
        for k, v in style.items():
            if k in COLOR_KEYS and not is_monochrome_color(v):
                issues.append(f"NON_MONOCHROME cell={cid} {k}={v}")
            if k == "shadow" and v == "1":
                issues.append(f"FORBIDDEN_SHADOW cell={cid}")
        if re.search(r"(^|;)shape=note(;|$)", cell.attrib.get("style", "")):
            issues.append(f"FORBIDDEN_NOTE_BOX cell={cid}")
        value = cell.attrib.get("value", "")
        if value:
            violation = label_ascii_math(value)
            if violation:
                issues.append(f"ASCII_MATH cell={cid} {violation}")

        geom = cell.find("mxGeometry")
        if geom is None:
            continue

        if cell.attrib.get("vertex") == "1" and geom.attrib.get("relative") != "1":
            px, py = get_origin(cell.attrib.get("parent"))
            x = px + float(geom.attrib.get("x", "0"))
            y = py + float(geom.attrib.get("y", "0"))
            w = float(geom.attrib.get("width", "0"))
            h = float(geom.attrib.get("height", "0"))
            if w > 0 and h > 0:
                b = Box(cid, x, y, x + w, y + h, cell.attrib.get("parent"))
                abs_boxes[cid] = b
                boxes.append(b)

    for cid, cell in cells.items():
        if cell.attrib.get("edge") != "1":
            continue
        geom = cell.find("mxGeometry")
        if geom is None:
            continue
        src = cell.attrib.get("source")
        tgt = cell.attrib.get("target")
        pts: List[Tuple[float, float]] = []

        src_pt = geom.find("mxPoint[@as='sourcePoint']")
        if src_pt is not None and "x" in src_pt.attrib and "y" in src_pt.attrib:
            pts.append((float(src_pt.attrib["x"]), float(src_pt.attrib["y"])))
        elif src and src in abs_boxes:
            sb = abs_boxes[src]
            pts.append(((sb.x1 + sb.x2) / 2.0, (sb.y1 + sb.y2) / 2.0))

        arr = geom.find("Array[@as='points']")
        if arr is not None:
            for pt in arr.findall("mxPoint"):
                if "x" in pt.attrib and "y" in pt.attrib:
                    pts.append((float(pt.attrib["x"]), float(pt.attrib["y"])))

        tgt_pt = geom.find("mxPoint[@as='targetPoint']")
        if tgt_pt is not None and "x" in tgt_pt.attrib and "y" in tgt_pt.attrib:
            pts.append((float(tgt_pt.attrib["x"]), float(tgt_pt.attrib["y"])))
        elif tgt and tgt in abs_boxes:
            tb = abs_boxes[tgt]
            pts.append(((tb.x1 + tb.x2) / 2.0, (tb.y1 + tb.y2) / 2.0))

        for i in range(len(pts) - 1):
            x1, y1 = pts[i]
            x2, y2 = pts[i + 1]
            if math.hypot(x2 - x1, y2 - y1) > 1.0:
                segments.append(Segment(cid, x1, y1, x2, y2, src, tgt))

    return boxes, segments, issues


def parse_svg_transform(transform: str) -> Tuple[float, float]:
    tx, ty = 0.0, 0.0
    for m in re.finditer(r"translate\(\s*([+-]?[0-9.eE+-]+)(?:[\s,]+([+-]?[0-9.eE+-]+))?\s*\)", transform):
        tx += float(m.group(1))
        if m.group(2) is not None:
            ty += float(m.group(2))
    return tx, ty


def parse_svg_path_points(d: str, tx: float, ty: float) -> Tuple[List[Tuple[float, float]], int]:
    tokens = re.findall(r"[MmLlHhVvZzCcQqSsAaTt]|[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?", d)
    pts: List[Tuple[float, float]] = []
    skipped = 0
    idx = 0
    cmd = ""
    cx, cy = 0.0, 0.0
    while idx < len(tokens):
        tok = tokens[idx]
        if re.match(r"^[MmLlHhVvZzCcQqSsAaTt]$", tok):
            if re.match(r"^[CcQqSsAaTt]$", tok):
                skipped += 1
            cmd = tok
            idx += 1
            if cmd in ("Z", "z"):
                continue
        if cmd in ("M", "L") and idx + 1 < len(tokens):
            cx, cy = float(tokens[idx]), float(tokens[idx + 1])
            pts.append((cx + tx, cy + ty))
            idx += 2
            if cmd == "M":
                cmd = "L"
        elif cmd in ("m", "l") and idx + 1 < len(tokens):
            cx += float(tokens[idx])
            cy += float(tokens[idx + 1])
            pts.append((cx + tx, cy + ty))
            idx += 2
            if cmd == "m":
                cmd = "l"
        elif cmd == "H" and idx < len(tokens):
            cx = float(tokens[idx])
            pts.append((cx + tx, cy + ty))
            idx += 1
        elif cmd == "h" and idx < len(tokens):
            cx += float(tokens[idx])
            pts.append((cx + tx, cy + ty))
            idx += 1
        elif cmd == "V" and idx < len(tokens):
            cy = float(tokens[idx])
            pts.append((cx + tx, cy + ty))
            idx += 1
        elif cmd == "v" and idx < len(tokens):
            cy += float(tokens[idx])
            pts.append((cx + tx, cy + ty))
            idx += 1
        else:
            idx += 1
    return pts, skipped


def parse_svg_style_blocks(root: ET.Element, issues: List[str]) -> None:
    """Check <style> block declarations (e.g. Mermaid's class-based CSS) for non-monochrome colors."""
    def strip_ns(tag: str) -> str:
        return tag.split("}", 1)[-1].lower()
    for elem in root.iter():
        if strip_ns(elem.tag) != "style" or not (elem.text or "").strip():
            continue
        for sel, body in re.findall(r"([^{}]+)\{([^}]*)\}", elem.text):
            for decl in body.split(";"):
                if ":" not in decl:
                    continue
                prop, val = decl.split(":", 1)
                prop = prop.strip().lower()
                if prop in COLOR_KEYS and not is_monochrome_color(val):
                    issues.append(f"NON_MONOCHROME css selector={sel.strip()[:40]} {prop}={val.strip()}")


def parse_svg(path: Path) -> Tuple[List[Box], List[Segment], List[str]]:
    issues: List[str] = []
    tree = ET.parse(path)
    root = tree.getroot()

    parse_svg_style_blocks(root, issues)

    boxes: List[Box] = []
    segments: List[Segment] = []
    skipped_curves = 0

    def strip_ns(tag: str) -> str:
        return tag.split("}", 1)[-1].lower()

    def walk(elem: ET.Element, tx: float, ty: float, idx_counter: List[int]) -> None:
        nonlocal skipped_curves
        tag = strip_ns(elem.tag)
        if tag in ("defs", "marker", "lineargradient", "radialgradient", "filter"):
            if tag in ("lineargradient", "radialgradient"):
                issues.append(f"FORBIDDEN_GRADIENT tag={tag}")
            return

        dx, dy = parse_svg_transform(elem.attrib.get("transform", ""))
        ntx, nty = tx + dx, ty + dy

        # Check colors on attributes and inline style
        eid = elem.attrib.get("id") or f"{tag}_{idx_counter[0]}"
        for attr in ("fill", "stroke", "color"):
            val = elem.attrib.get(attr)
            if val is not None and not is_monochrome_color(val):
                issues.append(f"NON_MONOCHROME elem={eid} {attr}={val}")
        style_map = parse_style_map(elem.attrib.get("style", ""))
        for k, v in style_map.items():
            if k in COLOR_KEYS and not is_monochrome_color(v):
                issues.append(f"NON_MONOCHROME elem={eid} style.{k}={v}")

        if tag == "rect":
            try:
                x = float(elem.attrib.get("x", "0")) + ntx
                y = float(elem.attrib.get("y", "0")) + nty
                w = float(elem.attrib.get("width", "0"))
                h = float(elem.attrib.get("height", "0"))
                stroke = elem.attrib.get("stroke") or style_map.get("stroke", "")
                if w > 8 and h > 8 and normalize_color(stroke) not in ("", "none", "transparent"):
                    idx_counter[0] += 1
                    boxes.append(Box(eid, x, y, x + w, y + h))
            except ValueError:
                pass
        elif tag == "line":
            try:
                x1 = float(elem.attrib.get("x1", "0")) + ntx
                y1 = float(elem.attrib.get("y1", "0")) + nty
                x2 = float(elem.attrib.get("x2", "0")) + ntx
                y2 = float(elem.attrib.get("y2", "0")) + nty
                if math.hypot(x2 - x1, y2 - y1) > 2.0:
                    idx_counter[0] += 1
                    segments.append(Segment(eid, x1, y1, x2, y2))
            except ValueError:
                pass
        elif tag == "polyline":
            raw = elem.attrib.get("points", "").strip()
            coords = [float(v) for v in re.findall(r"[+-]?(?:\d+\.?\d*|\.\d+)", raw)]
            pts = [(coords[i] + ntx, coords[i + 1] + nty) for i in range(0, len(coords) - 1, 2)]
            idx_counter[0] += 1
            for i in range(len(pts) - 1):
                if math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) > 2.0:
                    segments.append(Segment(eid, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]))
        elif tag == "path":
            stroke = elem.attrib.get("stroke") or style_map.get("stroke", "")
            fill = elem.attrib.get("fill") or style_map.get("fill", "")
            if normalize_color(stroke) not in ("", "none", "transparent") and normalize_color(fill) in ("", "none", "transparent"):
                pts, skipped = parse_svg_path_points(elem.attrib.get("d", ""), ntx, nty)
                skipped_curves += skipped
                idx_counter[0] += 1
                for i in range(len(pts) - 1):
                    if math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) > 2.0:
                        segments.append(Segment(eid, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]))

        elif tag == "text" or tag == "tspan":
            for label in ((elem.text or "").strip(), (elem.tail or "").strip()):
                if label:
                    violation = label_ascii_math(label)
                    if violation:
                        issues.append(f"ASCII_MATH elem={eid} {violation}")

        for child in elem:
            walk(child, ntx, nty, idx_counter)

    walk(root, 0.0, 0.0, [0])

    # Drop full-canvas background rect if present
    if len(boxes) > 1:
        max_area = max(b.area for b in boxes)
        boxes = [b for b in boxes if not (b.area == max_area and all(b.contains(o) for o in boxes if o != b))]

    if skipped_curves:
        issues.append(f"WARN: SKIPPED_CURVES {skipped_curves} (curve commands not geometrically verified; inspect visually)")

    return boxes, segments, issues


def parallel_edges_too_close(
    a: Segment, b: Segment, min_sep: float = 16.0, pos_tol: float = 1.5, min_overlap: float = 3.0
) -> bool:
    """True when two same-orientation edges with overlapping spans run closer than min_sep
    (distinct from the exact-collinear overlap case, which is reported separately)."""
    # Horizontal parallel edges
    a_horiz = abs(a.y1 - a.y2) <= pos_tol and abs(a.x2 - a.x1) > min_overlap
    b_horiz = abs(b.y1 - b.y2) <= pos_tol and abs(b.x2 - b.x1) > min_overlap
    if a_horiz and b_horiz:
        sep = abs(a.y1 - b.y1)
        if pos_tol < sep < min_sep:
            ov = min(max(a.x1, a.x2), max(b.x1, b.x2)) - max(min(a.x1, a.x2), min(b.x1, b.x2))
            if ov >= min_overlap:
                return True
    # Vertical parallel edges
    a_vert = abs(a.x1 - a.x2) <= pos_tol and abs(a.y2 - a.y1) > min_overlap
    b_vert = abs(b.x1 - b.x2) <= pos_tol and abs(b.y2 - b.y1) > min_overlap
    if a_vert and b_vert:
        sep = abs(a.x1 - b.x1)
        if pos_tol < sep < min_sep:
            ov = min(max(a.y1, a.y2), max(b.y1, b.y2)) - max(min(a.y1, a.y2), min(b.y1, b.y2))
            if ov >= min_overlap:
                return True
    return False


def validate_geometry(boxes: Sequence[Box], segments: Sequence[Segment]) -> List[str]:
    issues: List[str] = []

    # 1. Box-to-box overlap and 24px sibling clearance
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            if boxes_overlap_strict(boxes[i], boxes[j]):
                issues.append(f"OVERLAP_BOX {boxes[i].node_id} <-> {boxes[j].node_id}")
            elif boxes_clearance_violation(boxes[i], boxes[j]):
                issues.append(
                    f"CLEARANCE_BOX {boxes[i].node_id} <-> {boxes[j].node_id} (< 24px gap)"
                )

    # 2. Edge-through-box intersection
    for seg in segments:
        for box in boxes:
            if box.node_id in (seg.source_id, seg.target_id):
                continue
            # Ignore container boxes that enclose both endpoints
            ep1_in = box.x1 - 2 <= seg.x1 <= box.x2 + 2 and box.y1 - 2 <= seg.y1 <= box.y2 + 2
            ep2_in = box.x1 - 2 <= seg.x2 <= box.x2 + 2 and box.y1 - 2 <= seg.y2 <= box.y2 + 2
            if ep1_in and ep2_in:
                continue
            if ep1_in or ep2_in:
                # Likely terminating at perimeter of an unlinked SVG node
                if seg.source_id is None and seg.target_id is None:
                    continue
            if segment_intersects_box_interior(seg, box):
                issues.append(
                    f"EDGE_CROSSES_BOX edge={seg.edge_id} box={box.node_id} "
                    f"seg=({seg.x1:.0f},{seg.y1:.0f})->({seg.x2:.0f},{seg.y2:.0f})"
                )

    # 3. Collinear same-direction overlapping edges, plus 16px parallel-edge separation
    reported_pairs = set()
    for i in range(len(segments)):
        for j in range(i + 1, len(segments)):
            a, b = segments[i], segments[j]
            if a.edge_id == b.edge_id:
                continue
            pair = tuple(sorted((a.edge_id, b.edge_id)))
            if pair in reported_pairs:
                continue
            if same_direction_collinear_overlap(a, b):
                reported_pairs.add(pair)
                issues.append(f"OVERLAP_EDGE {pair[0]} <-> {pair[1]}")
            elif parallel_edges_too_close(a, b):
                reported_pairs.add(pair)
                issues.append(f"CLEARANCE_EDGE {pair[0]} <-> {pair[1]} (< 16px separation)")

    return issues


def validate_file(path: Path) -> List[str]:
    ext = path.suffix.lower()
    if ext == ".drawio" or ext == ".xml":
        boxes, segments, issues = parse_drawio(path)
    elif ext == ".svg":
        boxes, segments, issues = parse_svg(path)
    else:
        return [f"UNSUPPORTED_FORMAT {path.name}"]

    issues.extend(validate_geometry(boxes, segments))
    return sorted(set(issues))


def main(argv: Sequence[str]) -> int:
    parser = argparse.ArgumentParser(description="Validate .svg / .drawio diagrams for monochrome and geometry rules.")
    parser.add_argument("files", nargs="+", type=Path, help="Diagram files (.svg or .drawio)")
    args = parser.parse_args(argv)

    overall_rc = 0
    for fpath in args.files:
        if not fpath.exists():
            print(f"FAIL: {fpath} (FILE_NOT_FOUND)")
            overall_rc = 1
            continue
        issues, warnings = [], []
        for raw in validate_file(fpath):
            (warnings if raw.startswith("WARN:") else issues).append(raw)
        if not issues:
            print(f"PASS: {fpath}")
            for warn in warnings[:5]:
                print(f"  WARN: {warn.removeprefix('WARN: ')}")
            if len(warnings) > 5:
                print(f"  ... ({len(warnings) - 5} more warnings)")
        else:
            overall_rc = 1
            print(f"FAIL: {fpath} ({len(issues)} issues)")
            for issue in issues[:30]:
                print(f"  - {issue}")
            if len(issues) > 30:
                print(f"  - ... ({len(issues) - 30} more)")
            for warn in warnings[:5]:
                print(f"  WARN: {warn.removeprefix('WARN: ')}")
            if len(warnings) > 5:
                print(f"  ... ({len(warnings) - 5} more warnings)")
    return overall_rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
