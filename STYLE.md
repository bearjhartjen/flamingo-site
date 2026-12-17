# Site style and reproduction guide

The Flamingo & Cactus site is a monospaced, ruled, editorial-index design:
one fixed-width voice, hairline rules, square corners, a two-tone palette,
and exactly one accent colour per theme. The logo is centred at the top of
every page. Nothing is decorative for its own sake; the structure is the
decoration.

This file is the reference for reproducing the look and for adding pages
and sections without breaking it.

## Where the style lives

| Piece | File | Notes |
| --- | --- | --- |
| Main stylesheet | `scripts/build.py`, the `CSS` constant | Minified into `site/assets/site.css` on every build |
| Poll styles | `scripts/build.py`, `POLLS_CSS` | Injected only where `[poll list]` is used |
| Page shell | `scripts/build.py`, `render_page()` | Masthead, menu, footer, head metadata |
| Page bodies | `data/pages/<slug>.html` or `.md` | Content only; the shell is generated |
| Site settings | `data/site.json` | Title, tagline, themes, page list, giscus |
| Ledger | `data/The Flank.md` | The Flank keeps its own separate look |
| Standalone order guide | `data/lamoka1-dev-brain-order.html` | Copied to the site as-is, with its own inline CSS |
| Logo source | `assets/logo.png` (copy of `Flamingoncactuslogo/assets/logo.png`) | Same bytes as the logo repository |

Never edit anything in `site/`: it is generated. Edit `data/`, `scripts/`
or `assets/` and rebuild.

## Build, preview, publish

```sh
sh scripts/ci.sh                    # full portable check (same as GitHub Actions)
python3 scripts/build.py --check    # verify: builds to a temp dir, runs content checks
python3 scripts/build.py            # build data/ -> site/
./launch.sh                         # build, serve http://127.0.0.1:8768/, open a browser
```

