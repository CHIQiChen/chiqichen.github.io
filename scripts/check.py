"""Validate the generated pages, local media, and fragment links."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1] / "dist"


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.fragments = set()
        self.links = []
        self.images = []
        self.headings = 0
        self.feed(path.read_text())

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if "id" in values:
            self.fragments.add(values["id"])
        if tag == "h1":
            self.headings += 1
        if tag == "img":
            self.images.append(values)
        for attribute in ("href", "src"):
            if values.get(attribute):
                self.links.append(values[attribute])


pages = {path: Page(path) for path in ROOT.rglob("*.html")}
assert pages and (ROOT / "index.html") in pages, "Build the site before checking it"
external = set()
for path, page in pages.items():
    assert page.headings == 1, f"{path.name}: expected one H1"
    assert all("alt" in image for image in page.images), f"{path}: missing image alt attribute"
    for href in page.links:
        url = urlsplit(href)
        if url.scheme or url.netloc:
            external.add(href)
            continue
        target = (path.parent / unquote(url.path)).resolve() if url.path else path
        if target.is_dir():
            target /= "index.html"
        assert target.is_relative_to(ROOT) and target.is_file(), f"{path}: missing {href}"
        if url.fragment and target in pages:
            assert unquote(url.fragment) in pages[target].fragments, f"{path}: missing anchor {href}"

assert (ROOT / "assets" / "qi-chen-cv.pdf").read_bytes().startswith(b"%PDF")
print(f"Checked {len(pages)} pages, their local links and assets, and the CV. {len(external)} unique external destinations.")
