<p align="center">
  <a href="https://murtuzasaifee.github.io/how-ai-works/">
    <img src="assets/banner.svg" alt="How AI Works: visual, step-by-step explainers, one idea at a time" width="100%">
  </a>
</p>

<p align="center">
  <a href="https://github.com/Murtuzasaifee/how-ai-works/actions/workflows/pages.yml"><img src="https://github.com/Murtuzasaifee/how-ai-works/actions/workflows/pages.yml/badge.svg" alt="Deploy status"></a>
</p>

<p align="center">
  <b><a href="https://murtuzasaifee.github.io/how-ai-works/">Open the live site</a></b>
</p>

Visual, step-by-step explainers on AI and language models. Each one is a single HTML page that runs in the browser with nothing to install.

## Explainers

<!-- explainers:start -->
| Explainer | What you will learn | Topics |
|---|---|---|
| [KV Cache · Deep Dive](https://murtuzasaifee.github.io/how-ai-works/explainers/kv-cache.html) | How language models avoid repeating work: what the KV cache stores, how much GPU memory it takes, and how serving systems manage it. | LLM inference, GPU memory |
| [Tokenization & BPE Explained](https://murtuzasaifee.github.io/how-ai-works/explainers/tokenization-bpe.html) | How text becomes token IDs: characters, words and subwords, then byte pair encoding trained one merge at a time. | Language models, Tokenization |
<!-- explainers:end -->

Inside an explainer: `→` or `Space` moves forward, `←` goes back, `F` toggles full screen.

## Add an explainer

1. Put a self-contained HTML file in `explainers/`. The file name becomes the URL, so use lowercase words and hyphens, for example `explainers/attention.html`.
2. Add these to its `<head>`:

   ```html
   <title>Attention, Explained</title>
   <meta name="description" content="One sentence on what the reader will learn.">
   <meta name="explainer:tags" content="Language models, Transformers">
   <meta name="explainer:date" content="2027-01-15">
   ```

3. Optional: draw card art in `site/covers/<file-name>.svg` with `viewBox="0 0 240 140"`. Without it, the card shows the title as token tiles.

4. Build and preview:

   ```bash
   python3 scripts/build.py
   python3 -m http.server 8000   # then open http://localhost:8000
   ```

5. Commit and push to `master`. GitHub Actions tests, builds and publishes the site.

The build fails, naming the file, if any of those four fields is missing. The explainer table above and `index.html` are generated, so edit `site/template.html` to change the landing page.

## Project layout

```text
explainers/          one HTML file per topic
site/template.html   landing page design
site/covers/         optional card art per explainer
scripts/build.py     generates index.html and the table above
tests/               build script tests
.github/workflows/   deploy to GitHub Pages
```

Requires Python 3.11 or newer. No third-party packages.
