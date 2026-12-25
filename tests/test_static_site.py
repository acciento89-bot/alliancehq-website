"""Static production artifact smoke test, no browser or external requests."""
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit, unquote
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import functools, threading, urllib.request, xml.etree.ElementTree as ET
import re, subprocess, unittest

ROOT = Path(__file__).resolve().parents[1]
class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = set()
        self.links = []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        for key in ("href", "src", "poster"):
            if attrs.get(key):
                self.links.append(attrs[key])

class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

class StaticProduction(unittest.TestCase):
    def test_internal_links_anchors_and_stylesheets(self):
        pages = {}
        for file in ROOT.glob("*.html"):
            parser = Page()
            parser.feed(file.read_text())
            parser.close()
            pages[file.name] = parser
        for name, parser in pages.items():
            for ref in parser.links:
                if ref == "#" or ref.startswith(("mailto:", "tel:", "data:", "javascript:")):
                    continue
                url = urlsplit(urljoin("https://alliance-hq.com/" + name, ref))
                if url.netloc != "alliance-hq.com" or url.scheme not in ("https", "http"):
                    continue
                path = unquote(url.path.lstrip("/")) or "index.html"
                if path.endswith("/"):
                    path += "index.html"
                with self.subTest(page=name, ref=ref):
                    self.assertTrue((ROOT / path).is_file(), path)
                    if url.fragment and path in pages:
                        self.assertIn(unquote(url.fragment), pages[path].ids)
        for css in (ROOT / "styles.css", *ROOT.glob("assets/*.css")):
            for ref in re.findall(r'url\(\s*["\']?([^)"\']+)["\']?\s*\)', css.read_text()):
                if ref.startswith(("data:", "http:", "https:", "#")):
                    continue
                self.assertTrue((css.parent / ref.split("?")[0]).is_file(), f"{css.name}: {ref}")

    def test_production_files_served_byte_identical_and_sitemap(self):
        paths = {p.name for p in ROOT.glob("*.html")}
        paths |= {"robots.txt", "sitemap.xml", "CNAME", "app.js", "config.js", "site-config.js", "styles.css"}
        paths |= {str(p.relative_to(ROOT)) for p in ROOT.glob("assets/*") if p.is_file()}
        for loc in ET.parse(ROOT / "sitemap.xml").getroot().iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc"):
            url = urlsplit(loc.text)
            self.assertEqual(url.netloc, "alliance-hq.com")
            paths.add(url.path.lstrip("/") or "index.html")
        self.assertEqual((ROOT / "CNAME").read_text().strip(), "alliance-hq.com")
        handler = functools.partial(QuietHandler, directory=str(ROOT))
        with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                for path in sorted(paths):
                    with self.subTest(path=path):
                        with urllib.request.urlopen(f"http://127.0.0.1:{server.server_port}/{path}", timeout=5) as response:
                            self.assertEqual(response.status, 200)
                            self.assertEqual(response.read(), (ROOT / path).read_bytes())
            finally:
                server.shutdown()

    def test_javascript_syntax(self):
        for file in ("app.js", "config.js", "site-config.js", "assets/site.js"):
            subprocess.run(["node", "--check", str(ROOT / file)], check=True, capture_output=True)

if __name__ == "__main__":
    unittest.main()
