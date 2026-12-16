# Diagram Generation, Rendering, and Validation Pipeline

Load this reference before generating or validating any diagram.

## 1. Environment Detection and Tool Selection

Check available rendering tools first:

```bash
command -v drawio || command -v draw.io
command -v mmdc
command -v pdflatex || command -v lualatex
command -v dvisvgm
command -v python3
```

Selection policy:
- **Draw.io (`drawio` / `draw.io` CLI with `.drawio` XML)**: Preferred for dense graphs, strict orthogonal routing with manual waypoints, exact UML 2.5.1 arrowheads/shapes, and all low-level memory/register bitfield diagrams.
- **Mermaid (`mmdc` CLI with `.mmd`)**: Acceptable for clean hierarchical, sequence, or state diagrams when `drawio` is unavailable or when Mermaid with `elk` orthogonal layout passes validation with zero defects.
- **TikZ/LaTeX (`pdflatex` + `dvisvgm`)**: Acceptable only for math-centric diagrams (formulas, bitfield arithmetic, or address equations inside nodes) or when neither `drawio` nor `mmdc` is installed. Follow `references/latex-integration.md` Section 4; TikZ output passes the identical validation gate below.
- If no applicable CLI is installed, report the missing tool explicitly rather than emitting an unvalidated diagram.

## 2. Strict Monochrome Configuration Templates

### 2.1 Mermaid (`.mmd`) Monochrome Directive

```mermaid
%%{init: {
  "theme": "base",
  "flowchart": { "curve": "linear", "nodeSpacing": 60, "rankSpacing": 70, "htmlLabels": true },
  "themeVariables": {
    "primaryColor": "#FFFFFF",
    "primaryTextColor": "#000000",
    "primaryBorderColor": "#000000",
    "lineColor": "#000000",
    "secondaryColor": "#FFFFFF",
    "tertiaryColor": "#FFFFFF",
    "background": "#FFFFFF",
    "mainBkg": "#FFFFFF",
    "nodeBorder": "#000000",
    "clusterBkg": "#FFFFFF",
    "clusterBorder": "#000000",
    "titleColor": "#000000",
    "edgeLabelBackground": "#FFFFFF",
    "actorBkg": "#FFFFFF",
    "actorBorder": "#000000",
    "actorTextColor": "#000000",
    "signalColor": "#000000",
    "signalTextColor": "#000000",
    "labelBoxBkgColor": "#FFFFFF",
    "labelBoxBorderColor": "#000000",
    "labelTextColor": "#000000",
    "stateBkg": "#FFFFFF",
    "stateLabelColor": "#000000",
    "transitionColor": "#000000",
    "transitionLabelColor": "#000000",
    "fontFamily": "DejaVu Sans, Arial, sans-serif"
  }
}}%%
```

When using `mmdc`, pass `-b white -s 2` and supply a JSON config with `"layout": "elk"` when orthogonal obstacle-avoiding routing is required.

### 2.2 Draw.io (`.drawio` XML) Monochrome Style Rules

- **Structural Vertices**: `fillColor=#FFFFFF;strokeColor=#000000;fontColor=#000000;strokeWidth=1.5;rounded=0;`
- **Activity Actions / State Machine States**: `fillColor=#FFFFFF;strokeColor=#000000;fontColor=#000000;strokeWidth=1.5;rounded=1;arcSize=12;`
- **Orthogonal Edges**: `edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;strokeColor=#000000;fontColor=#000000;strokeWidth=1.2;labelBackgroundColor=#FFFFFF;jumpStyle=arc;jumpSize=6;`
- **UML Arrowhead Styles in Draw.io**:
  - Generalization / Realization: `endArrow=block;endFill=0;` (+ `dashed=1;` for Realization)
  - Composition / Aggregation: `startArrow=diamondThin;startFill=1;` (Composition) or `startFill=0;` (Aggregation)
  - Dependency / Async / Return: `endArrow=open;endFill=0;` (+ `dashed=1;` for Dependency/Return)
  - Synchronous Call: `endArrow=block;endFill=1;`
