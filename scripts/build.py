"""Generate index.html, glossary.html and the README listing, and assemble the site in _site/."""

import json
import re
import shutil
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
# Colors come from the deck's own rail variables. On an upright phone the rail is full, so the links go to the top.
LINK_STYLE = """
.site-home,.site-next{position:absolute;top:50%;transform:translateY(-50%);display:flex;align-items:center;gap:8px;min-height:40px;max-width:28vw;color:var(--railInk,inherit);font-size:14px;line-height:1.2;text-decoration:none;white-space:nowrap}
.site-home{left:20px}.site-next{right:20px}
.site-home span,.site-next span{overflow:hidden;text-overflow:ellipsis}
.site-home::before{content:"\\2039"/"";font-size:22px}.site-next::after{content:"\\203A"/"";font-size:22px}
.site-home:hover span,.site-next:hover span{text-decoration:underline}
.site-home:focus-visible,.site-next:focus-visible{outline:2px solid currentColor;outline-offset:4px;border-radius:4px}
.site-bar{position:fixed;inset:auto 0 0;height:48px;background:Canvas;color:CanvasText;border-top:1px solid GrayText;font-family:system-ui,sans-serif;z-index:9}
@media (max-width:900px){#dots{display:none}.site-home,.site-next{max-width:26vw;font-size:12px;white-space:normal}}
@media (max-width:900px) and (orientation:portrait){#rail .site-home,#rail .site-next{position:fixed;top:calc(8px + env(safe-area-inset-top,0px));transform:none;max-width:46vw;font-size:14px}}
@media print{.site-bar{display:none}}
"""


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

    @property
    def name(self) -> str:
        """The title without its suffix: "KV Cache · Deep Dive" becomes "KV Cache"."""
        return re.split(r" · |: | Explained$", self.title)[0]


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
            self._in_title = not self.title  # later ones belong to inline SVGs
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


def _fill(template: Path, values: dict[str, str]) -> str:
    pattern = r"\{\{(" + "|".join(values) + r")\}\}"
    return re.sub(pattern, lambda match: values[match[1]], template.read_text(encoding="utf-8"))


def _glossary(root: Path, items: list[Explainer]) -> dict[str, str]:
    """Fill values for site/glossary.html."""
    terms = json.loads((root / "site/glossary.json").read_text(encoding="utf-8"))
    by_slug = {item.slug: item for item in items}
    rows, anchors = [], set()
    for entry in sorted(terms, key=lambda entry: entry["term"].lower()):
        term, item = entry["term"], by_slug.get(entry["explainer"])
        if item is None:
            raise BuildError(f"site/glossary.json: {term!r} names unknown explainer {entry['explainer']!r}")
        anchor = re.sub(r"[^a-z0-9]+", "-", term.split(" (")[0].lower()).strip("-")
        if anchor in anchors:
            raise BuildError(f"site/glossary.json: {term!r} is listed twice")
        anchors.add(anchor)
        rows.append(
            f'<div class="term" id="{anchor}"><dt>{escape(term)}</dt><dd>{escape(entry["definition"])}<br>'
            f'<a href="{_href(item)}">See it in {escape(item.name)}</a></dd></div>'
        )
    return {"count": str(len(rows)), "terms": "\n".join(rows)}


def _share_tags(root: Path, item: Explainer) -> str:
    """Link preview tags, so a shared link shows the title slide."""
    tags = {
        "og:type": "article",
        "og:site_name": "How AI Works",
        "og:title": item.title,
        "og:description": item.description,
        "og:url": f"{SITE_URL}{_href(item)}",
    }
    preview = f"assets/preview-{item.slug}.png"
    if (root / preview).is_file():
        tags |= {
            "og:image": f"{SITE_URL}{quote(preview)}",
            "og:image:width": "1200",
            "og:image:height": "675",
            "og:image:alt": f"Title slide of {item.title}",
        }
    lines = [f'<meta property="{name}" content="{escape(value)}">' for name, value in tags.items()]
    return "\n".join([*lines, '<meta name="twitter:card" content="summary_large_image">', ""])


def _links(item: Explainer, following: Explainer | None) -> str:
    """Links home and onward, plus the script that records the explainer as opened."""
    onward = (
        f'<a class="site-next" href="{quote(following.slug)}.html"><span>Next: {escape(following.name)}</span></a>'
        if following
        else '<a class="site-next" href="../glossary.html"><span>Glossary</span></a>'
    )
    slug = json.dumps(item.slug)
    return (
        f'<a class="site-home" href="../index.html"><span>All explainers</span></a>{onward}<style>{LINK_STYLE}</style>'
        "<script>try{const o=new Set(JSON.parse(localStorage.getItem('opened'))||[]);"
        f"o.add({slug});localStorage.setItem('opened',JSON.stringify([...o]))}}catch{{}}"
        # A deck with an unclosed <div> has its rail inside the slide, dark on dark. Lift it out.
        "addEventListener('DOMContentLoaded',()=>{const r=document.querySelector('#stage #rail');r&&document.body.append(r)})</script>"
    )


def _published_page(root: Path, item: Explainer, following: Explainer | None) -> str:
    """The explainer as it goes online. The file in explainers/ is never changed."""
    text = (root / "explainers" / f"{item.slug}.html").read_text(encoding="utf-8")
    # load() guarantees a title; </head> is optional in HTML and some decks leave it out.
    title_end = re.search(r"</title\s*>", text, re.IGNORECASE).end()
    text = f"{text[:title_end]}\n{_share_tags(root, item)}{text[title_end:]}"
    links = _links(item, following)
    rail = re.search(r'<nav id="rail"[^>]*>', text)
    if rail:
        return text[: rail.end()] + links + text[rail.end() :]
    return f'{text}\n<nav class="site-bar" aria-label="Site">{links}</nav>\n'


def _publish(root: Path, items: list[Explainer]) -> None:
    site = root / "_site"
    pages = {
        item.slug: _published_page(root, item, following)
        for item, following in zip(items, [*items[1:], None], strict=True)
    }
    shutil.rmtree(site, ignore_errors=True)
    (site / "explainers").mkdir(parents=True)
    (site / "assets").mkdir()
    for slug, page in pages.items():
        (site / "explainers" / f"{slug}.html").write_text(page, encoding="utf-8")
    for name in ("index.html", "glossary.html"):
        shutil.copy(root / name, site / name)
    for image in (root / "assets").glob("*.png"):
        shutil.copy(image, site / "assets" / image.name)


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
    base = (root / "site/base.css").read_text(encoding="utf-8").strip()
    index = _fill(root / "site/template.html", {**values, "base": base})
    glossary = _fill(root / "site/glossary.html", {**_glossary(root, items), "base": base})

    (root / "index.html").write_text(index, encoding="utf-8")
    (root / "glossary.html").write_text(glossary, encoding="utf-8")
    readme_path.write_text(f"{before}{START}\n{_table(root, sections)}\n{END}{after}", encoding="utf-8")
    _publish(root, items)
    return items


if __name__ == "__main__":
    try:
        built = build(ROOT)
    except BuildError as error:
        sys.exit(f"build failed: {error}")
    print(f"built index.html, glossary.html, README.md and _site/ from {len(built)} explainers")
