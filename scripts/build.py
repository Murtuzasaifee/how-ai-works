"""Generate index.html and the README table from the pages in explainers/."""

import hashlib
import re
import sys
from dataclasses import dataclass
from datetime import date
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
SITE_URL = "https://murtuzasaifee.github.io/topic_explainers/"
START, END = "<!-- explainers:start -->", "<!-- explainers:end -->"
COVER_COLUMNS, COVER_ROWS = 16, 6


class BuildError(Exception):
    """A page or the README does not meet the build contract."""


@dataclass(frozen=True)
class Explainer:
    slug: str
    title: str
    description: str
    tags: tuple[str, ...]
    published: date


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


def _cover(slug: str) -> str:
    """Block pattern unique to each page, stable between builds."""
    digest = hashlib.shake_256(slug.encode()).digest(COVER_COLUMNS * COVER_ROWS)
    cells = []
    for index in range(COVER_COLUMNS * COVER_ROWS):
        row, column = divmod(index, COVER_COLUMNS)
        # Denser toward the right, like a cache or merge table filling up.
        if digest[index] > 235 - column * 11:
            tone = "c" if digest[index] % 9 == 0 else "b" if digest[index] % 3 == 0 else "a"
            cells.append(f'<rect class="{tone}" x="{column * 20}" y="{row * 20}" width="16" height="16" rx="3"/>')
        else:
            cells.append(f'<rect x="{column * 20}" y="{row * 20}" width="16" height="16" rx="3"/>')
    return (
        f'<svg class="cover" viewBox="-12 -12 {COVER_COLUMNS * 20 + 20} {COVER_ROWS * 20 + 20}" '
        f'preserveAspectRatio="xMidYMid slice" aria-hidden="true">{"".join(cells)}</svg>'
    )


def _card(item: Explainer) -> str:
    tags = "".join(f"<li>{escape(tag)}</li>" for tag in item.tags)
    search = " ".join((item.title, item.description, *item.tags)).lower()
    return (
        f'<li class="card" data-search="{escape(search)}" data-tags="{escape("|".join(item.tags))}">'
        f"{_cover(item.slug)}"
        f'<div class="body"><h3><a href="{_href(item)}">{escape(item.title)}</a></h3>'
        f"<p>{escape(item.description)}</p>"
        f'<ul class="tags">{tags}</ul>'
        f'<time datetime="{item.published.isoformat()}">{item.published:%d %b %Y}</time></div></li>'
    )


def _cell(text: str) -> str:
    return " ".join(text.split()).replace("<", "&lt;").replace("|", "\\|")


def _table(items: list[Explainer]) -> str:
    rows = ["| Explainer | What you will learn | Topics |", "|---|---|---|"]
    rows += [
        f"| [{_cell(i.title)}]({SITE_URL}{_href(i)}) | {_cell(i.description)} | {_cell(', '.join(i.tags))} |"
        for i in items
    ]
    return "\n".join(rows)


def build(root: Path) -> list[Explainer]:
    items = sorted(
        (load(path) for path in (root / "explainers").glob("*.html")),
        key=lambda i: (-i.published.toordinal(), i.title.lower()),
    )
    readme_path = root / "README.md"
    readme = readme_path.read_text(encoding="utf-8")
    before, found_start, rest = readme.partition(START)
    _, found_end, after = rest.partition(END)
    if not (found_start and found_end):
        raise BuildError(f"README.md: missing {START} / {END} markers")

    all_tags = sorted({tag for item in items for tag in item.tags}, key=str.lower)
    values = {
        "count": f"{len(items)} explainer{'' if len(items) == 1 else 's'}",
        "filters": "".join(
            f'<button type="button" data-tag="{escape(t)}" aria-pressed="false">{escape(t)}</button>'
            for t in all_tags
        ),
        "cards": "\n".join(_card(item) for item in items),
    }
    template = (root / "site/template.html").read_text(encoding="utf-8")
    index = re.sub(r"\{\{(count|filters|cards)\}\}", lambda m: values[m[1]], template)

    (root / "index.html").write_text(index, encoding="utf-8")
    readme_path.write_text(f"{before}{START}\n{_table(items)}\n{END}{after}", encoding="utf-8")
    return items


if __name__ == "__main__":
    try:
        built = build(ROOT)
    except BuildError as error:
        sys.exit(f"build failed: {error}")
    print(f"built index.html and README.md from {len(built)} explainers")
