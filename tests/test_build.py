import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from build import BuildError, build, load  # noqa: E402

README = "intro\n<!-- explainers:start -->\nold\n<!-- explainers:end -->\noutro\n"
TEMPLATE = "{{count}}|{{filters}}|{{cards}}"


def page(title="T", description="D", tags="a", date="2026-01-02", pad=""):
    return (
        f"<!doctype html><head><style>{pad}</style><title>{title}</title>"
        f'<meta name="description" content="{description}">'
        f'<meta name="explainer:tags" content="{tags}">'
        f'<meta name="explainer:date" content="{date}"></head><body><title>no</title></body>'
    )


class BuildTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "explainers").mkdir()
        (self.root / "site").mkdir()
        (self.root / "site/template.html").write_text(TEMPLATE)
        (self.root / "README.md").write_text(README)

    def add(self, name, html):
        path = self.root / "explainers" / name
        path.write_text(html)
        slugs = sorted(p.stem for p in (self.root / "explainers").glob("*.html"))
        self.sections(("All", slugs))
        return path

    def sections(self, *groups):
        (self.root / "site/sections.json").write_text(
            json.dumps([{"title": t, "summary": "S", "explainers": s} for t, s in groups])
        )

    def test_missing_or_empty_meta_names_file_and_tag(self):
        for html in (page(description=""), page().replace('name="description"', 'name="x"')):
            with self.assertRaisesRegex(BuildError, "bad.html.*description"):
                load(self.add("bad.html", html))

    def test_malformed_date_fails(self):
        with self.assertRaisesRegex(BuildError, "bad.html.*date"):
            load(self.add("bad.html", page(date="2 Jan")))

    def test_metadata_read_after_large_inline_style(self):
        item = load(self.add("big.html", page(title="Big", pad="a" * 2_000_000)))
        self.assertEqual(item.title, "Big")

    def test_output_is_escaped(self):
        self.add("x.html", page(title="A &amp; B | &lt;i&gt; {{count}}"))
        build(self.root)
        index = (self.root / "index.html").read_text()
        self.assertIn("A &amp; B | &lt;i&gt; {{count}}", index)
        self.assertNotIn("<i>", index)
        self.assertIn("A &amp; B | &lt;i&gt;", (self.root / "README.md").read_text())

    def test_hand_drawn_cover_used_when_present(self):
        (self.root / "site/covers").mkdir()
        (self.root / "site/covers/x.svg").write_text('<svg id="drawn"></svg>')
        self.add("x.html", page())
        build(self.root)
        self.assertIn('<svg id="drawn"></svg>', (self.root / "index.html").read_text())

    def test_generated_cover_spells_the_title_escaped(self):
        self.add("x.html", page(title="Attention &lt;b&gt;"))
        build(self.root)
        index = (self.root / "index.html").read_text()
        self.assertIn(">Atte</text>", index)
        self.assertNotIn("<b>", index)

    def test_section_order_wins_and_readme_surroundings_kept(self):
        self.add("old.html", page(title="Old", date="2025-01-01"))
        self.add("new.html", page(title="New"))
        self.sections(("Basics", ["old"]), ("Advanced", ["new"]))
        self.assertEqual([i.title for i in build(self.root)], ["Old", "New"])
        index = (self.root / "index.html").read_text()
        self.assertLess(index.index("Basics"), index.index("Advanced"))
        readme = (self.root / "README.md").read_text()
        self.assertTrue(readme.startswith("intro\n") and readme.endswith("outro\n"))
        self.assertNotIn("old\n", readme)
        self.assertIn("explainers/new.html", readme)

    def test_sections_must_list_each_explainer_exactly_once(self):
        self.add("a.html", page())
        for slugs, message in (([], "a"), (["a", "a"], "a"), (["a", "ghost"], "ghost")):
            self.sections(("All", slugs))
            with self.assertRaisesRegex(BuildError, f"sections.json.*{message}"):
                build(self.root)

    def test_map_numbers_follow_section_order(self):
        (self.root / "site/template.html").write_text("{{map}}")
        (self.root / "site/map.svg").write_text("{{n:b}}={{title:b}}")
        self.add("a.html", page(title="A"))
        self.add("b.html", page(title="B &amp; C"))
        build(self.root)
        self.assertEqual((self.root / "index.html").read_text(), "2=B &amp; C")

    def test_map_naming_unknown_explainer_fails(self):
        (self.root / "site/template.html").write_text("{{map}}")
        (self.root / "site/map.svg").write_text("{{n:ghost}}")
        self.add("a.html", page())
        with self.assertRaisesRegex(BuildError, "ghost"):
            build(self.root)

    def test_scene_count_shown_only_when_known(self):
        self.add("a.html", page() + '<section class="slide x"></section>' * 3)
        self.add("b.html", page())
        build(self.root)
        index = (self.root / "index.html").read_text()
        self.assertEqual(index.count("scenes"), 1)
        self.assertIn("3 scenes", index)

    def test_missing_readme_markers_fails_without_writing(self):
        (self.root / "README.md").write_text("no markers")
        self.add("x.html", page())
        with self.assertRaisesRegex(BuildError, "markers"):
            build(self.root)
        self.assertFalse((self.root / "index.html").exists())
        self.assertEqual((self.root / "README.md").read_text(), "no markers")


if __name__ == "__main__":
    unittest.main()