`sh scripts/ci.sh` must pass before publishing (it includes `--check`). `site/`
is published to the `gh-pages` branch by `.github/workflows/gh-pages.yml` on
every push to `main` (and once a day, because the events calendar depends on
today's date); that workflow verifies first and builds offline on
`ubuntu-latest`. `site/CNAME` carries `flamingoandcactus.com`.

## Design tokens

Defined once at the top of the `CSS` constant and consumed everywhere.

### Type

```css
--mono: ui-monospace, "SFMono-Regular", "SF Mono", "Cascadia Mono",
  "JetBrains Mono", "IBM Plex Mono", "Noto Sans Mono", "Liberation Mono",
  Menlo, Consolas, monospace;
```

- One family for everything on the main-site pages and the order guide:
  headings, body, labels, tables, forms, code. The Flank ledger keeps its
  own serif stylesheet by design.
- Ligatures are off (`font-variant-ligatures: none`).
- Base body: `16px / 1.65`; prose is capped at `68ch` (`68ch`-`72ch` is the
  readable range for mono). Mobile body is `15px`.
- Scale in use: `9px` micro-labels, `10-11px` uppercase labels and table
  heads, `12.5-13px` metadata, `15.5px` body, `18px` large, `24px` huge,
  `31px` giant, display `h2` `clamp(1.5rem, 6vw, 3.4rem)`, page `h1`
  `clamp(1.8rem, 4.6vw, 2.9rem)`, masthead `h1`
  `clamp(2rem, 6vw, 3.8rem)` (`clamp(1.7rem, 8.5vw, 2.4rem)` on phones),
  masthead `.sitetitle` `clamp(1.15rem, 2.6vw, 1.6rem)`.
- Uppercase is for labels, navigation, section heads and buttons only.
  Paragraphs keep their normal case.
- Section heads (`.sec`) are forced onto one scale with `!important`, so an
  inline `font-size` left in an old page source cannot break the rhythm.
  Do not add inline sizes to `.sec` headings.
- Labels use `letter-spacing: .12em-.16em`; section heads `.04em`,
  masthead and page `h1` slightly tight (`-.01em` to `-.005em`).

### Colour

Five themes, each a full palette. Every colour in a component comes from a
variable, so a theme never needs per-component overrides.

| Variable | Classic White | Classic Black | Cyber | Amber | Hotdog Stand |
| --- | --- | --- | --- | --- | --- |
| `--paper` | `#f4f2ea` | `#101110` | `#0a0e18` | `#0f0a02` | `#e8f0f8` |
| `--paper2` | `#eae7db` | `#181a17` | `#121b2b` | `#181005` | `#d9e6f2` |
| `--ink` | `#14140f` | `#e8e5da` | `#d6e4ec` | `#ffd166` | `#0d2a4a` |
| `--ink2` | `#2e2d26` | `#c9c6ba` | `#b6c7d6` | `#f4b94d` | `#1e3c60` |
| `--muted` | `#646156` | `#9c998e` | `#95a8bc` | `#c99a4d` | `#46617e` |
| `--faint` | `#666353` | `#918e83` | `#8b9db1` | `#a67a3d` | `#4d6881` |
| `--rule` | `#c7c3b4` | `#33362c` | `#22304a` | `#4a3010` | `#a9c1d8` |
| `--rule2` | `#dedacd` | `#22251e` | `#161f2e` | `#2e1c07` | `#c4d6e6` |
| `--link` | `#1d5c43` | `#8ccfa6` | `#74dcf5` | `#ffb454` | `#0b4f8a` |
| `--accent` | `#a93545` | `#e58a96` | `#ff3d95` | `#ff7a5c` | `#b23a4a` |
| `--gold` | `#7a5c0e` | `#c9a44a` | `#ffc46b` | `#ffc855` | `#8a5a12` |
| `--plate` | `#14140f` | `#080908` | `#04060a` | `#070501` | `#0d2a4a` |
| `--plate-ink` | `#f4f2ea` | `#e8e5da` | `#cfe2ee` | `#ffd166` | `#e8f0f8` |

`--poll-no` equals `--accent` in all five themes; `--poll-yes` is tuned per
theme (it equals `--link` only in Classic White). Themes are selected with
`<body data-theme="...">`; `data-default-theme` records the site default.
The saved choice lives in `localStorage` under `fc-theme`. The five ids are
`classic`, `ink`, `cyber`, `amber`, `hotdog`. The old id `terminal` still
resolves to `cyber`, so a saved preference survives the rename.
`data-page="<slug>"` on the body is the hook for page-specific styling
(the home cover and the News log use it).
The Flank ledger deliberately ignores all of this and keeps its own look.

Cyber and Amber add a few static, theme-scoped finishing effects (dot-matrix
ground, scanlines, a top bloom, HUD corner brackets, hover glow, a masked
footer grid; Amber gets a faint scanline and heading glow). They are all
turned off for print and cut back for reduced motion, high contrast and
phone widths; none touch body copy or add animation.

### Rules, radii, spacing

- Borders are `1px solid var(--rule)`; strong rules are `1px` or `2px` of
  `--ink`; separators are `1px dashed var(--rule)`.
- Radius is `0` almost everywhere. Controls may use `0`; never mix pill
  buttons with square cards.
- No drop shadows on content. The only offset shadow is on the two home-page
  badge stamps (`3px 3px 0 var(--ink)`).
- Page: `max-width: 72rem`, `padding: 30px clamp(14px, 3vw, 40px) 0`; the
  closing plate below carries the rest.
- Content column: `60rem`; prose capped at `68ch`.
- Spacing rhythm: `6 / 8 / 10 / 14 / 18 / 26 / 34` px.

## Page shell

Generated by `render_page()` for every page in `site.json` (the 404 and
contact acknowledgement are separate, smaller templates):

```html
<body data-theme="classic" data-default-theme="classic" data-page="index">
  <div class="page" id="top">
    <a class="star-badge">…</a><a class="gem-badge">…</a>   <!-- home only -->
    <div class="masthead">
      <a class="logolink" href="index.html"><img … width="84" height="84"></a>
      <h1>Flamingo &amp; Cactus</h1>          <!-- index -->
      <p class="sitetitle">Flamingo &amp; Cactus</p> <!-- other pages -->
      <p class="tagline">Flamingo &amp; Cactus Group</p>
    </div>
    <nav class="sitenav">…</nav>
    <div class="hr"></div>
    <main class="canvas">…page body…</main>
  </div>
  <footer class="sitefoot">…</footer>
</body>
```

- The logo is centred at the top of every page, including the 404, the
  contact acknowledgement and the standalone order guide.
- The menu is a ruled strip: uppercase `11px`, items divided by 1px rules;
  the current page and hover state are solid ink blocks. On screens wider
  than 700px the strip sticks to the top while the page scrolls.
- Hidden pages (`"hidden": true` in `site.json`) stay out of the menu and
  the sitemap; the footer links and the home-page stamps are their doors.

### Closing plate (footer)

Modelled on nothing.tech's footer: it is a dark plate in every theme
(`background: var(--plate); color: var(--plate-ink)`), sits outside `.page`
so it runs edge to edge, and has three tiers:

1. `.footlinks` — the few large links (News, Feedback, Promotional, Receipts),
   stacked, uppercase, `clamp(1.35rem, 4vw, 2.4rem)`.
2. `.footstack` of `.footrow` — narrow ruled rows for the smaller doors
   (Settings, Logo) and the theme toggle (`#theme-toggle`, `.tlabel` holds
   the changing label).
3. `.footbottom` — the tagline on the left; on the right, `.footutils`
   holds the small utility links (LLMs.txt, RSS feed, `↑` back-to-top).
   Put future utilities in `.footutils` rather than the stack.

The labels reuse the site's own vocabulary (footer link labels and the
tagline). To add an entry, add it to `FOOTER_LINKS` (or
`FOOTER_EXTERNAL_LINKS`) and put its slug in `big_slugs` or `row_slugs` in
`render_page()`: an entry in `FOOTER_LINKS` alone renders nothing.

