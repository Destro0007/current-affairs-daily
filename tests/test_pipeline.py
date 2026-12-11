import datetime as dt
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
from sources import parse_current_events, parse_year_in_india  # noqa: E402
from textutil import sentences, categorize, has_fact  # noqa: E402
from digest import build_digest, _fmt  # noqa: E402
from collect import merge  # noqa: E402


def F(name):
    with open(os.path.join(HERE, "fixtures", name), encoding="utf-8") as fh:
        return fh.read()


class Pipeline(unittest.TestCase):
    def test_sentences_keep_titles(self):
        self.assertEqual(len(sentences("Shri. A. K. Singh met Dr. Rao today. They signed it.")), 2)

    def test_categories(self):
        self.assertEqual(categorize("", "Indian Navy commissions new warship"), "defence")
        self.assertEqual(categorize("", "GST collections rise"), "economy")

    def test_facts(self):
        self.assertTrue(has_fact("The outlay is ₹ 500 crore."))
        self.assertFalse(has_fact("It was set up in 2019."))

    def test_current_events(self):
        items = parse_current_events(F("wiki_raw.txt"), dt.date(2026, 12, 10), "https://en.wikipedia.org/wiki/P")
        self.assertEqual(len(items), 3)
        self.assertEqual(items[1]["via"], "BBC News")
        self.assertTrue(items[1]["org"].startswith("India"))  # RBI story is Indian
        self.assertEqual(items[0]["cat"], "world")
        self.assertNotIn("[[", items[2]["summary"])
        self.assertNotIn("flagicon", items[2]["summary"])
        self.assertIn("Russian invasion of Ukraine", items[0]["topic"])

    def test_year_in_india(self):
        items = parse_year_in_india(F("india_raw.txt"), 2026, "https://en.wikipedia.org/wiki/2026_in_India", dt.date(2026, 12, 1))
        self.assertEqual([i["date"] for i in items], ["2026-12-09", "2026-12-10", "2026-12-10"])
        self.assertEqual(items[0]["url"], "https://www.thehindu.com/sci")
        self.assertEqual(items[0]["via"], "The Hindu")
        self.assertIn("EOS-10", items[0]["summary"])
        self.assertIn("₹12500 crore", items[1]["summary"])
        self.assertEqual(items[1]["via"], "Indian Express")
        self.assertEqual(items[2]["url"], "https://espn.in/h")
        self.assertTrue(items[2]["summary"].startswith("India defeat the Netherlands"))

    def test_merge_replaces_per_source(self):
        import tempfile
        d = tempfile.mkdtemp()
        a = {"id": "wceAAA", "date": "2026-12-10", "summary": "x"}
        b = {"id": "winBBB", "date": "2026-12-10", "summary": "y"}
        merge(d, [a, b])
        merge(d, [{"id": "wceCCC", "date": "2026-12-10", "summary": "z"}])
        import json
        ids = sorted(i["id"] for i in json.load(open(os.path.join(d, "2026-12-10.json"))))
        self.assertEqual(ids, ["wceCCC", "winBBB"])

    def test_rss(self):
        from sources import parse_rss
        xml = ("<rss><channel><item><title>RBI announces Monetary Policy Statement</title>"
               "<link>https://www.rbi.org.in/a</link><pubDate>Wed, 10 Dec 2026 20:30:00 +0000</pubDate>"
               "<description>&lt;p&gt;The MPC decided to keep the repo rate unchanged at 5.25 per cent.&lt;/p&gt;</description></item>"
               "<item><title>Old</title><link>https://www.rbi.org.in/b</link><pubDate>Mon, 01 Dec 2025 10:00:00 +0000</pubDate></item>"
               "</channel></rss>")
        items = parse_rss(xml, {"name": "RBI", "org": "Reserve Bank of India", "cat": "economy"}, dt.date(2026, 12, 1))
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["date"], "2026-12-11")  # 8:30 PM UTC is next day in IST
        self.assertIn("5.25 per cent", items[0]["summary"])

    def test_number_format(self):
        self.assertEqual(_fmt(2469000, "18,45,000"), "24,69,000")
        self.assertEqual(_fmt(12.4, "6.2"), "12.4")

    def test_digest_and_quiz(self):
        items = parse_year_in_india(F("india_raw.txt"), 2026, "u", dt.date(2026, 12, 1))
        items += parse_current_events(F("wiki_raw.txt"), dt.date(2026, 12, 10), "u")
        dg = build_digest("2026-12-10", items)
        self.assertEqual(len(dg["top5"]), 5)
        self.assertTrue(dg["top5"][0]["org"].startswith("India"))
        self.assertGreaterEqual(len(dg["quiz"]), 3)
        for q in dg["quiz"]:
            self.assertEqual(len(set(q["o"])), 4)
            self.assertIn("_____", q["q"])


if __name__ == "__main__":
    unittest.main()
