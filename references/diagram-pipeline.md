# Diagram Generation, Rendering, and Validation Pipeline

Load before generating or validating any diagram. Visual rules (colors, stroke weights, fonts, corners, allowed content) are defined only in `uml-standards.md` §1.

## 1. Tool Detection and Selection

```bash
command -v drawio || command -v draw.io      # preferred
command -v mmdc                              # Mermaid CLI
command -v pdflatex || command -v lualatex   # TikZ (see latex-integration.md)
```

- **Draw.io (`.drawio`)**: preferred for dense graphs, exact UML shapes and arrowheads, explicit ports and waypoints, and all memory/register bitfield grids.
- **Mermaid (`.mmd`)**: for clean hierarchical, sequence, or state views when Draw.io is unavailable, or when the result passes validation with zero defects.
- **TikZ**: only for math-centric diagrams or when neither CLI exists ([latex-integration.md §3](./latex-integration.md)).
- **None available**: deliver Markdown without diagrams and state which tools were missing (`SKILL.md` §4). Never emit an unvalidated diagram.

## 2. Backend Templates

### 2.1 Draw.io

- **File**: save uncompressed XML and set `background="#FFFFFF"` on `<mxGraphModel>`.
- **Structural vertex**: `rounded=0;html=1;whiteSpace=wrap;fillColor=#FFFFFF;strokeColor=#000000;fontColor=#000000;strokeWidth=1.5;`
- **Action / state**: same, with `rounded=1;arcSize=12;`
- **Edge**: `edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;strokeColor=#000000;fontColor=#000000;strokeWidth=1;labelBackgroundColor=#FFFFFF;jumpStyle=arc;jumpSize=6;`
- **UML arrowheads**:
  - Generalization `endArrow=block;endFill=0;`; Realization adds `dashed=1;`
  - Composition `startArrow=diamondThin;startFill=1;`; Aggregation `startFill=0;`
  - Dependency / Return `endArrow=open;endFill=0;dashed=1;`; Async / Control flow `endArrow=open;endFill=0;`
  - Synchronous call `endArrow=block;endFill=1;`
- **Separated tracks**: when edges share a face or channel, give each distinct `exitX/exitY/entryX/entryY` ports and explicit `<Array as="points">` waypoints with ≥ 16 px corridor separation. The validator reads ports and waypoints, including those of edges nested in containers.

### 2.2 Mermaid

```mermaid
%%{init: {
  "theme": "base",
  "flowchart": { "curve": "linear", "nodeSpacing": 60, "rankSpacing": 70, "htmlLabels": false },
  "themeVariables": {
    "primaryColor": "#FFFFFF", "primaryTextColor": "#000000", "primaryBorderColor": "#000000",
    "lineColor": "#000000", "secondaryColor": "#FFFFFF", "tertiaryColor": "#FFFFFF",
    "background": "#FFFFFF", "mainBkg": "#FFFFFF", "nodeBorder": "#000000",
    "clusterBkg": "#FFFFFF", "clusterBorder": "#000000", "titleColor": "#000000",
    "edgeLabelBackground": "#FFFFFF", "actorBkg": "#FFFFFF", "actorBorder": "#000000",
    "actorTextColor": "#000000", "signalColor": "#000000", "signalTextColor": "#000000",
    "labelBoxBkgColor": "#FFFFFF", "labelBoxBorderColor": "#000000", "labelTextColor": "#000000",
    "stateBkg": "#FFFFFF", "stateLabelColor": "#000000", "transitionColor": "#000000",
    "transitionLabelColor": "#000000", "fontFamily": "DejaVu Sans, Arial, sans-serif"
  }
}}%%
```

- `"curve": "linear"` produces straight segments that the validator can measure. Curved edges are reported as `SKIPPED_CURVES`.
- `"htmlLabels": false` produces SVG `<text>` labels. HTML labels are also checked, but plain text renders consistently.
- The `elk` layout (`"layout": "elk"` in the config passed with `-c`) requires `@mermaid-js/layout-elk` in Mermaid v11+. Use it when the default layout produces crossings.

## 3. Rendering

Export both `.svg` (for the geometric validator) and `.png` at scale ≥ 2 (for visual inspection):

```bash
# Draw.io: --svg-theme light is required; the default "auto" emits light-dark() dark-mode colors
drawio --export --format svg --svg-theme light --border 20 --output d.svg d.drawio
drawio --export --format png --scale 2 --border 20 --output d.png d.drawio
#   headless Linux: append --no-sandbox, or wrap with xvfb-run -a

# Mermaid
mmdc -i d.mmd -o d.svg -b white
mmdc -i d.mmd -o d.png -b white -s 2
```

## 4. Validation Gate

```bash
python3 <skill-dir>/scripts/validate_diagram.py d.drawio d.svg
```

Read only the compact `FAIL` lines. Never read raw SVG or XML into context.

| Code | Meaning |
| :--- | :--- |
| `OVERLAP_BOX` / `CLEARANCE_BOX` | Boxes intersect, or are < 24 px apart without touching (touching grid cells are exempt; text-only labels are exempt from clearance only) |
| `EDGE_CROSSES_BOX` | Edge segment passes through a non-endpoint, non-enclosing box |
| `OVERLAP_EDGE` / `CLEARANCE_EDGE` | Collinear same-direction overlap, or parallel edges < 16 px apart (sequence request/return pairs count) |
| `NON_MONOCHROME` | Color outside black/white in attributes, inline style, CSS, Draw.io HTML labels, or `light-dark()` |
| `FORBIDDEN_NOTE_BOX` / `FORBIDDEN_SHADOW` / `FORBIDDEN_GRADIENT` | Violates I2 or I1 |
| `ASCII_MATH` | `<=`, `>=`, `!=`, `2^n`, or `<<stereotype>>` in a label (the message gives the Unicode replacement) |
| `EMPTY_DIAGRAM` / `UNREADABLE_DIAGRAM` | No cells, or a compressed page that failed to inflate |
| `WARN: SKIPPED_CURVES` / `WARN: NO_GEOMETRY` | Geometry not measurable; inspect the PNG more closely |

Supported inputs: compressed and multi-page `.drawio` files (each page validated separately), CSS-class-styled SVG (Mermaid), and all SVG transforms.

Then inspect the PNG for what the script cannot measure:

1. Arrowheads are sharp, correctly oriented, and the correct UML type (`uml-standards.md` §2.3).
2. No arrowhead, label, stereotype, multiplicity, or hex offset is occluded.
3. Text is crisp, margins are not clipped, and parallel edges are visibly separated.
4. The diagram contains no prose and every label uses true notation (I2, I7).

## 5. Remediation Loop

1. Use the failing IDs and coordinates from the validator, or the defect seen in the PNG.
2. Fix it: increase spacing, flip orientation (`TB` ↔ `LR`), add ports and waypoints, switch Mermaid to `elk`, migrate to Draw.io, or split views over ~15–20 nodes into sub-diagrams (`L2.1`, `L2.2`).
3. Re-render and re-validate until `PASS` with a clean visual check.
