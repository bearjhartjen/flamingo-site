#!/usr/bin/env python3
"""Tests for the daily {{NEXUS}} word rotation in scripts/build.py.

Run with: python3 -m unittest discover -s tests -v
Stdlib only, like the builder.
"""

import datetime
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build  # noqa: E402

EXPECTED_WORDS = [
    "hub", "collective", "node", "commons", "terminal", "commonwealth",
    "interchange", "agora", "crossroads", "fellowship", "intersection",
    "coalition", "switchboard", "consortium", "junction", "guild", "joint",
    "collaborative", "seam", "league", "hinge", "plaza", "connector",
    "association", "coupling", "alliance", "link", "council", "tie",
    "circle", "bond", "forum", "bridge", "assembly", "span", "gathering",
    "arch", "congregation", "gateway", "nexus", "portal", "web", "doorway",
    "convergence", "threshold", "center", "mesh", "entrance", "confluence",
    "studio", "core", "lattice", "conduit", "roundtable", "workshop",
    "heart", "fabric", "channel", "union", "atelier", "kernel", "weave",
    "artery", "cooperative", "gallery", "anchor", "loom", "passage",
    "society", "workbench", "focal point", "thread", "relay", "square",
    "forge", "keystone", "braid", "crossing", "piazza", "salon",
    "meeting point", "knot",
]


class LoadWordsTest(unittest.TestCase):
    def load(self, content: bytes) -> list[str]:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "words.txt"
            path.write_bytes(content)
            return build.load_words(path)

    def test_approved_list_exact_order(self):
        self.assertEqual(build.load_words(build.DEFAULT_WORDS), EXPECTED_WORDS)
        self.assertEqual(len(EXPECTED_WORDS), 82)
        self.assertIn("nexus", EXPECTED_WORDS)

    def test_trim_blank_comment_crlf_and_no_trailing_newline(self):
        words = self.load(
            b"# a comment\r\n"
            b"\r\n"
            b"  hub \t\r\n"
            b"   # indented comment\n"
            b"focal point"
        )
        self.assertEqual(words, ["hub", "focal point"])

    def test_missing_file_exits_naming_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "nope.txt"
            with self.assertRaises(SystemExit) as ctx:
                build.load_words(missing)
            self.assertIn(str(missing), str(ctx.exception))

    def test_empty_and_comment_only_exit(self):
        for content in (b"", b"\n\n", b"# only a comment\n"):
            with self.subTest(content=content):
                with self.assertRaises(SystemExit):
                    self.load(content)

    def test_invalid_utf8_exits(self):
        with self.assertRaises(SystemExit):
            self.load(b"hub\n\xff\xfe\n")

    def test_rejects_long_double_space_bad_chars_and_duplicates(self):
        bad = [
            b"x" * 33 + b"\n",       # over 32 chars
            b"focal  point\n",       # double space
            b"hub1\n",               # digit not allowed
            b"hub!\n",               # punctuation not allowed
            b"-hub\n",               # must start with a letter
            b"hub-\n",               # must end with a letter
            b"hub\nHub\n",           # duplicate, case-insensitive
            b"hub\nhub\n",           # exact duplicate
        ]
        for content in bad:
            with self.subTest(content=content):
                with self.assertRaises(SystemExit):
                    self.load(content)

    def test_allows_apostrophe_and_hyphen_inside(self):
        self.assertEqual(
            self.load(b"o'clock\nwell-known\n"), ["o'clock", "well-known"])


class ResolveWordDayTest(unittest.TestCase):
    def test_cli_date_beats_env(self):
        with mock.patch.dict(os.environ, {"FC_WORD_DATE": "2026-12-31"}):
            self.assertEqual(
                build.resolve_word_day("2026-12-10"),
                datetime.date(2026, 12, 10))

    def test_env_used_when_no_cli_date(self):
        with mock.patch.dict(os.environ, {"FC_WORD_DATE": "2026-12-31"}):
            self.assertEqual(
                build.resolve_word_day(None), datetime.date(2026, 12, 31))

    def test_defaults_to_today_in_new_york(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            today = build.resolve_word_day(None)
        self.assertIsInstance(today, datetime.date)
        from zoneinfo import ZoneInfo
        now_et = datetime.datetime.now(ZoneInfo("America/New_York")).date()
        # Allow for a midnight rollover between the two calls.
        self.assertIn(today, {now_et, now_et - datetime.timedelta(days=1),
                              now_et + datetime.timedelta(days=1)})

    def test_invalid_dates_exit(self):
        for value in ("", "2026-13-01", "2026-02-30", "2026/12/10",
                      "10-12-2026", "2026-12-10 ", " 2026-12-10",
                      "2026-12-1", "not-a-date"):
            with self.subTest(value=value):
                with self.assertRaises(SystemExit):
                    build.resolve_word_day(value)

    def test_invalid_env_exits(self):
        with mock.patch.dict(os.environ, {"FC_WORD_DATE": "tomorrow"}):
            with self.assertRaises(SystemExit) as ctx:
                build.resolve_word_day(None)
            self.assertIn("expected YYYY-MM-DD", str(ctx.exception))

    def test_empty_env_exits_like_empty_cli_date(self):
        # A present-but-empty FC_WORD_DATE is an invalid date, not "unset":
        # only an absent variable falls back to today in America/New_York.
        with mock.patch.dict(os.environ, {"FC_WORD_DATE": ""}):
            with self.assertRaises(SystemExit):
                build.resolve_word_day(None)


class PickAndApplyTest(unittest.TestCase):
    def test_pick_uses_ordinal_modulo_length(self):
        words = ["alpha", "beta"]
        base = datetime.date(2026, 1, 1)
        for offset in range(6):
            day = base + datetime.timedelta(days=offset)
            self.assertEqual(
                build.pick_nexus_word(words, day),
                words[day.toordinal() % len(words)])

    def test_consecutive_days_differ_for_approved_list(self):
        words = build.load_words(build.DEFAULT_WORDS)
        self.assertNotEqual(
            build.pick_nexus_word(words, datetime.date(2026, 12, 31)),
            build.pick_nexus_word(words, datetime.date(2027, 1, 1)))
        # A full cycle visits every approved word exactly once, so any
        # two days in a row always show different words.
        start = datetime.date(2026, 12, 17)
        shown = [build.pick_nexus_word(words, start + datetime.timedelta(days=i))
                 for i in range(len(words))]
        self.assertEqual(len(set(shown)), len(words))
        for a, b in zip(shown, shown[1:]):
            self.assertNotEqual(a, b)

    def test_apply_replaces_every_occurrence(self):
        self.assertEqual(
            build.apply_nexus_word("open {{NEXUS}}, our {{NEXUS}}", "agora"),
            "open agora, our agora")

    def test_apply_is_no_op_without_token(self):
        self.assertEqual(build.apply_nexus_word("no token", "agora"), "no token")


if __name__ == "__main__":
    unittest.main()
