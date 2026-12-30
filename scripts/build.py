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
    scenes: int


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
    scenes = len(re.findall(r'<section[^>]*class="slide\b', text))
    return Explainer(path.stem, title, description, tags, published, scenes)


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


def _card(root: Path, item: Explainer, number: int) -> str:
    search = " ".join((item.title, item.description, *item.tags)).lower()
    scenes = f"<span>{item.scenes} scenes</span>" if item.scenes else ""
    return (
        f'<li class="card" data-slug="{escape(item.slug)}" data-search="{escape(search)}" '
        f'data-tags="{escape("|".join(item.tags))}"><span class="step">{number}</span>'
        f'<div class="art">{_cover(root, item)}</div>'
        f'<div><h3><a href="{_href(item)}">{escape(item.title)}</a></h3>'
        f"<p>{escape(item.description)}</p>"
        f"<small>{scenes}<span>{escape(', '.join(item.tags))}</span></small></div></li>"
    )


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
    number, blocks = 0, []
    for section in sections:
        cards = []
        for item in section.explainers:
            number += 1
            cards.append(_card(root, item, number))
        blocks.append(
            f'<section class="part"><h2>{escape(section.title)}</h2><p>{escape(section.summary)}</p>\n'
            f"<ul>\n{chr(10).join(cards)}\n</ul></section>"
        )
    return "\n".join(blocks)


def _table(root: Path, sections: list[Section]) -> str:
    """README listing. HTML tables, because Markdown ones cannot size the pictures."""
    blocks, number = [], 0
    for section in sections:
        rows = []
        for item in section.explainers:
            number += 1
            url, title = f"{SITE_URL}{_href(item)}", escape(item.title)
            preview = f"assets/preview-{item.slug}.png"
            picture = (
                f'<a href="{url}"><img src="{quote(preview)}" alt="{title}" width="340"></a>'
                if (root / preview).is_file()
                else ""
            )
            scenes = f"<br><br><sub>{item.scenes} scenes</sub>" if item.scenes else ""
            rows.append(
                f'<tr><td width="360">{picture}</td>\n'
                f'<td><b>{number}. <a href="{url}">{title}</a></b><br><br>{escape(item.description)}{scenes}</td></tr>'
            )
        body = "\n".join(rows)
        blocks.append(f"### {escape(section.title)}\n\n{escape(section.summary)}\n\n<table>\n{body}\n</table>")
    return "\n\n".join(blocks)


def _fill_map(text: str, items: list[Explainer]) -> str:
    """Resolve {{n:slug}} and {{title:slug}} so the drawing follows the reading order."""
    known = {item.slug: (str(number), escape(item.title)) for number, item in enumerate(items, 1)}

    def value(match: re.Match[str]) -> str:
        if match[2] not in known:
            raise BuildError(f"site/map.svg: unknown explainer {match[2]!r}")
        return known[match[2]][match[1] == "title"]

    return re.sub(r"\{\{(n|title):([^}]+)\}\}", value, text)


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
    map_path = root / "site/map.svg"
    values["map"] = _fill_map(map_path.read_text(encoding="utf-8"), items) if map_path.is_file() else ""
    template = (root / "site/template.html").read_text(encoding="utf-8")
    index = re.sub(r"\{\{(count|filters|cards|map)\}\}", lambda m: values[m[1]], template)

    (root / "index.html").write_text(index, encoding="utf-8")
    readme_path.write_text(f"{before}{START}\n{_table(root, sections)}\n{END}{after}", encoding="utf-8")
    return items


if __name__ == "__main__":
    try:
        built = build(ROOT)
    except BuildError as error:
        sys.exit(f"build failed: {error}")
    print(f"built index.html and README.md from {len(built)} explainers")
