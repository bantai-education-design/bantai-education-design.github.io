#!/usr/bin/env python3
"""Build the site-wide search index (search/site-index.json) from the published HTML pages.

- Walks every public HTML page; skips admin, drafts, templates, tests, scratch, monitor,
  and any page marked <meta name="robots" content="noindex">.
- Stores title, description, headings and the main text (trimmed) for each page.
- University entries are not copied here; the search page reads
  tools/university-database/search/universities.json directly.

Usage: python3 scripts/build_site_search_index.py [--check]
Run automatically on main by .github/workflows/auto-site-search.yml.
"""
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "search/site-index.json"
SKIP_TOP = {
    ".git", ".github", ".agents", "node_modules", "admin", "drafts", "templates", "tests", "scratch",
    "monitor", "docs", "data", "data-source", "downloads", "assets", "scripts", "book2", "for-parents",
    "for-teachers", "search", "services",
}
SKIP_ANY_DIR = {"node_modules", ".git"}
SKIP_FILES = {"index-new.html", "404.html"}
TEXT_LIMIT = 1600
CATEGORIES = [
    ("books/", "書籍"),
    ("columns/", "コラム"),
    ("products/", "製品・教材"),
    ("sports/", "スポーツ"),
    ("music/", "音楽"),
    ("tools/university-database/", "全国大学DB"),
    ("tools/school-database/", "全国学校DB"),
    ("tools/", "データベース"),
    ("resources/", "データベース"),
    ("school-research-resources/", "データベース"),
    ("databases/", "データベース"),
]
SITE_SUFFIX = re.compile(r"\s*[|｜]\s*(Ban\.?Tai[^|｜]*|全国大学データベース|全国学校データベース)\s*$")


