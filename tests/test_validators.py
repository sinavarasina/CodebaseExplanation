#!/usr/bin/env python3
"""Regression tests for scripts/validate_diagram.py and scripts/validate_docs.py.

Run (stdlib only, no pytest required):
    python3 -m unittest discover -s tests -v
"""

from __future__ import annotations

import base64
import sys
import tempfile
import textwrap
import unittest
import zlib
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = Path(__file__).resolve().parent / "fixtures"
sys.path.insert(0, str(ROOT / "scripts"))

import validate_diagram as vd  # noqa: E402
import validate_docs as vdoc  # noqa: E402

CELL = (
    '<mxCell id="{id}" value="{value}" style="{style}fillColor=#FFFFFF;strokeColor=#000000;" '
    'vertex="1" parent="{parent}"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>'
)


def model(*cells: str) -> str:
    return '<mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(cells) + "</root></mxGraphModel>"


def cell(cid: str, x: int, y: int, w: int = 100, h: int = 50, value: str = "", style: str = "", parent: str = "1") -> str:
    return CELL.format(id=cid, value=value, style=style, parent=parent, x=x, y=y, w=w, h=h)


def compressed_drawio(xml: str) -> str:
    c = zlib.compressobj(9, zlib.DEFLATED, -15)
    data = c.compress(quote(xml, safe="").encode()) + c.flush()
    return f'<mxfile><diagram id="p" name="P">{base64.b64encode(data).decode()}</diagram></mxfile>'


class DiagramValidatorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())

    def run_on(self, name: str, content: str) -> list:
        path = self.tmp / name
        path.write_text(content, encoding="utf-8")
        return [i for i in vd.validate_file(path) if not i.startswith("WARN:")]

    def kinds(self, issues: list) -> set:
        return {i.split()[0] for i in issues}

    # --- good fixtures (real Draw.io 29 output) --------------------------------
    def test_good_fixtures_pass(self) -> None:
        for name in ("good.drawio", "good.svg"):
            with self.subTest(name=name):
                self.assertEqual(vd.validate_file(FIXTURES / name), [])

    # --- P0 regressions --------------------------------------------------------
    def test_compressed_drawio_is_inflated(self) -> None:
        xml = model(cell("a", 0, 0), cell("b", 50, 20))
        self.assertIn("OVERLAP_BOX", self.kinds(self.run_on("c.drawio", compressed_drawio(xml))))

    def test_empty_drawio_fails(self) -> None:
        self.assertIn("EMPTY_DIAGRAM", self.kinds(self.run_on("e.drawio", "<mxfile></mxfile>")))

    def test_multipage_pages_are_independent(self) -> None:
        page = model(cell("a", 0, 0))
        xml = f'<mxfile><diagram name="p1">{page}</diagram><diagram name="p2">{page}</diagram></mxfile>'
        self.assertEqual(self.run_on("m.drawio", xml), [])

    def test_html_label_ascii_math_and_color(self) -> None:
        # Draw.io stores HTML labels XML-escaped: tags single-escaped, literal '<' text double-escaped.
        label = "x &amp;lt;= 2 &lt;font color=&quot;#ff0000&quot;&gt;y&lt;/font&gt;"
        issues = self.run_on("h.drawio", model(cell("a", 0, 0, value=label, style="html=1;")))
        self.assertIn("ASCII_MATH", self.kinds(issues))
        self.assertIn("NON_MONOCHROME", self.kinds(issues))

    def test_ascii_stereotype_flagged(self) -> None:
        issues = self.run_on("s.drawio", model(cell("a", 0, 0, value="&lt;&lt;interface&gt;&gt; Foo")))
        self.assertIn("ASCII_MATH", self.kinds(issues))

    def test_container_relative_waypoints(self) -> None:
        # Edge inside container at offset (200,0); waypoint (60,25) is relative -> absolute (260,25),
        # which routes around, not through, box "mid" at absolute (320..360).
        xml = model(
            cell("pkg", 200, 0, 400, 200),
            cell("a", 10, 0, 40, 50, parent="pkg"),
            cell("mid", 120, 0, 40, 50, parent="pkg"),
            cell("b", 120, 130, 40, 50, parent="pkg"),
            '<mxCell id="e" edge="1" parent="pkg" source="a" target="b" '
            'style="exitX=0.5;exitY=1;entryX=0;entryY=0.5;strokeColor=#000000;">'
            '<mxGeometry relative="1" as="geometry"><Array as="points">'
            '<mxPoint x="30" y="155"/></Array></mxGeometry></mxCell>',
        )
        self.assertNotIn("EDGE_CROSSES_BOX", self.kinds(self.run_on("w.drawio", xml)))

    def test_css_styled_svg_geometry(self) -> None:
        svg = textwrap.dedent("""\
            <svg xmlns="http://www.w3.org/2000/svg">
            <style>#m .node rect{stroke:#000;fill:#fff}#m .edge{stroke:#000;fill:none}</style>
            <g id="m"><g class="node"><rect x="0" y="0" width="100" height="50"/></g>
            <g class="node" transform="translate(50,20)"><rect width="100" height="50"/></g>
            <path class="edge" d="M0,200 L300,200"/><path class="edge" d="M0,200 L300,200"/></g></svg>""")
        kinds = self.kinds(self.run_on("m.svg", svg))
        self.assertTrue({"OVERLAP_BOX", "OVERLAP_EDGE"} <= kinds, kinds)

    def test_foreignobject_label_checked(self) -> None:
        svg = '<svg xmlns="http://www.w3.org/2000/svg"><foreignObject><div>x &lt;= 2^32</div></foreignObject></svg>'
        self.assertIn("ASCII_MATH", self.kinds(self.run_on("f.svg", svg)))

    def test_css_color_flagged(self) -> None:
        svg = '<svg xmlns="http://www.w3.org/2000/svg"><style>.a{fill:#ff0000}</style></svg>'
        self.assertIn("NON_MONOCHROME", self.kinds(self.run_on("c.svg", svg)))

    def test_light_dark_requires_light_scheme(self) -> None:
        body = '<rect width="10" height="10" style="fill: light-dark(#fff, #121212)"/></svg>'
        auto = '<svg xmlns="http://www.w3.org/2000/svg">' + body
        light = '<svg xmlns="http://www.w3.org/2000/svg" style="color-scheme: light;">' + body
        self.assertIn("NON_MONOCHROME", self.kinds(self.run_on("auto.svg", auto)))
        self.assertEqual(self.run_on("light.svg", light), [])

    def test_multi_subpath_does_not_bridge(self) -> None:
        # Two separate subpaths must not create a bridging segment through the box.
        svg = textwrap.dedent("""\
            <svg xmlns="http://www.w3.org/2000/svg">
            <rect x="100" y="100" width="100" height="100" stroke="#000" fill="#fff"/>
            <path d="M0,150 L50,150 M250,150 L300,150" stroke="#000" fill="none"/></svg>""")
        self.assertNotIn("EDGE_CROSSES_BOX", self.kinds(self.run_on("p.svg", svg)))

    def test_percent_rgb_white_is_monochrome(self) -> None:
        self.assertTrue(vd.is_monochrome_color("rgb(100%, 100%, 100%)"))
        self.assertTrue(vd.is_monochrome_color("rgba(0 0 0 / 100%)"))
        self.assertFalse(vd.is_monochrome_color("rgb(100%, 0%, 0%)"))

    def test_matrix_transform_applied(self) -> None:
        svg = textwrap.dedent("""\
            <svg xmlns="http://www.w3.org/2000/svg">
            <rect x="0" y="0" width="100" height="50" stroke="#000" fill="#fff"/>
            <g transform="matrix(1 0 0 1 50 20)"><rect width="100" height="50" stroke="#000" fill="#fff"/></g></svg>""")
        self.assertIn("OVERLAP_BOX", self.kinds(self.run_on("t.svg", svg)))


class DocsValidatorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.repo = Path(tempfile.mkdtemp())
        (self.repo / "src").mkdir()
        (self.repo / "src" / "page.c").write_text("".join(f"line {i}\n" for i in range(1, 51)))
        self.out = self.repo / "codemap"

    def write(self, rel: str, text: str) -> None:
        p = self.out / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(textwrap.dedent(text), encoding="utf-8")

    def base_tree(self) -> None:
        self.write("README.md", """\
            # Demo — Codemap (Mode S)
            - [alloc_page](docs/L2/mm/page/alloc-page.md#alloc_page)
            """)
        self.write("docs/L2/mm/page/alloc-page.md", """\
            # L2: `alloc_page` Walkthrough

            > **Up**: [Codemap Root](../../../../README.md)
            > **Related**: [References](../../../references.md)

            ### alloc_page
            [`src/page.c:10-20`](../../../../../src/page.c#L10-L20)
            """)
        self.write("docs/references.md", """\
            # References
            > **Up**: [Codemap Root](../README.md)
            ### REF-01
            [OMG UML 2.5.1](https://www.omg.org/spec/UML/2.5.1)
            """)

    def validate(self, mode: str = "S") -> tuple:
        errors, warnings, _ = vdoc.validate_codemap(self.out, mode)
        return errors, warnings

    def test_valid_tree_passes(self) -> None:
        self.base_tree()
        errors, _ = self.validate()
        self.assertEqual(errors, [])

    def test_snake_case_anchor_slug(self) -> None:
        self.assertEqual(vdoc.gfm_slug("alloc_page()"), "alloc_page")
        self.assertEqual(vdoc.gfm_slug("`__init__`"), "__init__")
        self.assertEqual(vdoc.gfm_slug("__bold__ text"), "bold-text")

    def test_related_link_does_not_satisfy_up(self) -> None:
        self.base_tree()
        self.write("docs/L2/mm/page/alloc-page.md", """\
            # L2: alloc

            > **Related**: [References](../../../references.md)

            [`src/page.c`](../../../../../src/page.c#L1)
            [root](../../../../README.md)
            """)
        errors, _ = self.validate()
        self.assertTrue(any(e.startswith("MISSING_UP_NAV") for e in errors), errors)

    def test_bad_names_and_incomplete_diagram_set(self) -> None:
        self.base_tree()
        self.write("docs/L2/mm/page/Alloc_Page.md", "# x\n> **Up**: [Root](../../../../README.md)\n")
        (self.out / "diagrams" / "L2").mkdir(parents=True)
        (self.out / "diagrams" / "L2" / "L1.1-cfg-alloc.png").write_bytes(b"")
        errors, _ = self.validate()
        joined = "\n".join(errors)
        for code in ("BAD_FILENAME", "LEVEL_MISMATCH", "INCOMPLETE_DIAGRAM_SET"):
            self.assertIn(code, joined)

    def test_literal_ln_rejected(self) -> None:
        self.base_tree()
        self.write("docs/LN/x.md", "# x\n> **Up**: [Root](../../README.md)\n")
        errors, _ = self.validate()
        self.assertTrue(any(e.startswith("LITERAL_LN_PLACEHOLDER") for e in errors))

    def test_out_of_range_line_anchor(self) -> None:
        self.base_tree()
        self.write("docs/L2/mm/page/alloc-page.md", """\
            # L2: alloc
            > **Up**: [Codemap Root](../../../../README.md)
            ### alloc_page
            [`src/page.c:90`](../../../../../src/page.c#L90)
            """)
        errors, _ = self.validate()
        self.assertTrue(any(e.startswith("INVALID_LINE_RANGE") for e in errors), errors)

    def test_mode_l_expected_files_warn(self) -> None:
        self.base_tree()
        _, warnings = self.validate("L")
        self.assertTrue(any("docs/L0/system-context.md" in w for w in warnings), warnings)


if __name__ == "__main__":
    unittest.main()
