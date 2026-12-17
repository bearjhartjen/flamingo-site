# Flamingo & Cactus website repository

Source and generated output for https://flamingoandcactus.com.

- Site source data: `data/`
- Page text: `data/pages/<slug>.md` (Markdown) or `<slug>.html` (hand-shaped markup)
- Builder scripts: `scripts/build.py`, `scripts/page_extras.py`
- Generated site output: `site/`
- Portable verification: `./scripts/ci.sh` (also run by GitHub Actions on every commit)
- Operating methods: `OPERATIONS.md`
- Look, components and how to reproduce/add to it: `STYLE.md`

Product renders may be embedded from other repositories to reduce storage in this repository.

## Build and verify on any machine

Everything needed to build and check the site is in this repository: Python 3
stdlib only, full git history, no network, no local hooks or Desktop files.
Any clone or copy can run the same checks GitHub Actions runs on every commit:

```sh
./scripts/ci.sh
```

The GitHub Actions `Verify` workflow runs that script on `ubuntu-latest` for
every push and pull request and uploads the built site as a per-commit
preview artifact (`site-<commit>`). `Publish to the gh-pages branch` builds
offline from source and deploys on pushes to `main` and once a day, so the
live site never depends on a developer machine.

Local convenience only (not required to build, verify or publish):
`.githooks/pre-commit` / `pre-push` can rebuild/stage `site/` and sync the
private ledger; `launch.sh` serves a local preview from any checkout.
