"""Read-only editorial checks for the weekly site audit (Japan time)."""
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


class ReaderPage(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.links = []
        self.dates = []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'a' and attrs.get('href'):
            self.links.append(attrs['href'])
        if attrs.get('data-review-on'):
            self.dates.append(attrs['data-review-on'])


def check(root, today):
    issues = []
    urls = [row["u"] for row in json.loads((root / "search/site-index.json").read_text(encoding="utf-8"))["pages"]]
    columns = {urlsplit(node.text).path for node in ET.parse(root / "sitemap.xml").findall(".//{*}loc")
               if "/columns/" in node.text and not node.text.endswith("/columns/")}
    if not columns:
        issues.append("No columns in sitemap")
    for url in sorted(columns):
        if urls.count(url) != 1:
            issues.append(f"Search index missing or duplicate: {url}")
    for rel in ["index.html", "sports/ekiden/hakone-2027/index.html",
                "tools/university-database/ekiden/index.html", "books/index.html",
                *sorted(p.relative_to(root).as_posix() for p in (root / "books").glob("*/index.html"))]:
        source = (root / rel).read_text(encoding="utf-8")
        page = ReaderPage(source)
        for day in sorted(set(page.dates)):
            if datetime.fromisoformat(day).date() <= today:
                issues.append(f"{rel}: 掲載内容の見直し日 {day}")
        for y, m, d in set(re.findall(r"(20\d\d)年(\d{1,2})月(\d{1,2})日(?:発売予定|発売・予約受付中|までの無料キャンペーン)", source)):
            if datetime(int(y), int(m), int(d)).date() <= today:
                issues.append(f"{rel}: 発売・キャンペーン表記を確認 {y}-{m}-{d}")
        for link in set(page.links):
            url = urlsplit(link)
            if url.hostname in ("www.amazon.co.jp", "amazon.co.jp") and url.path.startswith("/dp/"):
                if not re.match(r"^/dp/[A-Z0-9]{10}(?:/|$)", url.path):
                    issues.append(f"{rel}: Amazon商品番号を確認 {url.path}")
            if url.hostname and url.hostname.endswith(".booth.pm") and url.path.startswith("/items/"):
                if not re.fullmatch(r"/items/[0-9]+/?", url.path):
                    issues.append(f"{rel}: BOOTH商品番号を確認 {url.path}")
    return issues


if __name__ == "__main__":
    today = datetime.now(timezone(timedelta(hours=9))).date()
    issues = check(ROOT, today)
    for issue in issues:
        print(issue)
    print(f"Reader page review: {len(issues)} issue(s), {today} JST")
    sys.exit(bool(issues))
