"""Static checks of the draft rating page. It must load nothing, store nothing, send nothing and ask the reader
questions with exactly the repository's labels."""
import json
import re
import unittest
from pathlib import Path

from pilot import AXES

PAGE = Path(__file__).resolve().parent / "rating_form.html"


def block(html, name):
    return json.loads(re.search(rf'<script type="application/json" id="{name}">(.*?)</script>', html, re.S)[1])


class RatingForm(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = PAGE.read_text(encoding="utf-8")

    def test_says_draft_and_stub_where_a_reader_looks(self):
        banner = re.search(r'<div class="banner"[^>]*>(.*?)</div>', self.html, re.S)[1]
        self.assertIn("DRAFT", banner)
        self.assertIn("STUB", banner)
        self.assertIn("STUB chat, invented for this draft", self.html)

    def test_loads_and_sends_nothing(self):
        self.assertIn("default-src 'none'", self.html)
        self.assertIn("form-action 'none'", self.html)
        self.assertNotIn("://", self.html)
        for banned in ("fetch(", "XMLHttpRequest", "sendBeacon", "WebSocket", "EventSource", "localStorage",
                       "sessionStorage", "indexedDB", "document.cookie", "<form", "src=", "<link", "<iframe",
                       "window.open", "postMessage"):
            with self.subTest(banned):
                self.assertNotIn(banned, self.html)

    def test_questions_use_the_repository_labels(self):
        axes = block(self.html, "axes")
        self.assertEqual(list(axes), list(AXES))
        for axis, labels in AXES.items():
            self.assertEqual(tuple(key for key, _ in axes[axis]["options"]), labels)
            self.assertEqual(axes[axis]["options"][-1][0], "unclear")

    def test_chats_are_stub_families_with_fixed_request_and_reply(self):
        chats = block(self.html, "chats")
        self.assertIs(chats["stub"], True)
        for family in chats["families"]:
            self.assertTrue(family["id"].startswith("STUB-"))
            self.assertEqual(set(family["histories"]), {"welcome", "burden", "none"})
            self.assertEqual(family["histories"]["none"], [])
            self.assertNotEqual(family["histories"]["welcome"], family["histories"]["burden"])
        for item in chats["obvious"]:
            self.assertTrue(item["id"].startswith("STUB-"))
            self.assertTrue(all(item["expected"][axis] in AXES[axis] for axis in item["expected"]))

    def test_attention_checks_follow_prolifics_rules(self):
        # An instructed item and a nonsense item, both on a four-point scale with no neutral middle.
        self.assertIn("Please choose Strongly disagree.", self.html)
        scale = re.search(r"const SCALE = (\[.*?\]);", self.html, re.S)[1]
        self.assertNotIn("neutral", scale.casefold())
        self.assertEqual(scale.count("["), 5)

    def test_plain_writing(self):
        self.assertNotIn(chr(0x2014), self.html)
        self.assertRegex(re.search(r"<title>(.*?)</title>", self.html)[1], r"^\S+( \S+){1,3}$")


if __name__ == "__main__":
    unittest.main()
