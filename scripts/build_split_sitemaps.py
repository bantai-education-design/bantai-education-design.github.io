#!/usr/bin/env python3
"""sitemap.xml（正本）から、分割サイトマップとHTMLのサイトマップページを作る。

作るもの
  sitemaps/pages.xml         固定ページ・製品・本・コラム・資料・スポーツなど
  sitemaps/universities.xml  大学データベース
  sitemaps/schools.xml       学校データベース
  sitemap-index.xml          上の3つをまとめた索引
  site-map/index.html        すべてのページへの普通のリンク集（Googleがリンクをたどって見つけられるように）

sitemap.xml は今までどおり scripts/update_sitemap_for_new_pages.py が更新する。
このスクリプトは sitemap.xml を読むだけで、書き換えない。

data/site-map-html-only.xml に書いたページ（大学データベースの個別ページ detail.html?id=… など）は、
HTMLのサイトマップページにだけ載せ、Googleに送る XML のサイトマップには入れない。
同じ1つのファイルを番号で切り替えるページを大量に送ると、サイトマップ全体が後回しにされやすいため（2026-12-28）。
"""
from __future__ import annotations

import html
import json
import re
import xml.etree.ElementTree as ET
from collections import OrderedDict
from pathlib import Path
from urllib.parse import urlparse, parse_qs

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://bantai-education-design.github.io"
NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
TEMPLATE_PAGE = ROOT / "privacy" / "index.html"

TITLE_SUFFIX_RE = re.compile(r"\s*[|｜]\s*Ban\.Tai(?: Education Design)?\s*$")


HTML_ONLY = ROOT / "data" / "site-map-html-only.xml"


def is_query_detail(loc: str) -> bool:
    """番号で中身を切り替えるページ（detail.html?id=… など）。XMLのサイトマップには入れない。"""
    return bool(urlparse(loc).query)


def read_entries(path: Path | None = None) -> list[dict]:
    path = path or (ROOT / "sitemap.xml")
    if not path.is_file():
        return []
    tree = ET.parse(path)
    out = []
    for url in tree.getroot().findall("sm:url", NS):
        loc = (url.findtext("sm:loc", default="", namespaces=NS) or "").strip()
        if not loc:
            continue
        out.append({
            "loc": loc,
            "lastmod": (url.findtext("sm:lastmod", default="", namespaces=NS) or "").strip(),
            "changefreq": (url.findtext("sm:changefreq", default="", namespaces=NS) or "").strip(),
            "priority": (url.findtext("sm:priority", default="", namespaces=NS) or "").strip(),
        })
    return out


def group_of(loc: str) -> str:
    path = urlparse(loc).path
    if path.startswith("/tools/university-database/"):
        return "universities"
    if path.startswith("/tools/school-database/"):
        return "schools"
    return "pages"


