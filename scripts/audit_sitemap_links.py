"""Read-only static internal-link audit for sitemap pages."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit, unquote
import xml.etree.ElementTree as ET
import sys

BASE = "https://bantai-education-design.github.io"
ROOT = Path(__file__).resolve().parent.parent
# Separate GitHub Pages projects, verified against their repository READMEs.
# Only exact entry URLs are exempt from local file resolution; live HTTP is not verified here.
PROJECT_ENTRY_POINTS = {"/classroom-seat-designer/", "/kisetsu-card/"}

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
    def handle_starttag(self, tag, attrs):
        if tag == "a":
            href = dict(attrs).get("href")
            if href:
                self.links.append(href)

def local_target(root, url):
    path = root / unquote(urlsplit(url).path).lstrip("/")
    if not path.resolve().is_relative_to(root.resolve()):
        return None
    if path.is_file():
        return path
    if (path / "index.html").is_file():
        return path / "index.html"
    return None

def audit(root, project_links=None):
    locs = [e.text.strip() for e in ET.parse(root / "sitemap.xml").iter()
            if e.tag.split("}")[-1] == "loc" and e.text]
    issues = set()
    checked = 0
    for url in locs:
        if urlsplit(url).netloc != urlsplit(BASE).netloc:
            issues.add((url, "unexpected sitemap host"))
            continue
        page = local_target(root, url)
        if page is None:
            issues.add((url, "missing sitemap target"))
            continue
        if page.suffix.lower() != ".html":
            continue
        checked += 1
        parser = Links()
        parser.feed(page.read_text(encoding="utf-8", errors="replace"))
        for href in parser.links:
            target = urlsplit(urljoin(url, href))
            if target.scheme not in ("http", "https") or target.netloc != urlsplit(BASE).netloc:
                continue
            if local_target(root, target.geturl()) is None:
                if target.scheme == "https" and target.path in PROJECT_ENTRY_POINTS:
                    if project_links is not None:
                        project_links.add((url, target.geturl()))
                    continue
                issues.add((url, href))
    return checked, sorted(issues)

def main():
    project_links = set()
    checked, issues = audit(ROOT, project_links)
    for source, target in sorted(project_links):
        print(f"Separate project (HTTP unverified): {source} -> {target}")
    for source, target in issues:
        print(f"{source} -> {target}")
    print(f"Checked {checked} HTML pages; {len(issues)} unresolved static internal links; {len(project_links)} separate-project references (HTTP unverified)")
    return bool(issues)

if __name__ == "__main__":
    sys.exit(main())
