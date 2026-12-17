# Site operating methods

This repository contains the source and generated output for https://flamingoandcactus.com.

## Source of truth

- Edit `data/`, `scripts/`, and repo docs as needed.
- Do not hand-edit generated files in `site/`. `site/` is produced by the builder.

## Design system

The site's look, tokens, components and the instructions for adding a page
or section live in `STYLE.md`. Change the shared stylesheet in
`scripts/build.py` (the `CSS` constant), never a generated file in `site/`.

## Content model

Page content is stored in `data/pages/`, exactly one file per page slug:

- `data/pages/<slug>.md` — Markdown source for page text/content.
- `data/pages/<slug>.html` — HTML fragment source for pages that need hand-shaped markup.
- Daily word list: data/words.txt (approved words, one per line; {{NEXUS}} picks today's).
- Language dictionaries: `data/i18n/<lang>.json` (copied to `site/assets/i18n/`). Normal builds extract new visible English text from the built pages, translate missing keys automatically through the free MyMemory endpoint, and write them back to `data/i18n/`; `--no-write-back` keeps new translations in the build output only. Use `--no-auto-translate` for offline builds; failures leave new strings in English without failing the build.
- LLMs index: generated as `site/llms.txt` from the public entries in `data/site.json`; linked in the footer left of RSS.

The build fails loudly if a slug has both `<slug>.md` and `<slug>.html`, so an
edit can never be silently ignored in favour of the other file.

Editing convention:
- Large text blocks: edit the page `.md` file.
- Layout, positioning, and small UI text: handled by AI/maintainer changes in `scripts/build.py`, `scripts/page_extras.py`, or page HTML when required.
- Site settings, page list, navigation: `data/site.json`.
- Contact form config: `data/form.json`.
- Calendar data: `data/calendar.json`.
- Ledger source: `data/The Flank.md` (synced from `~/Desktop/The Flank.md`).
- Uploads/images: `assets/uploads/` (published to `site/uploads/`).

Build behavior:
- `scripts/build.py` renders Markdown to HTML (`md_to_html`), then passes the
  result through the same sanitizer used for HTML sources.
- Supported Markdown: headings, paragraphs, unordered/ordered lists,
  blockquotes, horizontal rules, fenced code, inline code/bold/italic, links
  and images. Raw HTML blocks pass through so hand-shaped markup and builder
  placeholders keep working; the sanitizer still runs last.
- HTML sources are sanitized; on normal builds the builder may write sanitized
  HTML back to `.html` source files. `.md` sources are never overwritten.
- Builder placeholders (for example `[contact form]`, `[event calendar]`,
  `[github-stats:...]`, `{{NEXUS}}`) are expanded during build.
- `--check` builds the whole site to a temp directory and asserts the important
  content survived (including the DEV-Brain order button), so a broken Markdown
  edit cannot publish silently.

## Build

```sh
python3 scripts/build.py --check   # build to a temp dir and verify; no source write-back
python3 scripts/build.py           # build data/ -> site/
```

`--check` must pass before publishing.

## Local preview (before pushing)

`launch.sh` builds and serves the full generated site locally:

1. Runs `python3 scripts/build.py`.
2. Serves `site/` on loopback only: `http://127.0.0.1:8768/`.
3. Opens a browser window.

Run from the repo root:

```sh
./launch.sh
```

On this machine, the desktop launcher `~/Desktop/Flamingo Site Preview.desktop` runs `~/.local/bin/flamingo-site-preview` (same preview function).

## Local editor (existing tool)

`edit.py` is the local loopback editor/builder UI:

```sh
python3 edit.py            # serves on 127.0.0.1:8767
python3 edit.py --no-open  # serve without opening a browser
```

It is separate from the static preview flow.

## Publish

- Review changes, then commit/push via SourceGit (agent does not commit/push).
- `gh-pages` publishes the built `site/`.

## Constraints

- Builder scripts are stdlib Python.
- Do not commit secrets or local key material.
- Product renders may be embedded from other repositories to reduce storage in this repo.
