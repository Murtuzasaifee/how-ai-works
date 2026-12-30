# Agent guide

How AI Works is a static site of self-contained HTML explainers, published at
https://murtuzasaifee.github.io/how-ai-works/.

## Add an explainer

1. Create `explainers/<slug>.html`. Use lowercase words and hyphens; the slug is the public URL.
2. Keep the page self-contained: inline its CSS, JavaScript and images. Only what the build
   puts in `_site/` is published, so links to other repo folders break. Web fonts from a CDN are fine.
3. Add these inside `<head>`. All four are required:

   ```html
   <title>Attention, Explained</title>
   <meta name="description" content="One sentence on what the reader will learn.">
   <meta name="explainer:tags" content="Language models, Transformers">
   <meta name="explainer:date" content="2027-01-15">
   ```

   Reuse existing tags where they fit; each new tag adds a topic to the sidebar.
4. Draw card art in `site/covers/<slug>.svg` (recommended). Without it the card shows the title as tiles.
   - `viewBox="0 0 240 140"`, `aria-hidden="true"`, a simple line diagram of the core idea.
   - Colors: `currentColor`, `var(--accent)`, `var(--on-accent)` only, so both themes work.
   - The SVG is inlined into `index.html`: no `id` attributes or `<style>` rules that could collide.
   - Match the style of `site/covers/kv-cache.svg`.
5. Add the slug to `site/sections.json`, at its place in the reading order. The build fails if an
   explainer is missing or listed twice.
6. Build, test and preview:

   ```bash
   python3 scripts/build.py
   python3 -m unittest discover -s tests
   python3 -m http.server 8000 --directory _site
   ```

7. Add a 1200×675 screenshot of the title slide as `assets/preview-<slug>.png`. The build puts it in
   the README and uses it as the picture for shared links.
   If the topic is a part of a language model, also give it a place in the drawing, `site/map.svg`:
   a `<g id="map-...">` in `<defs>`, then an `<a class="stop">` in both the `wide` and `tall` versions.
   Use `{{n:<slug>}}` and `{{title:<slug>}}` so numbers follow `site/sections.json`, and add the slug
   to `route` in `site/template.html`.
8. Add the new terms to `site/glossary.json`: term, a definition in one or two plain sentences, and the
   slug of the explainer that covers it.
9. Check the card on the home page and click through the new explainer, at desktop and phone width.
10. Commit the explainer, its cover, its preview image, `site/sections.json`, `site/glossary.json`,
   `index.html`, `glossary.html` and `README.md` together. Pushing to `master` deploys.

## Rules

- When replacing an existing explainer with a new version, keep its three `<meta>` tags and retake
  its preview image.
- `README.md` is public-facing. Keep contributor and setup instructions here, not there.
- The build writes the published site to `_site/` (not committed). There it adds to every explainer the
  "All explainers" and "Next" links and the tags for link previews. Do not put these in the source files.
- `site/base.css` holds the colors and sidebar shared by the home page and the glossary.
- `index.html`, `glossary.html` and the listing between the `explainers:start` / `explainers:end` markers in `README.md`
  are generated. Never edit them by hand; edit `site/template.html`, `site/glossary.html`,
  `site/glossary.json` or `scripts/build.py`, then build.
- The build script uses the Python standard library only (3.11 or newer). Add a test in `tests/`
  for any change to it.
- The landing page is a sidebar plus one large drawing of a language model whose parts link to the
  explainers. Neutral surfaces, one dark red accent, IBM Plex Sans. Do not restyle it unless asked.
- `assets/banner-light.svg` and `assets/banner-dark.svg` show the same drawing in the README. Update
  both when the drawing changes, and keep `site/share.html` in line with it.
- `site/share.html` is the picture shown when the home page or glossary is shared. Screenshot it at
  1200×630 to `assets/share.png`. Keep its text large: feeds show it at about half size.
- `docs/` holds local planning notes. Do not commit it.
