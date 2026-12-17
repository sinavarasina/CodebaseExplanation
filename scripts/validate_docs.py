#!/usr/bin/env python3
"""Deterministic structure, hierarchy, and hyperlink validator for split Markdown codemaps.

Checks:
1. Root hub (README.md) exists and root directory is uncluttered (no extra root .md files).
2. Anti-monolith split compliance (Mode S/M/L split under docs/ with real hierarchy).
3. Zero broken relative links, empty links, non-portable absolute/file:// links,
   invalid external URLs, broken #heading anchors, or out-of-bounds #L<n>-L<m> ranges.
4. Zero orphan Markdown documents or orphan rendered diagrams (.png/.svg) unreachable
   from README.md.
5. Bidirectional hierarchy: every non-root doc has a `> **Up**:` line linking to README.md
   or a higher level (Related links never satisfy this).
6. Mandatory hyperlinked references: deepest leaf level (L<N>) docs, ABI docs, and INC-xx
   sections link to source files; REF-xx sections in docs/references.md contain verified clickable URLs.
7. Concrete integer levels only: rejects literal 'LN' placeholder directories or filenames.
8. Naming: lowercase hyphenated doc names; diagram names `L<k>[.<m>]-<viewpoint>-<entity>.<ext>`
   with prefix level equal to the diagrams/L<k>/ folder; each diagram ships source + .svg + .png.
9. Mode-specific expected files (warnings only).

Outputs ultra-compact PASS/FAIL lines to minimize LLM context token consumption.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import deque
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple
from urllib.parse import unquote, urlparse

LINE_RANGE_RE = re.compile(r"^L(\d+)(?:-L(\d+))?$")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*$")
HTML_ANCHOR_RE = re.compile(r"""<a\b[^>]*(?:id|name)\s*=\s*["']([^"']+)["']""", re.IGNORECASE)
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
REF_DEF_RE = re.compile(r"^\s*\[([^\]]+)\]:\s*(\S+)")
WINDOWS_ABS_RE = re.compile(r"^[A-Za-z]:[\\/]")
LEVEL_DIR_RE = re.compile(r"^L(\d+)$")
LITERAL_LN_DIR_RE = re.compile(r"^ln$", re.IGNORECASE)
LITERAL_LN_FILE_RE = re.compile(r"^ln[._-]", re.IGNORECASE)
UP_NAV_RE = re.compile(r"^\s*>?\s*\*{0,2}Up:?\*{0,2}\s*:?", re.IGNORECASE)
DOC_NAME_RE = re.compile(r"^(?:README|[a-z0-9]+(?:-[a-z0-9]+)*)\.md$")
DIAGRAM_NAME_RE = re.compile(r"^L(\d+)(?:\.\d+)*-[a-z0-9]+(?:-[a-z0-9]+)*\.(drawio|mmd|tex|svg|png)$")
DIAGRAM_SOURCE_EXTS = (".drawio", ".mmd", ".tex")


@dataclass(frozen=True)
class LinkOccurrence:
    line: int
    raw_target: str
    is_image: bool


def _strip_inline_md(text: str) -> str:
    # Replace inline links/images [label](url) -> label
    text = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    # Code spans keep their literal content; elsewhere drop emphasis markers only
    # (`*`, `~`, and `_` at word edges), keeping intra-word underscores (snake_case).
    out: List[str] = []
    for idx, part in enumerate(re.split(r"(`+[^`]*`+)", text)):
        if idx % 2 == 1:
            out.append(part.strip("`"))
        else:
            part = re.sub(r"[*~]", "", part)
            part = re.sub(r"(?<![A-Za-z0-9])_+|_+(?![A-Za-z0-9])", "", part)
            out.append(part)
    return "".join(out).strip()


def gfm_slug(heading_text: str) -> str:
    """Compute GitHub-Flavored Markdown heading slug."""
    cleaned = _strip_inline_md(heading_text).lower()
    out_chars: List[str] = []
    for ch in cleaned:
        if ch.isalnum() or ch in (" ", "-", "_"):
            out_chars.append(ch)
    return "".join(out_chars).replace(" ", "-")


def parse_markdown(
    path: Path,
) -> Tuple[List[LinkOccurrence], Set[str], Dict[str, List[LinkOccurrence]], List[LinkOccurrence]]:
    """Parse a Markdown file outside fenced code blocks.

    Returns:
        links: All link/image occurrences in the document.
        anchors: Set of valid GFM heading slugs and HTML anchor IDs.
        h3_sections: Map of exact ### heading text -> links inside that subsection.
        up_links: Links on a `**Up**:` navigation line.
    """
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()

    links: List[LinkOccurrence] = []
    anchors: Set[str] = set()
    slug_counts: Dict[str, int] = {}
    h3_sections: Dict[str, List[LinkOccurrence]] = {}
    up_links: List[LinkOccurrence] = []

    in_fence = False
    fence_char = ""
    fence_len = 0
    current_h3: Optional[str] = None

    for lineno, line in enumerate(lines, start=1):
        fence_match = FENCE_RE.match(line)
        if fence_match:
            token = fence_match.group(1)
            if not in_fence:
                in_fence = True
                fence_char = token[0]
                fence_len = len(token)
                continue
            if token[0] == fence_char and len(token) >= fence_len and line.strip() == token:
                in_fence = False
                fence_char = ""
                fence_len = 0
                continue

        if in_fence:
            continue

        # Collect HTML anchors
        for anchor_match in HTML_ANCHOR_RE.finditer(line):
            anchors.add(anchor_match.group(1).strip().lower())

        # Collect headings & track ### sections
        h_match = HEADING_RE.match(line)
        if h_match:
            hashes, title = h_match.group(1), h_match.group(2).strip()
            base_slug = gfm_slug(title)
            if base_slug:
                count = slug_counts.get(base_slug, 0)
                slug_counts[base_slug] = count + 1
                slug = base_slug if count == 0 else f"{base_slug}-{count}"
                anchors.add(slug)
            if len(hashes) == 3:
                current_h3 = title
                h3_sections.setdefault(current_h3, [])
            elif len(hashes) <= 2:
                current_h3 = None

        # Reference-style link definitions: [id]: target
        ref_match = REF_DEF_RE.match(line)
        if ref_match:
            target = ref_match.group(2).strip()
            if target.startswith("<") and target.endswith(">"):
                target = target[1:-1].strip()
            occ = LinkOccurrence(line=lineno, raw_target=target, is_image=False)
            links.append(occ)
            if current_h3 is not None:
                h3_sections[current_h3].append(occ)
            continue

        # Scan inline links/images while skipping standalone inline code spans
        line_links = _scan_inline_links(line, lineno)
        links.extend(line_links)
        if UP_NAV_RE.match(line) and re.search(r"\bUp\b", line):
            up_links.extend(line_links)
        if current_h3 is not None:
            h3_sections[current_h3].extend(line_links)

    return links, anchors, h3_sections, up_links


def _scan_inline_links(line: str, lineno: int) -> List[LinkOccurrence]:
    """Extract [text](target) and ![alt](target) occurrences outside inline code spans."""
    results: List[LinkOccurrence] = []
    n = len(line)
    i = 0

    while i < n:
        ch = line[i]
        # Skip escaped chars
        if ch == "\\":
            i += 2
            continue
        # Skip inline code span outside link text
        if ch == "`":
            ticks = 1
            while i + ticks < n and line[i + ticks] == "`":
                ticks += 1
            end = line.find("`" * ticks, i + ticks)
            i = (end + ticks) if end != -1 else (i + ticks)
            continue

        is_image = False
        if ch == "!" and i + 1 < n and line[i + 1] == "[":
            is_image = True
            start_bracket = i + 1
        elif ch == "[":
            start_bracket = i
        else:
            i += 1
            continue

        # Find matching ']' allowing nested brackets and inline code inside [...]
        j = start_bracket + 1
        depth = 1
        while j < n and depth > 0:
            c = line[j]
            if c == "\\":
                j += 2
                continue
            if c == "`":
                ticks = 1
                while j + ticks < n and line[j + ticks] == "`":
                    ticks += 1
                end = line.find("`" * ticks, j + ticks)
                j = (end + ticks) if end != -1 else (j + ticks)
                continue
            if c == "[":
                depth += 1
            elif c == "]":
                depth -= 1
                if depth == 0:
                    break
            j += 1

        if depth != 0 or j + 1 >= n or line[j + 1] != "(":
            i = start_bracket + 1
            continue

        # Parse (target "optional title") allowing balanced parentheses
        k = j + 2
        paren_depth = 1
        while k < n and paren_depth > 0:
            c = line[k]
            if c == "\\":
                k += 2
                continue
            if c == "(":
                paren_depth += 1
            elif c == ")":
                paren_depth -= 1
                if paren_depth == 0:
                    break
            k += 1

        if paren_depth != 0:
            i = start_bracket + 1
            continue

        raw_inner = line[j + 2 : k].strip()
        target = _extract_target_from_parens(raw_inner)
        results.append(LinkOccurrence(line=lineno, raw_target=target, is_image=is_image))
        i = k + 1

    return results


def _extract_target_from_parens(inner: str) -> str:
    if not inner:
        return ""
    if inner.startswith("<"):
        end = inner.find(">")
        if end != -1:
            return inner[1:end].strip()
    # Strip optional link title after whitespace: url "title" or url 'title'
    parts = re.split(r"""\s+(?=["'(])""", inner, maxsplit=1)
    return parts[0].strip()


def _rel_display(path: Path, base: Path) -> str:
    try:
        return path.relative_to(base).as_posix()
    except ValueError:
        return path.as_posix()


def _is_inside(path: Path, parent: Path) -> bool:
    try:
        path.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def _line_count(path: Path, cache: Dict[Path, int]) -> int:
    resolved = path.resolve()
    if resolved not in cache:
        try:
            with resolved.open("r", encoding="utf-8", errors="replace") as fh:
                cache[resolved] = sum(1 for _ in fh)
        except OSError:
            cache[resolved] = -1
    return cache[resolved]


def validate_codemap(
    output_root: Path,
    mode: str,
    check_sources: bool = True,
) -> Tuple[List[str], List[str], Dict[str, int]]:
    """Validate split Markdown hierarchy, reachability, navigation, and hyperlinks."""
    errors: List[str] = []
    warnings: List[str] = []

    root = output_root.resolve()
    if not root.is_dir():
        return [f"MISSING_ROOT: directory not found ({output_root})"], [], {}

    readme = (root / "README.md").resolve()
    docs_dir = (root / "docs").resolve()
    diagrams_dir = (root / "diagrams").resolve()

    if not readme.is_file():
        errors.append("MISSING_ROOT: README.md not found at output root")

    all_md: List[Path] = sorted(p.resolve() for p in root.rglob("*.md") if p.is_file())
    docs_md: List[Path] = (
        sorted(p.resolve() for p in docs_dir.rglob("*.md") if p.is_file())
        if docs_dir.is_dir()
        else []
    )
    root_extra_md = [p for p in root.glob("*.md") if p.resolve() != readme]

    for extra in root_extra_md:
        errors.append(
            f"ROOT_CLUTTER: {_rel_display(extra, root)} sits at root; split docs must live under docs/"
        )

    # Reject literal 'LN' placeholder dirs/files (must use concrete integer levels: L3, L4, L5, ...)
    for scan_root in (docs_dir, diagrams_dir):
        if not scan_root.is_dir():
            continue
        for item in sorted(scan_root.rglob("*")):
            if item.is_dir() and LITERAL_LN_DIR_RE.match(item.name):
                errors.append(
                    f"LITERAL_LN_PLACEHOLDER: {_rel_display(item, root)} uses literal 'LN'; use a concrete integer level (e.g., L3, L4, L5, L6)"
                )
            elif item.is_file() and LITERAL_LN_FILE_RE.match(item.name):
                errors.append(
                    f"LITERAL_LN_PLACEHOLDER: {_rel_display(item, root)} uses literal 'LN' prefix; use a concrete integer level (e.g., L4.1-...)"
                )

    # Anti-monolith & mode hierarchy checks
    doc_level_nums: List[int] = []
    if docs_dir.is_dir():
        for p in docs_dir.iterdir():
            if p.is_dir():
                m = LEVEL_DIR_RE.match(p.name)
                if m:
                    doc_level_nums.append(int(m.group(1)))

    if not docs_dir.is_dir() or len(docs_md) < 1:
        errors.append(
            "MONOLITH_DOC: docs/ is missing or contains no split Markdown files (never deliver a single monolithic file)"
        )
    else:
        if mode == "M" and len(docs_md) < 2:
            errors.append(
                f"MONOLITH_DOC: Mode M requires >=2 split Markdown files under docs/ (found {len(docs_md)})"
            )
        if mode == "L":
            if len(docs_md) < 3 or len(set(doc_level_nums)) < 2:
                errors.append(
                    f"MONOLITH_DOC: Mode L requires >=3 docs across >=2 numeric level dirs (L0..L<N>); found {len(docs_md)} docs, {len(set(doc_level_nums))} levels"
                )

    if diagrams_dir.is_dir():
        diag_levels = {
            p.name
            for p in diagrams_dir.iterdir()
            if p.is_dir() and LEVEL_DIR_RE.match(p.name)
        }
        if len(diag_levels) >= 2 and len(docs_md) < 2:
            errors.append(
                f"MONOLITH_DOC: diagrams/ spans {len(diag_levels)} levels ({sorted(diag_levels)}) but docs/ has only {len(docs_md)} file(s)"
            )

    # Parse all Markdown files once
    parsed_links: Dict[Path, List[LinkOccurrence]] = {}
    parsed_anchors: Dict[Path, Set[str]] = {}
    parsed_h3: Dict[Path, Dict[str, List[LinkOccurrence]]] = {}
    parsed_up: Dict[Path, List[LinkOccurrence]] = {}

    for md_path in all_md:
        links, anchors, h3_sections, up_links = parse_markdown(md_path)
        parsed_links[md_path] = links
        parsed_anchors[md_path] = anchors
        parsed_h3[md_path] = h3_sections
        parsed_up[md_path] = up_links

    # Validate links and build adjacency graph
    md_edges: Dict[Path, Set[Path]] = {p: set() for p in all_md}
    referenced_diagrams: Dict[Path, Set[Path]] = {p: set() for p in all_md}
    source_links_by_doc: Dict[Path, int] = {p: 0 for p in all_md}
    line_count_cache: Dict[Path, int] = {}
    total_links = 0

    def _classify_and_check_link(
        src_md: Path, occ: LinkOccurrence
    ) -> Tuple[Optional[Path], bool, bool]:
        """Validate one link. Returns (resolved_local_path, is_source_link, is_external_http)."""
        raw = occ.raw_target
        rel_src = _rel_display(src_md, root)

        if not raw:
            errors.append(f"EMPTY_LINK: {rel_src}:{occ.line} has empty link target ()")
            return None, False, False

        lower = raw.lower()
        if lower.startswith("file://"):
            errors.append(
                f"NON_PORTABLE_LINK: {rel_src}:{occ.line} uses file:// URL ({raw}); use relative paths"
            )
            return None, False, False

        if lower.startswith(("http://", "https://")):
            parsed_url = urlparse(raw)
            if not parsed_url.netloc or any(ch.isspace() for ch in raw):
                errors.append(
                    f"INVALID_EXTERNAL_URL: {rel_src}:{occ.line} malformed URL ({raw})"
                )
                return None, False, False
            return None, False, True

        if lower.startswith("mailto:"):
            return None, False, False

        # Pure in-document anchor (#slug)
        if raw.startswith("#"):
            frag = unquote(raw[1:]).strip().lower()
            if not frag or frag not in parsed_anchors.get(src_md, set()):
                errors.append(
                    f"BROKEN_ANCHOR: {rel_src}:{occ.line} anchor #{frag} not found in {rel_src}"
                )
            return src_md, False, False

        # Reject absolute local filesystem paths
        if raw.startswith("/") or WINDOWS_ABS_RE.match(raw):
            errors.append(
                f"NON_PORTABLE_LINK: {rel_src}:{occ.line} uses absolute path ({raw}); use relative paths"
            )
            return None, False, False

        # Split path and optional #fragment (ignore query strings if any)
        path_part, _, frag_part = raw.partition("#")
        path_part = path_part.split("?", 1)[0]
        decoded_path = unquote(path_part)
        target = (src_md.parent / decoded_path).resolve()

        if not target.exists():
            errors.append(
                f"BROKEN_LINK: {rel_src}:{occ.line} target not found ({raw})"
            )
            return None, False, False

        # Check fragment if present
        has_line_anchor = False
        if frag_part:
            frag = unquote(frag_part).strip()
            if target.is_file() and target.suffix.lower() == ".md":
                if target not in parsed_anchors:
                    # External markdown outside output-root: parse anchors on demand
                    _, ext_anchors, _, _ = parse_markdown(target)
                    parsed_anchors[target] = ext_anchors
                if frag.lower() not in parsed_anchors[target]:
                    errors.append(
                        f"BROKEN_ANCHOR: {rel_src}:{occ.line} anchor #{frag} not found in {path_part}"
                    )
            elif target.is_file():
                lm = LINE_RANGE_RE.match(frag)
                if lm:
                    has_line_anchor = True
                    start_l = int(lm.group(1))
                    end_l = int(lm.group(2)) if lm.group(2) else start_l
                    total_l = _line_count(target, line_count_cache)
                    if start_l < 1 or end_l < start_l or (total_l >= 0 and end_l > total_l):
                        errors.append(
                            f"INVALID_LINE_RANGE: {rel_src}:{occ.line} #{frag} out of range (1..{total_l}) for {path_part}"
                        )

        # Classify whether this link points to a source file (outside docs/ and diagrams/)
        in_docs = _is_inside(target, docs_dir) if docs_dir.is_dir() else False
        in_diags = _is_inside(target, diagrams_dir) if diagrams_dir.is_dir() else False
        is_root_readme = target == readme
        is_source = (
            target.is_file()
            and not in_docs
            and not in_diags
            and not is_root_readme
        ) or (has_line_anchor and target.suffix.lower() != ".md")

        return target, is_source, False

    for md_path in all_md:
        for occ in parsed_links[md_path]:
            total_links += 1
            target, is_source, _ = _classify_and_check_link(md_path, occ)
            if target is None:
                continue
            if target in md_edges and target != md_path:
                md_edges[md_path].add(target)
            if diagrams_dir.is_dir() and _is_inside(target, diagrams_dir) and target.is_file():
                referenced_diagrams[md_path].add(target)
            if is_source:
                source_links_by_doc[md_path] += 1

    # Reachability BFS from README.md
    reachable_md: Set[Path] = set()
    if readme.is_file() and readme in md_edges:
        queue: deque[Path] = deque([readme])
        reachable_md.add(readme)
        while queue:
            cur = queue.popleft()
            for nxt in md_edges.get(cur, set()):
                if nxt not in reachable_md:
                    reachable_md.add(nxt)
                    queue.append(nxt)

    for md_path in all_md:
        if md_path not in reachable_md:
            errors.append(
                f"ORPHAN_DOC: {_rel_display(md_path, root)} is not reachable from README.md"
            )

    # Check orphan rendered diagrams (.png, .svg)
    rendered_diagrams: List[Path] = []
    if diagrams_dir.is_dir():
        rendered_diagrams = sorted(
            p.resolve()
            for p in diagrams_dir.rglob("*")
            if p.is_file() and p.suffix.lower() in (".png", ".svg")
        )
        reachable_diagrams: Set[Path] = set()
        for md_path in reachable_md:
            reachable_diagrams.update(referenced_diagrams.get(md_path, set()))
        for diag in rendered_diagrams:
            if diag not in reachable_diagrams:
                errors.append(
                    f"ORPHAN_DIAGRAM: {_rel_display(diag, root)} is not linked from any reachable Markdown doc"
                )

    # Check directional upward navigation on every non-root doc
    def _doc_depth(p: Path) -> int:
        return len(p.relative_to(root).parts) - 1

    def _doc_level(p: Path) -> Optional[int]:
        try:
            rel_parts = p.relative_to(docs_dir).parts
        except ValueError:
            return None
        if rel_parts:
            m = LEVEL_DIR_RE.match(rel_parts[0])
            if m:
                return int(m.group(1))
        return None

    def _is_upward(src: Path, target: Path) -> bool:
        if target == readme:
            return True
        cur_level, tgt_level = _doc_level(src), _doc_level(target)
        if cur_level is not None and tgt_level is not None:
            return tgt_level < cur_level
        return _doc_depth(target) < _doc_depth(src)

    # Only links on the `> **Up**:` navigation line count (Related links never satisfy Up).
    for md_path in docs_md:
        up_targets = []
        for occ in parsed_up.get(md_path, []):
            raw = occ.raw_target
            if not raw or raw.startswith(("#", "http://", "https://", "mailto:", "file://", "/")):
                continue
            path_part = unquote(raw.partition("#")[0].split("?", 1)[0])
            up_targets.append((md_path.parent / path_part).resolve())
        if not up_targets:
            errors.append(
                f"MISSING_UP_NAV: {_rel_display(md_path, root)} has no '> **Up**:' navigation line with links"
            )
        elif not any(_is_upward(md_path, t) for t in up_targets):
            errors.append(
                f"MISSING_UP_NAV: {_rel_display(md_path, root)} '**Up**:' links do not point to README.md or a higher level"
            )

    # Naming rules: lowercase hyphenated docs; diagram prefix level matches its folder level
    for md_path in docs_md:
        if not DOC_NAME_RE.match(md_path.name):
            errors.append(
                f"BAD_FILENAME: {_rel_display(md_path, root)} must be lowercase hyphenated (e.g., alloc-page.md)"
            )
    if diagrams_dir.is_dir():
        for item in sorted(diagrams_dir.rglob("*")):
            if not item.is_file():
                continue
            rel = _rel_display(item, root)
            m = DIAGRAM_NAME_RE.match(item.name)
            if not m:
                errors.append(
                    f"BAD_FILENAME: {rel} must match L<k>[.<m>]-<viewpoint>-<entity>.<drawio|mmd|tex|svg|png>"
                )
                continue
            top = item.resolve().relative_to(diagrams_dir).parts[0]
            lvl = LEVEL_DIR_RE.match(top)
            if lvl and lvl.group(1) != m.group(1):
                errors.append(f"LEVEL_MISMATCH: {rel} prefix L{m.group(1)} sits under diagrams/{top}/")
        # Every rendered diagram ships as a complete set: source + .svg + .png
        stems: Dict[Path, Set[str]] = {}
        for item in diagrams_dir.rglob("*"):
            if item.is_file():
                stems.setdefault(item.with_suffix(""), set()).add(item.suffix.lower())
        for stem, exts in sorted(stems.items()):
            missing = []
            if ".svg" not in exts:
                missing.append(".svg")
            if ".png" not in exts:
                missing.append(".png")
            if not exts & set(DIAGRAM_SOURCE_EXTS):
                missing.append("source (.drawio/.mmd/.tex)")
            if missing:
                errors.append(
                    f"INCOMPLETE_DIAGRAM_SET: {_rel_display(stem, root)} missing {', '.join(missing)}"
                )

    # Mode-specific expected files (warnings: content may legitimately be inapplicable)
    expected: List[str] = []
    if mode in ("M", "L"):
        expected.append("docs/inconsistency-report.md")
    if mode == "L":
        expected += ["docs/L0/system-context.md", "docs/L1/subsystems.md"]
    for rel in expected:
        if not (root / rel).is_file():
            warnings.append(f"EXPECTED_FILE: {rel} not found for mode {mode}")

    # Check mandatory source-code links in deepest concrete leaf level (L<N>) docs and any abi-*.md doc
    if check_sources and docs_dir.is_dir():
        leaf_level_dir: Optional[Path] = (
            (docs_dir / f"L{max(doc_level_nums)}").resolve()
            if doc_level_nums
            else None
        )
        for md_path in docs_md:
            is_leaf_doc = (
                leaf_level_dir is not None
                and _is_inside(md_path, leaf_level_dir)
                and md_path.name != "index.md"
            )
            is_abi_doc = md_path.name.startswith("abi-")
            if (is_leaf_doc or is_abi_doc) and source_links_by_doc.get(md_path, 0) == 0:
                errors.append(
                    f"MISSING_SOURCE_LINK: {_rel_display(md_path, root)} has zero clickable hyperlinks to source files"
                )

    # Check INC-xx source links in docs/inconsistency-report.md
    inc_doc = (docs_dir / "inconsistency-report.md").resolve()
    if check_sources and inc_doc in parsed_h3:
        for h3_title, occs in parsed_h3[inc_doc].items():
            if re.match(r"^INC-\d+", h3_title):
                has_src = False
                for occ in occs:
                    raw = occ.raw_target
                    if not raw or raw.startswith(("#", "http://", "https://", "mailto:", "file://", "/")):
                        continue
                    path_part = unquote(raw.partition("#")[0].split("?", 1)[0])
                    target = (inc_doc.parent / path_part).resolve()
                    in_docs = _is_inside(target, docs_dir)
                    in_diags = _is_inside(target, diagrams_dir) if diagrams_dir.is_dir() else False
                    if target.is_file() and not in_docs and not in_diags and target != readme:
                        has_src = True
                        break
                if not has_src:
                    errors.append(
                        f"MISSING_SOURCE_LINK: docs/inconsistency-report.md section '### {h3_title}' has no clickable source-file hyperlink"
                    )

    # Check REF-xx clickable URLs in docs/references.md
    ref_doc = (docs_dir / "references.md").resolve()
    if ref_doc in parsed_h3:
        for h3_title, occs in parsed_h3[ref_doc].items():
            if re.match(r"^REF-\d+", h3_title):
                has_url = any(
                    occ.raw_target.lower().startswith(("http://", "https://"))
                    for occ in occs
                )
                if not has_url:
                    errors.append(
                        f"UNLINKED_REF: docs/references.md section '### {h3_title}' has no verified clickable http(s) URL/DOI"
                    )

    stats = {
        "docs": len(all_md),
        "diagrams": len(rendered_diagrams),
        "links": total_links,
    }
    return errors, warnings, stats


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate split Markdown codemap hierarchy, reachability, navigation, and hyperlinks."
    )
    parser.add_argument("output_root", type=Path, help="Path to codemap output root directory")
    parser.add_argument(
        "--mode",
        choices=("S", "M", "L"),
        default="M",
        help="Execution Mode (S, M, or L); controls anti-monolith depth checks (default: M)",
    )
    parser.add_argument(
        "--no-source-check",
        action="store_true",
        help="Skip checking that leaf L<N> docs, ABI docs, and INC-xx entries link to external source files",
    )
    args = parser.parse_args(argv)

    errors, warnings, stats = validate_codemap(
        output_root=args.output_root,
        mode=args.mode,
        check_sources=not args.no_source_check,
    )

    for w in warnings:
        print(f"WARN: {w}")

    if errors:
        print(f"FAIL ({len(errors)} issue(s)): {args.output_root}")
        for err in errors:
            print(f"  - {err}")
        return 1

    print(
        f"PASS: {args.output_root} "
        f"(mode={args.mode}, docs={stats.get('docs', 0)}, "
        f"diagrams={stats.get('diagrams', 0)}, links={stats.get('links', 0)})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
