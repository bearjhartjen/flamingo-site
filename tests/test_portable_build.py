#!/usr/bin/env python3
"""Tests for the portable build/verify path: --today and check_site.compare.

Run with: python3 -m unittest discover -s tests -v
Stdlib only, like the builder.
"""

import datetime
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build  # noqa: E402
import check_site  # noqa: E402


class TodayOverrideTest(unittest.TestCase):
    def test_invalid_today_exits_and_builds_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out"
            done = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "build.py"),
                 "--out", str(out), "--no-write-back", "--no-auto-translate",
                 "--today", "2026-02-30"],
                capture_output=True, text=True)
            self.assertNotEqual(done.returncode, 0)
            self.assertIn("--today", done.stderr)
            self.assertFalse(out.exists())

    def test_today_fixes_word_and_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out"
            done = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "build.py"),
                 "--out", str(out), "--no-write-back", "--no-auto-translate",
                 "--today", "2026-12-17"],
                capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr)
            home = (out / "index.html").read_text(encoding="utf-8")
            expected = build.pick_nexus_word(
                build.load_words(ROOT / "data" / "words.txt"),
                datetime.date(2026, 12, 17))
            self.assertIn(f"Welcome to our open {expected}</h2>", home)
            self.assertNotIn("{{NEXUS}}", home)
            info = json.loads((out / "build-info.json").read_text(encoding="utf-8"))
            self.assertEqual(info["today"], "2026-12-17")
            self.assertIn("source_date", info)
            words = build.load_words(ROOT / "data" / "words.txt")
            scripts = re.findall(r"<script>(.*?)</script>", home, re.S)
            nexus = next(s for s in scripts if "welcome-word" in s)
            self.assertIn("America/New_York", nexus)
            node = shutil.which("node")
            if node:
                # The browser script must pick the same ET-day word as Python,
                # including on both sides of ET midnight in EST and EDT.
                runner = (
                    "const vm=require('vm');"
                    "const ts=Number(process.env.TS);"
                    "let text='Welcome to our open static';"
                    "const el={get textContent(){return text},"
                    "set textContent(v){text=v}};"
                    "const FixedDate=class extends Date{constructor(...a){"
                    "if(a.length===0)super(ts);else super(...a)}};"
                    "const s={document:{getElementById:id=>"
                    "id==='welcome-word'?el:null},Intl,Date:FixedDate,"
                    "setInterval:()=>{},console};"
                    "vm.createContext(s);vm.runInContext(process.env.SCRIPT,s);"
                    "console.log(text);"
                )
                for iso in ("2026-12-17T04:59:00+00:00",
                            "2026-12-17T05:00:00+00:00",
                            "2026-07-01T03:59:00+00:00",
                            "2026-07-01T04:00:00+00:00"):
                    moment = datetime.datetime.fromisoformat(iso)
                    done = subprocess.run(
                        [node, "-e", runner],
                        env={"SCRIPT": nexus, "PATH": "/usr/bin:/bin",
                             "TS": str(int(moment.timestamp() * 1000))},
                        capture_output=True, text=True)
                    self.assertEqual(done.returncode, 0, done.stderr)
                    et_day = moment.astimezone(build.EASTERN).date()
                    expected_js = "Welcome to our open " + build.pick_nexus_word(
                        words, et_day)
                    self.assertEqual(done.stdout.strip(), expected_js, iso)


class CompareTest(unittest.TestCase):
    def test_identical_trees_have_no_diffs(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            root_a, root_b = Path(a), Path(b)
            for root in (root_a, root_b):
                (root / "nested").mkdir()
                (root / "index.html").write_text("same", encoding="utf-8")
                (root / "nested" / "x.txt").write_text("same", encoding="utf-8")
            self.assertEqual(check_site.compare(root_a, root_b), [])

    def test_reports_missing_extra_and_changed(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            root_a, root_b = Path(a), Path(b)
            (root_a / "gone.txt").write_text("only a", encoding="utf-8")
            (root_b / "new.txt").write_text("only b", encoding="utf-8")
            (root_a / "same.txt").write_text("one", encoding="utf-8")
            (root_b / "same.txt").write_text("two", encoding="utf-8")
            diffs = check_site.compare(root_a, root_b)
            self.assertIn("only in site/: gone.txt", diffs)
            self.assertIn("missing from site/: new.txt", diffs)
            self.assertIn("differs: same.txt", diffs)


if __name__ == "__main__":
    unittest.main()
