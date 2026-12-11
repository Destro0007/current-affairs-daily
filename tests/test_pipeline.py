import os, sys, unittest, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
from sources import parse_pib_rss, parse_pib_release, parse_wiki  # noqa: E402
from textutil import summarize, sentences, categorize, has_fact  # noqa: E402
from digest import build_digest, _fmt  # noqa: E402

F = lambda n: open(os.path.join(HERE, "fixtures", n), encoding="utf-8").read()


class Pipeline(unittest.TestCase):
    def test_rss_dedupes(self):
        rows = parse_pib_rss(F("pib_rss.xml"))
        self.assertEqual([r[2] for r in rows], ["2101001", "2101002"])
        self.assertIn("₹ 12,500 crore", rows[0][0])

    def test_release(self):
        rel = parse_pib_release(F("pib_release.html"))
        self.assertEqual(rel["ministry"], "Ministry of New and Renewable Energy")
        self.assertEqual(rel["date"], "2026-12-10")
        self.assertFalse(any("Unrelated footer" in p for p in rel["paras"]))
        summary, points = summarize(rel["paras"], rel["title"])
        self.assertTrue(summary.startswith("The Union Cabinet chaired by Prime Minister Shri Narendra Modi"))
        self.assertTrue(any("18,45,000" in p for p in points))
        self.assertFalse(any(p.startswith("It ") for p in points))

    def test_sentences_keep_titles(self):
        self.assertEqual(len(sentences("Shri. A. K. Singh met Dr. Rao today. They signed it.")), 2)

    def test_categories(self):
        self.assertEqual(categorize("Ministry of Defence", "Indian Navy commissions new warship"), "defence")
        self.assertEqual(categorize("Ministry of Finance", "GST collections rise"), "economy")

    def test_facts(self):
        self.assertTrue(has_fact("The outlay is ₹ 500 crore."))
        self.assertFalse(has_fact("It was set up in 2019."))

    def test_wiki(self):
        items = parse_wiki(F("wiki_raw.txt"), dt.date(2026, 12, 10), "https://en.wikipedia.org/wiki/P")
        self.assertEqual(len(items), 3)
        self.assertEqual(items[1]["org"], "Economy")
        self.assertEqual(items[1]["via"], "BBC News")
        self.assertNotIn("[[", items[2]["summary"])
        self.assertNotIn("flagicon", items[2]["summary"])
        self.assertIn("Russian invasion of Ukraine", items[0]["topic"])

    def test_number_format(self):
        self.assertEqual(_fmt(2469000, "18,45,000"), "24,69,000")
        self.assertEqual(_fmt(12.4, "6.2"), "12.4")

    def test_digest_and_quiz(self):
        rel = parse_pib_release(F("pib_release.html"))
        s, p = summarize(rel["paras"], rel["title"])
        items = []
        for n in range(8):
            items.append({"id": f"pib{n}", "src": "PIB", "date": "2026-12-10", "title": f"{rel['title']} {n}", "url": "https://pib.gov.in/x",
                          "org": f"Ministry {n}", "summary": s, "points": p, "cat": "schemes"})
        dg = build_digest("2026-12-10", items)
        self.assertEqual(len(dg["top5"]), 5)
        self.assertGreaterEqual(len(dg["quiz"]), 5)
        for q in dg["quiz"]:
            self.assertEqual(len(q["o"]), 4)
            self.assertEqual(len(set(q["o"])), 4)
            self.assertIn("_____", q["q"]) if q["q"].startswith("Fill") else None


if __name__ == "__main__":
    unittest.main()
