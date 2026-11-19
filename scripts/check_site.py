"""Validate every research HTML page's local file and fragment targets."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.references = []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        for attr in ("href", "src"):
            if attrs.get(attr):
                self.references.append(attrs[attr])

root = Path(__file__).resolve().parents[1]
pages = {}
for path in (root / "docs").glob("*.html"):
    page = Page()
    page.feed(path.read_text(encoding="utf-8"))
    pages[path.resolve()] = page
errors = []
for path, page in pages.items():
    if len(page.ids) != len(set(page.ids)):
        errors.append(f"{path.name}: duplicate IDs")
    for reference in page.references:
        parts = urlsplit(reference)
        if parts.scheme or parts.netloc:
            continue
        target = (path.parent / unquote(parts.path)).resolve() if parts.path else path
        if not target.exists():
            errors.append(f"{path.name}: missing file {reference}")
        if parts.fragment and target in pages and unquote(parts.fragment) not in pages[target].ids:
            errors.append(f"{path.name}: missing fragment {reference}")
if errors:
    raise SystemExit("\n".join(errors))
print(f"PASS: {len(pages)} HTML pages, {sum(len(p.ids) for p in pages.values())} IDs, {sum(len(p.references) for p in pages.values())} references; all local targets resolve.")
print("Not tested: external availability, browser layout, peer review or game behavior.")
