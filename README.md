# Hao Wang Personal Homepage

This repository contains a MkDocs-based personal academic homepage.

## Local Preview

```bash
mkdocs serve
```

Then open the printed local URL.

## Build

```bash
mkdocs build --strict --clean
```

The built site is written to `site/`.

## Test

```bash
python3 tests/test_site_build.py
```

The test builds the MkDocs site into `_site_test/` and checks the rendered homepage.

## Updating Publications

Edit `data/publications.json`, keeping entries in the display order you want. Then regenerate:

```bash
python3 scripts/generate_publications.py
```

This rewrites `docs/publications.md` and the "Selected Publications" block in `docs/index.md` (between the `BEGIN/END selected-publications` comments — don't edit that block by hand). The script numbers entries continuously across sections, so the first item is `1`, the next is `2`, and later sections continue from there.

Per-entry fields:

- `title` — omit for manuscripts whose title can't be shown yet; the page shows "Title withheld".
- `selected` — an integer rank; entries with one appear as cards on the homepage, lowest first.
- `image`, `image_alt` — the card's figure (a file under `docs/`, e.g. `assets/img/pubs/lgno-architecture.webp`) and its alt text. Clicking the figure opens it full size.
- `badge` — the venue label on the figure, e.g. `Nature Communications 2026` or `arXiv 2026`.
- `links` — ordered `{"Paper": url, "Code": url}` shown after the Google Scholar link.
- `summary` — two or three sentences shown under the links.
- `scholar` — written by `scripts/update_scholar.py`; don't edit by hand.

The top-level `highlight_author` name is shown in bold in every author list, and `scholar_user` is the Google Scholar profile id.

### Citation counts

Citation counts come from the public Google Scholar profile. The GitHub Actions job in `.github/workflows/update-citations.yml` refreshes them every Monday: it commits only when a count changed, then redeploys the site. You can also start it by hand from the repository's Actions tab ("Update Google Scholar citations" → "Run workflow").

Google Scholar sometimes blocks requests from GitHub's servers. When that happens the run finishes with a warning and nothing changes. You can refresh from your own machine instead, then commit and push:

```bash
python3 scripts/update_scholar.py
python3 scripts/generate_publications.py
```

A paper with no citations on Scholar (or not listed there) shows no "Citations" label.

GitHub pauses scheduled jobs in a repository with no commits for 60 days and emails you first; re-enable it from the Actions tab if that happens.

### Figures

Homepage figures are WebP images about 1200 px wide, exported from the paper PDFs, for example:

```bash
pdftoppm -png -singlefile -scale-to-x 1400 -scale-to-y -1 figure.pdf out
```

then trimmed and saved as WebP (quality ~90).

## Updating the CV

`WangHao_CV.tex` is the source. Rebuild the PDF after editing it:

```bash
latexmk -pdf WangHao_CV.tex
```

`docs/WangHao_CV.pdf` is a symlink to the root `WangHao_CV.pdf`, so the site always serves the latest build at `/WangHao_CV.pdf`. Remember to commit the rebuilt PDF.

## Editing Content

Keep News entries in `docs/index.md` newest first. The homepage shows the first five entries and automatically groups older entries under “Earlier news”. Add new entries at the top without deleting old ones; all entries remain visible when JavaScript is unavailable.

- Main homepage content: `docs/index.md`
- Publications data source: `data/publications.json`
- Generated publications page: `docs/publications.md`
- Research page: `docs/research.md`
- Awards page: `docs/awards.md`
- Profile metadata and navigation: `mkdocs.yml`
- Layout template: `overrides/base.html`
- Site styles: `docs/assets/css/site.css`
- Publication placeholder image: `docs/assets/img/publication-placeholder.svg`

Replace `docs/assets/img/avatar-placeholder.svg` with a personal photo when ready, and update `mkdocs.yml` if the filename changes.
