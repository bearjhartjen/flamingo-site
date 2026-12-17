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
- Daily word list: data/words.txt (approved words, one per line; {{NEXUS}} picks today's ET date's word). The home page also updates the word in the browser at ET midnight, and the gh-pages workflow rebuilds twice daily around ET midnight, so the rotation is automatic even with JavaScript off or a delayed cron run.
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
./scripts/ci.sh                     # full portable check (same as GitHub Actions)
python3 scripts/build.py --check    # build to a temp dir and verify; no source write-back
python3 scripts/build.py            # build data/ -> site/
python3 scripts/check_site.py       # committed site/ must match a fresh offline build
```

`--no-write-back --no-auto-translate` builds offline and deterministically
(translations already stored in `data/i18n/`). `--date YYYY-MM-DD` fixes the
daily-word day; `--today YYYY-MM-DD` fixes "today" for events, polls and the
dirty timestamp so an older commit can be rebuilt byte-for-byte on any day.
Each build writes `site/build-info.json` with the two dates it used, so
`scripts/check_site.py` reproduces and verifies the committed `site/` even in
a copy with no `.git` directory; output uses LF newlines and ET dates
regardless of the host's timezone.

### Any machine, every commit

`./scripts/ci.sh` is the single source of truth for verification. It runs:
compile check, required data checks, unit tests (`tests/`), a clean-environment
offline build with an empty `HOME`, `build.py --check`, committed-site sync
(`scripts/check_site.py`) and the ledger privacy check. GitHub Actions'
`Verify` workflow calls it on every push/PR and uploads the built site as a
per-commit artifact. Building, verifying and publishing use Python 3 stdlib
and git only - no local hooks, Desktop files, passphrase, network or
machine-specific paths.

Local hooks (`.githooks/`) are an optional convenience, not required.

## Local preview (before pushing)

`launch.sh` builds and serves the full generated site locally from any checkout
(it resolves the repo root from its own location; log goes to
`${XDG_STATE_HOME:-~/.local/state}/flamingo-site-preview.log`):

1. Runs `python3 scripts/build.py`.
2. Serves `site/` on loopback only: `http://127.0.0.1:8768/`.
3. Opens a browser window.

Run from the repo root:

```sh
./launch.sh
```

Optional on this machine: the desktop launcher `~/Desktop/Flamingo Site Preview.desktop` runs `~/.local/bin/flamingo-site-preview` (same preview function). It is not needed to build, verify or publish.

## Local editor (existing tool)

`edit.py` is the local loopback editor/builder UI:

```sh
python3 edit.py            # serves on 127.0.0.1:8767
python3 edit.py --no-open  # serve without opening a browser
```

It is separate from the static preview flow.

## Publish

- Review changes, then commit/push via SourceGit (agent does not commit/push).
- GitHub Actions publishes the built `site/` to `gh-pages` on every push to
  `main` and on a daily schedule; it builds offline from source on
  `ubuntu-latest`, so no developer machine is involved.

## Constraints

- Builder scripts are stdlib Python.
- Do not commit secrets or local key material.
- Product renders may be embedded from other repositories to reduce storage in this repo.