## Components

The author classes below are allowlisted by the page sanitizer, so they can
be used directly in `data/pages/*.md` (Markdown passes raw HTML through)
or in `data/pages/*.html` fragments. Widget classes (`.gh-repo`, `.fin`,
`.evcal`, `.giscus-wrap`, `.setpanel`, `.poll`) are generated after
sanitising: use their markers instead, never hand-write them.

| Class | Use |
| --- | --- |
| `.card` | Ruled content block with corner ticks. One idea per card. |
| `.btn` | Outlined action. Inverts on hover. |
| `.bigbtn` | One large filled action per page at most. |
| `.secimg` + `.small`/`.medium`/`.utill`/`.full` | Page image, sized. `.icenter`, `.ileft`, `.iright` align it. |
| `.gallery` | Responsive grid of images (renders, photos). |
| `.t-tiny` … `.t-giant` | Text sizes. |
| `.c-muted`/`.c-red`/`.c-blue`/`.c-green`/`.c-gold` | Text colours from the palette. |
| `.ac` / `.ar` | Centre / right align. |
| `.sec` on `h1`-`h3` | Section head: uppercase, tracked, ruled underneath. |
| `.display` on `h2` | Product/cover title: large, uppercase, ruled. |
| `.article-kicker` / `.article-title` / `.article-law` | Principles article: tier label, heading, one-line law. |
| `.section-intro` | Muted lead paragraph under a tier heading. |
| `.page-header-line` | Centred header sentence inside a card. |
| `.chip` | Small diamond marker before an article title. |
| `.permalink` on a `§` link | Deep-link shortcut on a heading or card. |


HTML snippets:

