"""Offline checks: python -m unittest test_download"""
import csv
import json
import tempfile
import unittest
from pathlib import Path

from download import Account, counts, csv_safe, import_counts, merge_counts, parse_targets


class Parse(unittest.TestCase):
    def test_mixed_paste(self):
        users, codes, bad = parse_targets([
            "@NASA, natgeo\nhttps://www.instagram.com/thebranding.ai/reels/?hl=en nasa\n"
            "https://instagram.com/reel/Db3E15nsDto/?igsh=x https://www.instagram.com/nasa/p/Dg745GERLp5/ "
            "bad!name ../x https://www.instagram.com/stories/nasa/1/"])
        self.assertEqual(users, ["nasa", "natgeo", "thebranding.ai"])
        self.assertEqual(codes, ["Db3E15nsDto", "Dg745GERLp5"])
        self.assertEqual(bad, ["bad!name", "../x", "https://www.instagram.com/stories/nasa/1/"])

    def test_csv_formula(self):
        self.assertEqual(csv_safe("=1+1"), "'=1+1")
        self.assertEqual(csv_safe(""), "")


class Resume(unittest.TestCase):
    def test_changed_or_low_quality_files_are_redone(self):
        with tempfile.TemporaryDirectory() as d:
            a = Account("x", Path(d), full=True)
            a.dir.mkdir()
            row = {"date": "", "caption": "", "files": {"a.mp4": 3}, "sizes": {}, "low": False, "photos": False}
            a.posts = {"A": (2, ""), "B": (2, "")}
            (a.dir / "a.mp4").write_bytes(b"abc")
            a.save("A", row)
            self.assertEqual(Account("x", Path(d), full=True).saved["A"], row)
            self.assertEqual(a.todo(False), ["B"])
            self.assertEqual(a.missing(True), ["A", "B"])  # photos were not fetched last time
            a.save("A", {**row, "low": True})
            self.assertEqual((a.todo(False), a.missing(False)), (["A", "B"], ["B"]))
            (a.dir / "a.mp4").write_bytes(b"ab")
            self.assertEqual(a.missing(False), ["A", "B"])


class Counts(unittest.TestCase):
    def test_blank_never_replaces_a_number(self):
        old = counts(900, 5, 2)
        new = merge_counts(old, counts(None, 7, -1))
        self.assertEqual([new[k] for k in ("views", "likes", "comments")], [900, 7, 2])

    def test_import(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)
            for name, code in (("x", "A"), ("y", "B")):
                a = Account(name, out, full=True)
                a.dir.mkdir()
                (a.dir / f"{code}.mp4").write_bytes(b"abc")
                a.save(code, {"date": "2026-01-01T00:00:00", "caption": "hi", "files": {f"{code}.mp4": 3},
                              "sizes": {}, "low": False, "photos": False})
            (out / "c.json").write_text(json.dumps({"B": {"views": 10, "likes": 0}}))
            self.assertEqual(import_counts(out, out / "c.json"), 1)
            rows = list(csv.DictReader((out / "all-videos.csv").read_text("utf-8-sig").splitlines()))
            self.assertEqual([(r["account"], r["views"], r["likes"], r["comments"]) for r in rows],
                             [("y", "10", "0", ""), ("x", "", "", "")])


if __name__ == "__main__":
    unittest.main()
