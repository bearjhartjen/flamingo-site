#!/usr/bin/env python3
"""Verify the committed site/ tree matches a fresh offline build from source.

This is the per-commit portability check: any clone, with no local hooks,
Desktop files, network access or machine state, must be able to reproduce
exactly the site/ files that were committed.

The build is date-aware (the daily word rotates by ET date, and the events /
polls pages depend on "today").  To make an old commit reproducible on any
later day, the reference day is taken from the committed page itself: the
welcome word in site/index.html picks the day (nearest to the commit date of
that file) and events/polls are rendered as of that same day.

Run from anywhere:

    python3 scripts/check_site.py
"""

import contextlib
import datetime
import io
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

import build  # noqa: E402

WELCOME_RE = re.compile(r"Welcome to our open ([^<]+)</h2>")
ET = build.EASTERN
MAX_REPORT = 25


def git_date(path: Path) -> datetime.date | None:
    """ET date of the last commit touching path, or None when git can't say."""
    try:
        done = subprocess.run(
            ["git", "-C", str(ROOT), "log", "-1", "--format=%cI", "--", str(path)],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            text=True, check=False)
    except OSError:
        return None
    text = done.stdout.strip()
    if done.returncode != 0 or not text:
        return None
    try:
        return datetime.datetime.fromisoformat(text).astimezone(ET).date()
    except ValueError:
        return None


def committed_word(site_dir: Path) -> str:
    index = site_dir / "index.html"
    if not index.is_file():
        raise SystemExit(f"error: {index} is missing; build the site first")
    html = index.read_text(encoding="utf-8")
    match = WELCOME_RE.search(html)
    if not match:
        raise SystemExit(
            "error: site/index.html has no 'Welcome to our open ...' heading; "
            "run: python3 scripts/build.py")
    return match.group(1).strip()


def build_info(site_dir: Path) -> dict | None:
    """Dates recorded by the build itself, when the committed tree has them."""
    path = site_dir / "build-info.json"
    if not path.is_file():
        return None
    try:
        info = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(info, dict):
        return None
    today = info.get("today")
    if not isinstance(today, str):
        return None
    try:
        datetime.date.fromisoformat(today)
    except ValueError:
        return None
    source = info.get("source_date")
    if source is not None and not isinstance(source, str):
        return None
    return info


def reference_day(site_dir: Path, words: list[str]) -> tuple[datetime.date, str]:
    """The word-rotation day the committed home page was built for."""
    index = site_dir / "index.html"
    word = committed_word(site_dir)
    by_folded = {w.casefold(): i for i, w in enumerate(words)}
    if word.casefold() not in by_folded:
        raise SystemExit(
            f"error: committed home-page word {word!r} is not in data/words.txt; "
            "the committed site/ is stale - run: python3 scripts/build.py")
    wanted = by_folded[word.casefold()]

    # Prefer the commit date of the home page.  While it has uncommitted
    # local edits, use today (ET) instead so a fresh local build checks.
    dirty = subprocess.run(
        ["git", "-C", str(ROOT), "status", "--porcelain", "--", str(index)],
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, check=False)
    if dirty.returncode == 0 and dirty.stdout.strip():
        ref = datetime.datetime.now(ET).date()
    else:
        ref = git_date(index) or datetime.datetime.now(ET).date()

    n = len(words)
    delta = (wanted - ref.toordinal()) % n
    if delta > n // 2:
        delta -= n
    day = ref + datetime.timedelta(days=delta)
    return day, word


def tree_files(root: Path) -> dict[str, Path]:
    files = {
        p.relative_to(root).as_posix(): p
        for p in sorted(root.rglob("*"))
        if p.is_file() or p.is_symlink()
    }
    # site/uploads/ is gitignored built output (copied from assets/uploads/),
    # so a clean clone's committed site/ never contains it.
    return {name: path for name, path in files.items()
            if not name.startswith("uploads/")}


def compare(committed: Path, fresh: Path) -> list[str]:
    """Differences between the committed tree and the fresh build."""
    a = tree_files(committed)
    b = tree_files(fresh)
    # Older commits predate build-info.json; do not fail them for its absence.
    if "build-info.json" not in a:
        b.pop("build-info.json", None)
    diffs: list[str] = []
    for name in sorted(set(a) | set(b)):
        if name not in b:
            diffs.append(f"only in site/: {name}")
        elif name not in a:
            diffs.append(f"missing from site/: {name}")
        elif a[name].is_symlink() or b[name].is_symlink():
            if a[name].is_symlink() != b[name].is_symlink() or \
               os.readlink(a[name]) != os.readlink(b[name]):
                diffs.append(f"differs: {name}")
        elif a[name].read_bytes() != b[name].read_bytes():
            diffs.append(f"differs: {name}")
    return diffs


def main() -> int:
    site_dir = ROOT / "site"
    data = ROOT / "data"
    words = build.load_words(data / "words.txt")
    word = committed_word(site_dir)
    info = build_info(site_dir)
    if info is not None:
        # The committed build recorded its own dates: no git history, word
        # cycle guessing or network needed. The word must still be the one
        # that day selects from the current approved list.
        day = datetime.date.fromisoformat(info["today"])
        expected_word = build.pick_nexus_word(words, day)
        if expected_word.casefold() != word.casefold():
            raise SystemExit(
                f"error: committed site/ shows {word!r} but build-info says "
                f"{day.isoformat()}, whose word is {expected_word!r}; "
                "the committed site/ is stale - run: python3 scripts/build.py")
        source_date = info.get("source_date")
        build.SOURCE_DATE_OVERRIDE = source_date if source_date is not None else ""
    else:
        day, word = reference_day(site_dir, words)

    build.TODAY_OVERRIDE = day
    tmp = Path(tempfile.mkdtemp(prefix="flamingo-site-sync-"))
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            build.build(
                data / "site.json", data / "pages", build.DEFAULT_LOGO,
                build.DEFAULT_UPLOADS, tmp, build.DEFAULT_FAVICON,
                write_back=False, word_day=day, auto_translate=False)
        diffs = compare(site_dir, tmp)
    finally:
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)

    if diffs:
        print(f"FAIL  committed site/ is stale for {day.isoformat()} "
              f"(word {word!r}): {len(diffs)} difference(s)", file=sys.stderr)
        for line in diffs[:MAX_REPORT]:
            print(f"      {line}", file=sys.stderr)
        if len(diffs) > MAX_REPORT:
            print(f"      ... and {len(diffs) - MAX_REPORT} more", file=sys.stderr)
        print("      rebuild and commit: python3 scripts/build.py", file=sys.stderr)
        return 1
    n = len(tree_files(site_dir))
    print(f"PASS  site/ matches a fresh offline build for {day.isoformat()} "
          f"(word {word!r}, {n} files)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