```html
<div class="card"><h2>Heading</h2><p>Body text.</p></div>

<h2 class="sec"><u>Section name</u></h2>

<p><a class="btn" href="uploads/file.pdf" target="_blank" rel="noopener">Open PDF</a></p>

<p class="ac"><img class="secimg medium icenter"
  src="https://raw.githubusercontent.com/flamingoandcactus/Lamoka1-half/master/Images/lamoka1-2-render-top.webp"
  alt="Top view of the Lamoka1/2 inverter board"></p>

<div class="gallery">
  <img class="secimg" src="…render-iso.webp" alt="Isometric view of the board">
  <img class="secimg" src="…render-bottom.webp" alt="Bottom view of the board">
</div>
```

## Placeholders

A marker must be its own paragraph (`<p>[marker]</p>`; lists work for the
calendar and polls). The builder expands them during render:

| Marker | Result |
| --- | --- |
| `[contact form]` | The contact form (page must have `"form": true`) |
| `[event calendar]` | The events month calendar and card list |
| `[poll list]` | The poll sections |
| `[site settings]` | The theme settings panel |
| `[github-stats: owner/repo]` or `[github-stats: owner/repo\|Kicker]` | Live GitHub repository strip |
| `[flank-finance]` | Financial summary and chart |
| `[giscus]` | The GitHub Discussions forum |
| `{{NEXUS}}` | today's approved word from data/words.txt (rotates by ET date) |

Markers never leak into the output; a page without the matching feature
gets the marker stripped.

On the products page the repository strips also rank the page: each product
section (an `h2.display` and everything up to the next one) is re-ordered by
GitHub's `pushed_at` newest first at runtime, so the product whose repository
was pushed last always leads. Sections without a strip sort last, and the
closing rule and note stay at the bottom.

## Add a page

1. Add an entry to `pages` in `data/site.json`:

   ```json
   {
     "slug": "new-page",
     "nav": "New page",
     "title": "New page | Flamingo & Cactus",
     "description": "One sentence for search results."
   }
   ```

   Optional keys: `heading` (`""` when the body supplies its own `h1`),
   `hidden`, `badge` (`star`/`gem`), `form`.

2. Create exactly one source file: `data/pages/new-page.md` or
   `data/pages/new-page.html`. Never both: the build refuses.

3. Put only the owner's text and allowlisted markup in it. Use `.card`,
   `.sec`, `.btn`, `.secimg`, `.gallery` for the house look.

4. `python3 scripts/build.py --check`, then `python3 scripts/build.py`.

The menu, sitemap, canonical URL and page title are generated. Footer links
only appear for the fixed slugs in `FOOTER_LINKS` in `build.py`.

## Add a section to an existing page

- Authored section: `<h2 class="sec"><u>Name</u></h2>` followed by a
  `.card` or plain prose. This is the normal route.
- Generated block: add the marker paragraph, then extend the matching
  `place_*()` function or `page_extras.inject_blocks()`. Add its CSS to the
  `CSS` constant and assertions to `check()`.
- New component class: add it to the sanitizer allowlist (`ALLOWED_TAGS`,
  `IMG_CLASSES`, `TEXT_CLASSES`, …) before using it in page sources.

### Deep links

Any heading or card can carry a stable slug id, and the page links to it
with `#slug`. Cards keep ids like `id="transparency-is-forever"` through the
sanitizer, and `.canvas [id]` has `scroll-margin-top` so the target lands
below the sticky menu. Keep ids unique on the page. The Principles page is
the reference: Set in Stone and Bylaws tiers, each article a card with its
own anchor and a `§` permalink.

## Images and renders

Two sources, never mixed:

1. **Product renders** stay in their product repositories and are linked by
   raw URL. Never copy a render into `flamingo-site`; the build fails if a
   file with "render" in its name appears under `assets/`.
   Available renders (top / iso / bottom) live in:
   - `flamingoandcactus/Lamoka1-half` → `Images/lamoka1-2-render-{top,top-440,iso,bottom}.webp`
   - `flamingoandcactus/Lamoka1-DEV-Brain` → `Images/lamoka1-dev-brain-render-{top,iso,bottom}.webp`
   - `flamingoandcactus/U-till` → `Images/u-till-render-{top,iso,bottom}.webp`
   Use `https://raw.githubusercontent.com/flamingoandcactus/<repo>/master/Images/<file>`.
   Add the intrinsic size to `REMOTE_IMAGE_SIZES` in `build.py` so the page
   does not jump while loading.
