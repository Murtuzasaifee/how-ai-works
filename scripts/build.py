"""Generate index.html and the README table from the pages in explainers/."""

import json
import re
import sys
from collections import Counter
from dataclasses import dataclass
from datetime import date
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
SITE_URL = "https://murtuzasaifee.github.io/how-ai-works/"
START, END = "<!-- explainers:start -->", "<!-- explainers:end -->"
COVER_WIDTH, COVER_ROWS, PIECE = 400, 3, 4


class BuildError(Exception):
    """A page or the README does not meet the build contract."""


@dataclass(frozen=True)
class Explainer:
    slug: str
    title: str
    description: str
    tags: tuple[str, ...]
    published: date


@dataclass(frozen=True)
class Section:
    title: str
    summary: str
    explainers: tuple[Explainer, ...]


class _HeadParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.title = ""
        self.meta: dict[str, str] = {}
        self._in_title = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "title":
            self._in_title = True
        elif tag == "meta":
            values = dict(attrs)
            if values.get("name"):
                self.meta[values["name"]] = values.get("content") or ""

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title += data


def load(path: Path) -> Explainer:
    text = path.read_text(encoding="utf-8")
    head_end = re.search(r"</head\s*>", text, re.IGNORECASE)
    parser = _HeadParser()
    parser.feed(text[: head_end.start()] if head_end else text)

    def required(label: str, value: str) -> str:
        if not value.strip():
            raise BuildError(f"{path.name}: missing or empty {label}")
        return value.strip()

    title = required("<title>", parser.title)
    description, raw_tags, raw_date = (
        required(f'<meta name="{name}">', parser.meta.get(name, ""))
        for name in ("description", "explainer:tags", "explainer:date")
    )
    tags = tuple(dict.fromkeys(t.strip() for t in raw_tags.split(",") if t.strip()))
    try:
        published = date.fromisoformat(raw_date)
    except ValueError:
        raise BuildError(f"{path.name}: explainer:date must be YYYY-MM-DD, got {raw_date!r}") from None
    return Explainer(path.stem, title, description, tags, published)


def _href(item: Explainer) -> str:
    return f"explainers/{quote(item.slug)}.html"


def _title_cover(title: str) -> str:
    """Fallback art: the title chopped into token-like tiles."""
    pieces = [word[i : i + PIECE] for word in re.findall(r"\w+", title) for i in range(0, len(word), PIECE)]
    tiles, x, row = [], 0, 0
    for index, piece in enumerate(pieces):
        width = 24 + 22 * len(piece)
        if x + width > COVER_WIDTH:
            x, row = 0, row + 1
        if row == COVER_ROWS:
            break
        y = 34 + row * 66
        tiles.append(
            f'<g class="t{index % 3}"><rect x="{40 + x}" y="{y}" width="{width}" height="54" rx="12"/>'
            f'<text x="{40 + x + width / 2:g}" y="{y + 37}">{escape(piece)}</text></g>'
        )
        x += width + 10
    return f'<svg class="title-art" viewBox="0 0 480 260" aria-hidden="true">{"".join(tiles)}</svg>'


def _cover(root: Path, item: Explainer) -> str:
    drawn = root / "site/covers" / f"{item.slug}.svg"
    return drawn.read_text(encoding="utf-8").strip() if drawn.is_file() else _title_cover(item.title)


def _card(root: Path, item: Explainer, number: int, is_new: bool) -> str:
    search = " ".join((item.title, item.description, *item.tags)).lower()
    topics = ", ".join(item.tags)
    return (
        f'<li class="card{" new" if is_new else ""}" data-search="{escape(search)}" data-tags="{escape("|".join(item.tags))}">'
        f'<div class="art">{_cover(root, item)}</div>'
        f'<div><h3><a href="{_href(item)}">{number}. {escape(item.title)}</a></h3>'
        f"<p>{escape(item.description)}</p>"
        f'<small>{escape(topics)}, <time datetime="{item.published.isoformat()}">{item.published:%B %Y}</time></small>'
        '<span class="read" aria-hidden="true">Start reading</span></div></li>'
    )


def _cell(text: str) -> str:
    return " ".join(text.split()).replace("<", "&lt;").replace("|", "\\|")


def _sections(root: Path, items: list[Explainer]) -> list[Section]:
    """Group explainers in reading order. Every explainer must be listed exactly once."""
    config = json.loads((root / "site/sections.json").read_text(encoding="utf-8"))
    listed = Counter(slug for entry in config for slug in entry["explainers"])
    by_slug = {item.slug: item for item in items}
    problems = [
        f"{label}: {', '.join(sorted(slugs))}"
        for label, slugs in (
            ("not listed", by_slug.keys() - listed.keys()),
            ("no such file", listed.keys() - by_slug.keys()),
            ("listed twice", [slug for slug, count in listed.items() if count > 1]),
        )
        if slugs
    ]
    if problems:
        raise BuildError(f"site/sections.json: {'; '.join(problems)}")
    return [
        Section(entry["title"], entry["summary"], tuple(by_slug[slug] for slug in entry["explainers"]))
        for entry in config
    ]


def _render(root: Path, sections: list[Section]) -> str:
    latest = max((i.published for s in sections for i in s.explainers), default=None)
    number, blocks = 0, []
    for section in sections:
        cards = []
        for item in section.explainers:
            number += 1
            cards.append(_card(root, item, number, item.published == latest))
        blocks.append(
            f'<section class="part"><h2>{escape(section.title)}</h2><p>{escape(section.summary)}</p>\n'
            f"<ul>\n{chr(10).join(cards)}\n</ul></section>"
        )
    return "\n".join(blocks)


def _table(sections: list[Section]) -> str:
    blocks, number = [], 0
    for section in sections:
        rows = [f"### {_cell(section.title)}", "", "| # | Explainer | What you will learn |", "|---|---|---|"]
        for item in section.explainers:
            number += 1
            rows.append(f"| {number} | [{_cell(item.title)}]({SITE_URL}{_href(item)}) | {_cell(item.description)} |")
        blocks.append("\n".join(rows))
    return "\n\n".join(blocks)


def build(root: Path) -> list[Explainer]:
    items = [load(path) for path in sorted((root / "explainers").glob("*.html"))]
    sections = _sections(root, items)
    items = [item for section in sections for item in section.explainers]
    readme_path = root / "README.md"
    readme = readme_path.read_text(encoding="utf-8")
    before, found_start, rest = readme.partition(START)
    _, found_end, after = rest.partition(END)
    if not (found_start and found_end):
        raise BuildError(f"README.md: missing {START} / {END} markers")

    tag_counts = Counter(tag for item in items for tag in item.tags)
    values = {
        "count": str(len(items)),
        "filters": "".join(
            f'<li><button type="button" data-tag="{escape(tag)}" aria-pressed="false">'
            f"{escape(tag)}<span>{tag_counts[tag]}</span></button></li>"
            for tag in sorted(tag_counts, key=str.lower)
        ),
        "cards": _render(root, sections),
    }
    template = (root / "site/template.html").read_text(encoding="utf-8")
    index = re.sub(r"\{\{(count|filters|cards)\}\}", lambda m: values[m[1]], template)

    (root / "index.html").write_text(index, encoding="utf-8")
    readme_path.write_text(f"{before}{START}\n{_table(sections)}\n{END}{after}", encoding="utf-8")
    return items


if __name__ == "__main__":
    try:
        built = build(ROOT)
    except BuildError as error:
        sys.exit(f"build failed: {error}")
    print(f"built index.html and README.md from {len(built)} explainers")
