# Changelog

## 2.6.0 — 2026-12-18

### Changed
- **Mode L (Full Codemap) is the default.** Mode M, Mode S, and the new Inline mode apply only when the user explicitly asks for them.
- **Learning-first priorities**: learning clarity > technical completeness > brevity. Token efficiency applies only to the process (index-first discovery, on-demand references, validators), never to explanation depth.
- Deliverables add a learning path and prerequisites in `README.md`, `docs/glossary.md`, worked traces in behavioral and leaf docs, and *why before how* ordering.
- Invariants renamed `I1`–`I9`, each defined once. References point back instead of restating them (about 30% fewer instruction tokens per run).
- Diagram naming unified to `L<k>[.<m>]-…` (`L0.1-context-…` replaces `L0-1-…`).
- Stroke weights unified in `uml-standards.md` §1 across Draw.io, Mermaid, and TikZ. TikZ template gains rounded `state` and UML arrow styles.
- Scripts are invoked as `python3 <skill-dir>/scripts/…`. Default output root is `<repo>/codemap/`.
- Draw.io SVG export requires `--svg-theme light` (the default `auto` emits `light-dark()` dark-mode colors). Mermaid template uses `htmlLabels: false`.

### Fixed
- `validate_diagram.py`: compressed `.drawio` files passed vacuously. Multi-page files mixed pages. CSS-class-styled SVG (Mermaid) skipped geometry. `<foreignObject>` and Draw.io HTML labels skipped notation and color checks. Container-relative waypoints and `exitX/entryX` ports were ignored. Only `translate` transforms were applied. Multi-subpath paths created bridging segments.
- `validate_docs.py`: GFM slugs dropped intra-word underscores (`alloc_page` → `allocpage`). `Related` links satisfied the `Up` navigation check.

### Added
- `validate_diagram.py`: `EMPTY_DIAGRAM`, `UNREADABLE_DIAGRAM`, `light-dark()` resolution, `!=` and `<<stereotype>>` notation checks, `NO_GEOMETRY` warning.
- `validate_docs.py`: `BAD_FILENAME`, `LEVEL_MISMATCH`, `INCOMPLETE_DIAGRAM_SET`, mode-specific `EXPECTED_FILE` warnings.
- `tests/`: stdlib `unittest` regression suite with real Draw.io 29 fixtures (`python3 -m unittest discover -s tests`).
- `LICENSE` (MIT).