2. **Local uploads** go in `assets/uploads/` (pictures and PDFs only) and
   are referenced as `uploads/<name>`. They are copied to `site/uploads/`
   on build. Prefer WebP with a same-named PNG fallback for pictures.

The logo and icons are copied from `Flamingoncactuslogo/assets/` into
`flamingo-site/assets/` (same bytes); the site embeds the local copy and
the Flank ledger embeds `logo-flank.png` as a data URI. The Cyber theme also
ships `assets/logo-cyber.png`, copied to `site/logo-cyber.png`; it is only
shown in the masthead under Cyber (Hotdog flips the standard logo instead).

The standalone order guide (`data/lamoka1-dev-brain-order.html`) keeps its
step screenshots as `assets/uploads/order-step-NN.jpg` and references them
as `uploads/...`: the page itself is a few KB and the pictures load lazily.

## Content rules

- Public copy is the owner's words only. Do not invent marketing text,
  explain the site, or rewrite the owner's sentences. If a page needs copy
  that does not exist, ask the owner.
- Reuse existing text when restructuring. Keep headings, lists and quotes
  verbatim.
- The sanitizer keeps only the allowlisted tags/classes. Raw `<script>`,
  `<style>`, `<form>`, `<iframe>` are dropped from page sources.
- The receipts and promotional pages are document archives: keep their
  content and card-list shape intact; they inherit the main-site typography
  but their material is not rewritten.
- The Flank ledger is a separate document with its own stylesheet
  (`build_flank.py`) and its own serif look; it is not restyled at all.

## Themes

Five themes ship: Classic White, Classic Black, Cyber, Amber,
Hotdog Stand (`classic`, `ink`, `cyber`, `amber`, `hotdog`). To add or
change one, update all of these together:

- `THEMES` in `build.py`
- the palette block in the `CSS` constant, plus the `color-scheme: dark`
  selector list
- `THEMES` and `isDark()` in `SITE_JS`
- `THEMES` / `NAMES` and the dark check in `SETTINGS_SCRIPT`
- `THEME_BOOT_TAG`
- `SETTINGS_NAMES`, `SETTINGS_CHIPS`, `SETTINGS_DESCS`
- the dark checks in `page_extras.py` (finance chart and giscus frame)

The Flank ledger never follows the theme.

## Language

English is the built-in copy. Settings offers a low-key language picker
(English, Español, Français) stored in `localStorage` under `fc-lang`.
Translations live in `data/i18n/es.json` and `data/i18n/fr.json`: each is a
JSON object mapping exact English text nodes/attribute values (normalized
whitespace) to translated strings. `site.js` loads the selected dictionary
from `assets/i18n/<lang>.json` and translates the DOM in place, including
strings added by page scripts. Add a language by adding its code to
`I18N_LANGS` in `build.py`, to `LANGS` in `SITE_JS` and `SETTINGS_SCRIPT`,
and adding its buttons to `settings_panel_html()` plus a dictionary file.

You do not need to edit dictionaries by hand when adding page copy. Every
normal build extracts visible English text from the built pages, translates
any key missing from a language dictionary through MyMemory's free
endpoint, and writes the new entries back to `data/i18n/<lang>.json`.
`--no-write-back` still includes those new translations in the build output
(so CI publishes them) without editing the source dictionaries. If the
endpoint is unavailable, new strings stay in English and the build still
succeeds. Use `python3 scripts/build.py --no-auto-translate` for a fully
offline build.

## Definition of done

- `python3 scripts/build.py --check` passes.
- No text added that the owner did not write.
- No dead links, no unreferenced uploads, no renders copied into this repo.
- Every product render is embedded from its product repository, with the
  repository linked in the same section.
- The logo is centred at the top of every page.
- Promotions, Receipts and The Flank still read as the same archives.
- Checked at 393px, 768px and desktop widths; light and dark themes.