- **Non-Overlapping Tracks**: Assign distinct `exitX`, `exitY`, `entryX`, `entryY` anchor ports and explicit `<Array as="points"><mxPoint x="..." y="..."/></Array>` waypoints with at least `16px` corridor separation whenever multiple edges share a face or routing channel.

## 3. Rendering Commands

Export both `.svg` (for geometric validation) and high-DPI `.png` (for visual inspection):

```bash
# Draw.io
drawio --export --format svg --border 20 --output diagram.svg diagram.drawio
drawio --export --format png --scale 2 --border 20 --output diagram.png diagram.drawio

# Mermaid
mmdc -i diagram.mmd -o diagram.svg -b white
mmdc -i diagram.mmd -o diagram.png -b white -s 2
```

## 4. Automated and Visual Validation Gate

Run the bundled validator first (saves context tokens by avoiding raw SVG/XML inspection):

```bash
python3 scripts/validate_diagram.py diagram.svg
# Or directly on Draw.io XML:
python3 scripts/validate_diagram.py diagram.drawio
```

Then visually inspect the rendered `.png` against all 8 zero-tolerance criteria:

1. **No Same-Direction Overlapping Lines**: Parallel edges maintain visible separation (`>= 16px`, consistent with §2.2 corridor separation).
2. **No Overlapping Boxes**: Zero sibling bounding-box intersections (`>= 24px` clearance); containers enclose children cleanly.
3. **No Lines Crossing Over Boxes**: Zero edge paths intersecting any non-endpoint node interior.
4. **Clear Arrow Directions and UML Types**: Every arrowhead is sharp, correctly oriented, and matches UML 2.5.1 notation.
5. **No Occluded Elements**: Zero arrowheads, labels, stereotypes, multiplicities, or hex offsets covered by lines or borders.
6. **Pure Technical Content**: Zero prose explanations, UML Note boxes, or emoticons inside the diagram.
7. **Strict Monochrome Sharpness**: Strictly `#000000` on `#FFFFFF`, crisp text, zero clipped margins.
8. **True Notation (Zero ASCII Math)**: Global invariant `SKILL.md` §2.7 applies. Diagram-label delta: use the exact Unicode symbol (`≤`, `⊕`, `×`, `«...»`, `⊆`) in labels, guards, and multiplicities — diagram renderers do not evaluate KaTeX — and never ASCII approximations (`a*b`, `x <= y`, `2^n`, `->` for implication).

Note on enforcement scope: `scripts/validate_diagram.py` deterministically enforces hard geometric defects (box overlaps, `>= 24px` sibling separation via `CLEARANCE_BOX` — measured as Euclidean distance between nearest box sides/corners, with exactly touching boxes (shared edge, e.g. memory grid cells) exempt, edge-through-box crossings, collinear edge overlaps, `>= 16px` parallel-edge separation via `CLEARANCE_EDGE`), attribute- and CSS-level monochrome, the UML Note box ban (Draw.io `shape=note` via `FORBIDDEN_NOTE_BOX`), and ASCII pseudo-math in labels (Draw.io `value` attributes and SVG `<text>`/`<tspan>` content and tails via `ASCII_MATH`). Sequence-diagram request/return message pairs count as a shared routing channel and must honor the 16px separation. The remaining criteria — 4 (arrowhead types), 5 (occlusion), and 7 (crispness/clipping) — require visual inspection of the rendered `.png`; treat any validator `SKIPPED_CURVES` warning (which counts curve commands) as unverified geometry requiring closer visual inspection.

## 5. Remediation Loop

When any check fails:
1. Read only the concise failing IDs/coordinates printed by `scripts/validate_diagram.py` or spotted in the `.png`.
2. Fix layout: increase `nodeSpacing`/`rankSpacing`, flip orientation (`TB` vs `LR`), switch Mermaid to `elk`, migrate to Draw.io XML with explicit ports/waypoints, or split views exceeding ~15–20 nodes into sub-levels (`Level 2a` / `Level 2b`).
3. Re-render and re-validate until `PASS` with zero visual defects.
