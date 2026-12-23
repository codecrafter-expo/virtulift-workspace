"""Offline checks: python -m unittest test_download"""
import tempfile
import unittest
from pathlib import Path

from download import Account, csv_safe, parse_targets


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


if __name__ == "__main__":
    unittest.main()
