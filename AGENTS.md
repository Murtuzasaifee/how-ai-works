# Agent guide

How AI Works is a static site of self-contained HTML explainers, published at
https://murtuzasaifee.github.io/how-ai-works/.

## Add an explainer

1. Create `explainers/<slug>.html`. Use lowercase words and hyphens; the slug is the public URL.
2. Keep the page self-contained: inline its CSS, JavaScript and images. Only `index.html` and
   `explainers/` are published, so links to other repo folders break. Web fonts from a CDN are fine.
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
   python3 -m http.server 8000
   ```

7. Add a 1200×675 screenshot of the title slide as `assets/preview-<slug>.png` and link it under
   "A look inside" in `README.md`.
8. Check the card on the home page and click through the new explainer, at desktop and phone width.
9. Commit the explainer, its cover, its preview image, `site/sections.json`, `index.html` and `README.md` together. Pushing to `master` deploys.

## Rules

- When replacing an existing explainer with a new version, keep its three `<meta>` tags and retake
  its preview image.
- `README.md` is public-facing. Keep contributor and setup instructions here, not there.
- `index.html` and the table between the `explainers:start` / `explainers:end` markers in `README.md`
  are generated. Never edit them by hand; edit `site/template.html` or `scripts/build.py`, then build.
- The build script uses the Python standard library only (3.11 or newer). Add a test in `tests/`
  for any change to it.
- The landing page uses the sidebar "library" design: neutral surfaces, one dark red accent,
  IBM Plex Sans. Do not restyle it unless asked.
- `docs/` holds local planning notes. Do not commit it.