def write_urlset(path: Path, entries: list[dict]) -> None:
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for e in entries:
        parts = [f"<loc>{html.escape(e['loc'], quote=False)}</loc>"]
        if e["lastmod"]:
            parts.append(f"<lastmod>{e['lastmod']}</lastmod>")
        if e["changefreq"]:
            parts.append(f"<changefreq>{e['changefreq']}</changefreq>")
        if e["priority"]:
            parts.append(f"<priority>{e['priority']}</priority>")
        lines.append("  <url>" + "".join(parts) + "</url>")
    lines.append("</urlset>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_index(groups: "OrderedDict[str, list[dict]]") -> None:
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for name, entries in groups.items():
        if not entries:
            continue
        last = max((e["lastmod"] for e in entries if e["lastmod"]), default="")
        item = f"<loc>{SITE}/sitemaps/{name}.xml</loc>"
        if last:
            item += f"<lastmod>{last}</lastmod>"
        lines.append("  <sitemap>" + item + "</sitemap>")
    lines.append("</sitemapindex>")
    (ROOT / "sitemap-index.xml").write_text("\n".join(lines) + "\n", encoding="utf-8")


def load_university_names() -> dict[str, dict]:
    p = ROOT / "tools" / "university-database" / "search" / "universities.json"
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return {u.get("id"): u for u in data.get("universities", []) if u.get("id")}


def page_title(loc: str) -> str:
    path = urlparse(loc).path
    rel = path.lstrip("/")
    candidates = []
    if rel == "" or rel.endswith("/"):
        candidates.append(ROOT / rel / "index.html")
    else:
        candidates.append(ROOT / rel)
        candidates.append(ROOT / rel / "index.html")
    for c in candidates:
        if c.is_file():
            m = re.search(r"<title>(.*?)</title>", c.read_text(encoding="utf-8", errors="ignore"), re.S)
            if m:
                t = html.unescape(re.sub(r"\s+", " ", m.group(1))).strip()
                t = TITLE_SUFFIX_RE.sub("", t).strip()
                if t:
                    return t
    return path


SECTION_ORDER = [
    ("main", "サイトの案内"),
    ("products", "製品・教材"),
    ("books", "書籍"),
    ("columns", "コラム"),
    ("resources", "教科書・学習資料"),
    ("databases", "教育データベース・検索"),
    ("sports", "スポーツ・全国大会ガイド"),
    ("schools", "全国学校データベース"),
    ("universities", "大学データベース"),
]


def section_of(loc: str) -> str:
    path = urlparse(loc).path
    first = path.strip("/").split("/")[0] if path.strip("/") else ""
    if path.startswith("/tools/university-database/"):
        return "universities"
    if path.startswith("/tools/school-database/"):
        return "schools"
    if first in ("products", "monitor"):
        return "products"
    if first == "books":
        return "books"
    if first == "columns":
        return "columns"
    if first in ("resources", "school-research-resources"):
        return "resources"
    if first in ("tools", "databases"):
        return "databases"
    if first == "sports":
        return "sports"
    return "main"


def build_html(entries: list[dict]) -> str:
    unis = load_university_names()
    sections: "OrderedDict[str, list[tuple[str, str, str]]]" = OrderedDict((k, []) for k, _ in SECTION_ORDER)
    for e in entries:
        loc = e["loc"]
        if urlparse(loc).path == "/site-map/":
            continue
        sec = section_of(loc)
        q = parse_qs(urlparse(loc).query)
        uid = (q.get("id") or [""])[0]
        sub = ""
        if uid and uid in unis:
            u = unis[uid]
            label = u.get("name") or uid
            sub = u.get("prefecture") or ""
        elif urlparse(loc).path in ("", "/"):
            label = "トップページ（ホーム）"
        else:
            label = page_title(loc)
        href = loc[len(SITE):] if loc.startswith(SITE) else loc
        sections[sec].append((label, href, sub))

    parts = []
    toc = []
    for key, heading in SECTION_ORDER:
        items = sections[key]
        if not items:
            continue
        toc.append(f'<a href="#sec-{key}">{html.escape(heading)}（{len(items)}）</a>')
        parts.append(f'<section class="sitemap-block" id="sec-{key}"><h2>{html.escape(heading)}<span>{len(items)}ページ</span></h2>')
        if key == "universities":
            # 大学は都道府県ごとにまとめる。一覧・案内ページは先頭に置く
            plain = [i for i in items if not i[2]]
            by_pref: "OrderedDict[str, list]" = OrderedDict()
            for i in items:
                if i[2]:
                    by_pref.setdefault(i[2], []).append(i)
            if plain:
                parts.append("<ul>" + "".join(
                    f'<li><a href="{html.escape(h)}">{html.escape(l)}</a></li>' for l, h, _ in plain) + "</ul>")
            for pref, lst in by_pref.items():
                parts.append(f"<h3>{html.escape(pref)}（{len(lst)}校）</h3><ul class=\"sitemap-cols\">" + "".join(
                    f'<li><a href="{html.escape(h)}">{html.escape(l)}</a></li>' for l, h, _ in lst) + "</ul>")
        else:
            cls = ' class="sitemap-cols"' if len(items) > 12 else ""
            parts.append(f"<ul{cls}>" + "".join(
                f'<li><a href="{html.escape(h)}">{html.escape(l)}</a></li>' for l, h, _ in items) + "</ul>")
        parts.append("</section>")

    total = len(entries)
    body = (
        '<main><section class="page-hero"><div class="container"><div class="kicker">Ban.Tai Education Design</div>'
        '<h1>サイトマップ（全ページ一覧）</h1>'
        f'<p class="lead">公式サイトの全{total}ページを、種類ごとに一覧にしています。探しているページが見つからないときにご利用ください。</p>'
        '</div></section><section class="section"><div class="container">'
        '<nav class="sitemap-toc" aria-label="サイトマップの目次">' + "".join(toc) + "</nav>"
        + "".join(parts) +
        "</div></section></main>"
    )
    style = (
        "<style>"
        ".sitemap-toc{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 28px}"
        ".sitemap-toc a{padding:6px 12px;border:1px solid #c9d8ce;border-radius:999px;background:#fff;text-decoration:none;font-size:.9rem}"
        ".sitemap-block{margin:0 0 36px;padding:24px;border:1px solid #d8ccb2;border-radius:14px;background:#fffdf8}"
        ".sitemap-block h2{display:flex;align-items:baseline;gap:12px;margin:0 0 14px;font-size:1.3rem}"
        ".sitemap-block h2 span{font-size:.85rem;color:#6b5a3a;font-weight:400}"
        ".sitemap-block h3{margin:18px 0 8px;font-size:1.02rem;color:#1f3d30}"
        ".sitemap-block ul{margin:0;padding-left:1.2em;line-height:1.9}"
        ".sitemap-cols{columns:2 320px;column-gap:32px}"
        ".sitemap-cols li{break-inside:avoid}"
        "@media(max-width:600px){.sitemap-block{padding:16px}.sitemap-cols{columns:1}}"
        "</style>"
    )

    tpl = TEMPLATE_PAGE.read_text(encoding="utf-8")
    head_end = tpl.index("<main>")
    foot_start = tpl.index("</main>") + len("</main>")
    head = tpl[:head_end]
    foot = tpl[foot_start:]
    head = re.sub(r"<title>.*?</title>", "<title>サイトマップ（全ページ一覧） | Ban.Tai Education Design</title>", head, count=1, flags=re.S)
    head = re.sub(r'<meta name="description" content="[^"]*">',
                  f'<meta name="description" content="Ban.Tai Education Design 公式サイトの全{total}ページ（製品・書籍・コラム・教育データベース・大学データベース）の一覧です。">'
                  f'<link rel="canonical" href="{SITE}/site-map/">' + style,
                  head, count=1)
    return "<!-- このページは scripts/build_split_sitemaps.py が sitemap.xml から自動で作ります。手で直さないでください。 -->\n" + head + body + foot


def main() -> int:
    entries = read_entries()
    xml_entries = [e for e in entries if not is_query_detail(e["loc"])]
    if len(xml_entries) != len(entries):
        print(f"注意：sitemap.xml に番号付きのページが {len(entries) - len(xml_entries)} 件あります。分割サイトマップには入れません。")
    groups: "OrderedDict[str, list[dict]]" = OrderedDict((k, []) for k in ("pages", "universities", "schools"))
    for e in xml_entries:
        groups[group_of(e["loc"])].append(e)
    for name, lst in groups.items():
        write_urlset(ROOT / "sitemaps" / f"{name}.xml", lst)
    write_index(groups)
    out = ROOT / "site-map" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    seen = {e["loc"] for e in entries}
    html_entries = entries + [e for e in read_entries(HTML_ONLY) if e["loc"] not in seen]
    out.write_text(build_html(html_entries), encoding="utf-8")
    print(json.dumps({k: len(v) for k, v in groups.items()}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