class Extract(HTMLParser):
    SKIP = {"script", "style", "noscript", "svg", "template", "header", "footer", "nav", "form", "button", "select"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title, self.desc, self.robots, self.date = "", "", "", ""
        self.h1, self.heads, self.main_text, self.body_text = [], [], [], []
        self.stack, self.skip, self.in_main, self.in_title, self.cur_head = [], 0, 0, False, None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta":
            name = (a.get("name") or a.get("property") or "").lower()
            if name == "description":
                self.desc = a.get("content") or ""
            elif name == "robots":
                self.robots = (a.get("content") or "").lower()
            elif name in ("article:published_time", "date"):
                self.date = (a.get("content") or "")[:10]
            return
        if tag in ("br", "img", "input", "hr", "link", "source", "wbr"):
            return
        if tag == "title":
            self.in_title = True
        if tag in self.SKIP or "hidden" in a or a.get("aria-hidden") == "true":
            self.skip += 1
            self.stack.append((tag, True))
            return
        self.stack.append((tag, False))
        if tag == "main" or a.get("role") == "main":
            self.in_main += 1
        if tag in ("h1", "h2", "h3"):
            self.cur_head = [tag, []]
        if tag == "time" and a.get("datetime") and not self.date:
            self.date = a["datetime"][:10]

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        if all(t != tag for t, _ in self.stack):
            return  # stray end tag (e.g. </p> after an implicit close): ignore
        while self.stack:
            t, skipped = self.stack.pop()
            if skipped:
                self.skip -= 1
            elif t == "main":
                self.in_main -= 1
            if t in ("h1", "h2", "h3") and self.cur_head and self.cur_head[0] == t:
                text = squash(" ".join(self.cur_head[1]))
                if text:
                    (self.h1 if t == "h1" else self.heads).append(text)
                self.cur_head = None
            if t == tag:
                break

    def handle_data(self, data):
        if self.in_title:
            self.title += data
            return
        if self.skip:
            return
        if self.cur_head:
            self.cur_head[1].append(data)
        (self.main_text if self.in_main else self.body_text).append(data)


def squash(s):
    return re.sub(r"\s+", " ", s).strip()


def category(rel):
    for prefix, label in CATEGORIES:
        if rel.startswith(prefix):
            return label
    return "サイト案内"


def url_of(rel):
    if rel == "index.html":
        return "/"
    if rel.endswith("/index.html"):
        return "/" + rel[: -len("index.html")]
    return "/" + rel


def pages():
    for path in sorted(ROOT.rglob("*.html")):
        rel = path.relative_to(ROOT).as_posix()
        parts = rel.split("/")
        if parts[0] in SKIP_TOP or any(part in SKIP_ANY_DIR for part in parts[:-1]) or path.name in SKIP_FILES:
            continue
        yield rel, path


def sitemap_dates():
    try:
        xml = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    except OSError:
        return {}
    out = {}
    for loc, mod in re.findall(r"<loc>https?://[^/]+(/[^<]*)</loc>\s*<lastmod>([^<]+)</lastmod>", xml):
        out[loc] = mod[:10]
    return out


def build():
    rows = []
    lastmod = sitemap_dates()
    # Article keywords can be outside the text excerpt (e.g. a footer hashtag).
    meta = ROOT / "data" / "columns.json"
    tags = {}
    if meta.is_file():
        for item in json.loads(meta.read_text(encoding="utf-8")):
            key = item.get("url") or "/columns/" + item.get("slug", "") + "/"
            tags[key] = [t.strip() for t in item.get("tags", []) if isinstance(t, str) and t.strip()]
    for rel, path in pages():
        p = Extract()
        p.feed(path.read_text(encoding="utf-8", errors="ignore"))
        if "noindex" in p.robots:
            continue
        title = SITE_SUFFIX.sub("", squash(p.title)) or (p.h1[0] if p.h1 else "")
        if not title or (path.name == "detail.html" and len(" ".join(p.main_text).strip()) < 200):
            continue  # skip empty client-side templates (their entries are searched via the DB indexes)
        text = squash(" ".join(p.main_text) or " ".join(p.body_text))
        date = p.date or (re.search(r"(20\d\d)[./-](\d{1,2})[./-](\d{1,2})", text[:400]) or [None])[0]
        if date and not p.date:
            y, m, d = re.split(r"[./-]", date)
            date = f"{y}-{int(m):02d}-{int(d):02d}"
        excerpt = text[:TEXT_LIMIT]
        extra = " ".join(tag for tag in tags.get(url_of(rel), []) if tag not in excerpt)
        if extra:
            excerpt = (excerpt[:max(0, TEXT_LIMIT - len(extra) - 1)] + " " + extra).strip()[:TEXT_LIMIT]
        rows.append({
            "u": url_of(rel),
            "t": title,
            "d": squash(p.desc),
            "c": category(rel),
            "h": [h for h in (p.h1[1:] + p.heads) if h != title][:40],
            "x": excerpt,
            "dt": date or lastmod.get(url_of(rel), ""),
        })
    urls = [r["u"] for r in rows]
    assert len(urls) == len(set(urls)), "duplicate URLs"
    assert not any("/node_modules/" in u or u.startswith("/services/") for u in urls), "internal/node_modules URL leaked into site-index.json"
    order = {label: i for i, (_, label) in enumerate(CATEGORIES)}
    rows.sort(key=lambda r: (order.get(r["c"], 99), r["u"]))
    counts = {}
    for r in rows:
        counts[r["c"]] = counts.get(r["c"], 0) + 1
    return {"schema": "site-search-index-v1", "generator": "scripts/build_site_search_index.py", "total": len(rows), "categories": counts, "pages": rows}


def main():
    data = build()
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n"
    if "--check" in sys.argv:
        current = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
        sys.exit(0 if current == text else "search/site-index.json is out of date. Run scripts/build_site_search_index.py")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    print("wrote", OUT.relative_to(ROOT), data["total"], "pages", data["categories"], f"{len(text.encode()) // 1024}KB")


if __name__ == "__main__":
    main()
