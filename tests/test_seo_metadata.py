"""Static source SEO contract for canonical, indexable public URLs."""
from html.parser import HTMLParser
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://alliance-hq.com/"
PUBLIC = {"index.html": BASE, **{name: BASE + name for name in (
    "en.html", "contact.html", "privacy.html", "terms.html", "imprint.html"
)}}
HOME_LANGS = {"de": BASE, "en": BASE + "en.html", "x-default": BASE}

class Head(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.in_head = self.in_title = False
        self.titles, self.meta, self.links = [], [], []
        self.feed(path.read_text(encoding="utf-8"))
        self.close()
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "head":
            self.in_head = True
        if not self.in_head:
            return
        if tag == "title":
            self.in_title = True
            self.titles.append("")
        elif tag == "meta":
            self.meta.append(attrs)
        elif tag == "link":
            self.links.append(attrs)
    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        elif tag == "head":
            self.in_head = False
    def handle_data(self, data):
        if self.in_title:
            self.titles[-1] += data
    def named_meta(self, name):
        return [m.get("content", "") for m in self.meta if m.get("name", "").lower() == name]
    def rel(self, rel):
        return [x for x in self.links if rel in x.get("rel", "").lower().split()]

class Metadata(unittest.TestCase):
    def test_exact_self_canonical_unique_title_and_description(self):
        titles, descriptions = set(), set()
        for file, url in PUBLIC.items():
            with self.subTest(file=file):
                head = Head(ROOT / file)
                self.assertEqual([x.get("href") for x in head.rel("canonical")], [url])
                self.assertEqual(len(head.titles), 1)
                title = head.titles[0].strip()
                ds = head.named_meta("description")
                self.assertEqual(len(ds), 1)
                self.assertTrue(title and "AllianceHQ" in title)
                self.assertTrue(40 <= len(ds[0].strip()) <= 180)
                self.assertNotIn(title, titles)
                self.assertNotIn(ds[0].strip(), descriptions)
                titles.add(title)
                descriptions.add(ds[0].strip())
                self.assertFalse(any("noindex" in x.lower() for x in head.named_meta("robots")))
    def test_hreflang_only_two_distinct_real_homepage_urls(self):
        for file in PUBLIC:
            with self.subTest(file=file):
                links = [x for x in Head(ROOT / file).rel("alternate") if "hreflang" in x]
                pairs = [(x["hreflang"], x.get("href")) for x in links]
                self.assertEqual(len(pairs), len(dict(pairs)))
                self.assertEqual(dict(pairs), HOME_LANGS if file in ("index.html", "en.html") else {})
    def test_sitemap_exact_canonical_public_routes_only_and_404_unindexed(self):
        locs = [x.text for x in ET.parse(ROOT / "sitemap.xml").getroot().iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
        self.assertEqual(len(locs), len(PUBLIC))
        self.assertEqual(set(locs), set(PUBLIC.values()))
        self.assertIn("Sitemap: " + BASE + "sitemap.xml", (ROOT / "robots.txt").read_text())
        head = Head(ROOT / "404.html")
        self.assertTrue(any("noindex" in x.lower().split(",") for x in head.named_meta("robots")))
        self.assertEqual(head.rel("canonical"), [])

if __name__ == "__main__":
    unittest.main()
