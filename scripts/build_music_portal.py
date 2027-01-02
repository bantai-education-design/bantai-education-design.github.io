#!/usr/bin/env python3
"""Generate Ban.Tai MUSIC portal, official records archive, 2027 contest calendar, and 2027 events HTML pages."""
from __future__ import annotations

import argparse
import html
import json
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://bantai-education-design.github.io"
DATA_DIR = ROOT / "music" / "data"
REGISTRY_PATH = DATA_DIR / "registry.json"
CALENDAR_PATH = DATA_DIR / "calendar-2027.json"
EVENTS_PATH = DATA_DIR / "events-2027.json"

GA4_SNIPPET = """  <!-- Google tag (gtag.js) -->
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-KPGJ0R2KXR"></script>
  <script>
    (function() {
      try {
        var url = new URL(window.location.href);
        var adminParam = url.searchParams.get('bantai_admin');
        if (adminParam === 'true') {
          localStorage.setItem('bantai_admin', 'true');
        } else if (adminParam === 'clear') {
          localStorage.removeItem('bantai_admin');
        }
        if (adminParam !== null) {
          url.searchParams.delete('bantai_admin');
          var cleanSearch = url.searchParams.toString();
          var newUrl = url.pathname + (cleanSearch ? '?' + cleanSearch : '') + url.hash;
          window.history.replaceState(null, '', newUrl);
        }
      } catch (e) {}
      var isLocal = window.location.hostname === 'localhost' ||
                    window.location.hostname === '127.0.0.1' ||
                    window.location.protocol === 'file:';
      var isExcluded = false;
      try {
        isExcluded = localStorage.getItem('bantai_admin') === 'true';
      } catch (e) {}
      if (isLocal || isExcluded) {
        window['ga-disable-G-KPGJ0R2KXR'] = true;
      }
    })();
    window.dataLayer = window.dataLayer || [];
    function gtag(){dataLayer.push(arguments);}
    gtag('js', new Date());
    gtag('config', 'G-KPGJ0R2KXR');
  </script>
  <script src="/assets/js/analytics-events.js" defer></script>"""


def esc(s: object) -> str:
    return html.escape(str(s if s is not None else ""), quote=True)


def render_header(current: str) -> str:
    links = [
        ("/music/", "音楽HOME", "home"),
        ("/music/records/", "大会公式記録", "records"),
        ("/music/records/marching-colorguard/2026/", "マーチング・カラーガード", "marching"),
        ("/music/calendar/", "コンクール予定", "calendar"),
        ("/music/events/", "音楽イベント", "events"),
        ("/products/music-tools/", "五線紙・教材", "tools"),
    ]
    nav_html = "\n        ".join(
        f'<a href="{href}"{" aria-current=\"page\"" if key == current else ""}>{label}</a>'
        for href, label, key in links
    )
    return f"""  <a class="skip" href="#main">本文へ移動</a>
  <header class="music-header">
    <div class="wrap music-header-row">
      <a class="music-brand" href="/music/">Ban.Tai <b>MUSIC</b></a>
      <nav class="music-nav" aria-label="Ban.Tai MUSIC メニュー">
        {nav_html}
      </nav>
      <a class="music-home-btn" href="/">← 公式HPへ</a>
    </div>
  </header>"""


def render_footer() -> str:
    return """  <footer class="music-footer">
    <div class="wrap">
      <div class="music-footer-grid">
        <div>
          <p class="music-brand" style="margin:0 0 8px">Ban.Tai <b>MUSIC</b></p>
          <p style="margin:0;font-size:.84rem;max-width:48ch">音楽コンクールの一次公式記録（吹奏楽・合唱・マーチングバンド・カラーガード・管弦楽・クラシック・国際大会）、年間コンクール予定、音楽祭・親子コンサート・講習会情報をまとめた Ban.Tai Education Design の公式音楽ポータルです。</p>
        </div>
        <nav class="music-footer-links" aria-label="フッターナビゲーション">
          <a href="/music/">音楽HOME</a>
          <a href="/music/records/">大会公式記録</a>
          <a href="/music/records/marching-colorguard/2026/">マーチング・カラーガード</a>
          <a href="/music/calendar/">コンクール予定</a>
          <a href="/music/events/">音楽イベント</a>
          <a href="/products/music-tools/">五線紙・音楽教材</a>
          <a href="/sports/">Ban.Tai SPORTS</a>
          <a href="/">Ban.Tai 公式HP</a>
        </nav>
      </div>
      <div class="music-footer-bottom">
        <span>© Ban.Tai Education Design.</span>
        <a href="#main" style="color:#e6c173;text-decoration:none">ページ上部へ ↑</a>
      </div>
    </div>
  </footer>
  <script src="/music/assets/music.js?v=20270102" defer></script>
  <script src="/assets/js/site-search-entry.js?v=20261220" defer></script>"""


def wrap_page(title: str, desc: str, url_path: str, current_nav: str, body_html: str, accent: str = "#e6c173", ld_json: str = "") -> str:
    canonical = f"{SITE}{url_path}"
    ld_block = f'\n  <script type="application/ld+json">\n{ld_json}\n  </script>' if ld_json else ""
    return f"""<!doctype html>
<html lang="ja">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{esc(title)} | Ban.Tai MUSIC</title>
  <meta name="description" content="{esc(desc)}">
  <link rel="canonical" href="{esc(canonical)}">
  <link rel="icon" type="image/png" href="/assets/images/favicon.png">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Ban.Tai Education Design">
  <meta property="og:locale" content="ja_JP">
  <meta property="og:title" content="{esc(title)} | Ban.Tai MUSIC">
  <meta property="og:description" content="{esc(desc)}">
  <meta property="og:url" content="{esc(canonical)}">
  <meta property="og:image" content="{SITE}/assets/images/staff-paper-v13-main.jpg">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(title)} | Ban.Tai MUSIC">
  <meta name="twitter:description" content="{esc(desc)}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;600;700;800&family=Noto+Serif+JP:wght@600;700&display=swap" rel="stylesheet" media="print" onload="this.media='all'">
  <noscript><link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;600;700;800&family=Noto+Serif+JP:wght@600;700&display=swap" rel="stylesheet"></noscript>
  <link rel="stylesheet" href="/music/assets/music.css?v=20270102-v3">
{GA4_SNIPPET}{ld_block}
</head>
<body style="--genre-accent:{esc(accent)}">
{render_header(current_nav)}
  <main id="main">
{body_html}
  </main>
{render_footer()}
</body>
</html>
"""


def gcal_url(name: str, start: str, end: str, location: str, official_url: str) -> str:
    s = start.replace("-", "")
    e = end.replace("-", "")
    params = urllib.parse.urlencode({
        "action": "TEMPLATE",
        "text": name,
        "dates": f"{s}/{e}",
        "location": location,
        "details": f"公式情報：{official_url}（Ban.Tai MUSIC より登録）",
    })
    return f"https://calendar.google.com/calendar/render?{params}"


def render_portal_top(reg: dict, cal: dict, evs: dict, editions_map: dict) -> str:
    pub_editions = [ed for g in reg["genres"] for ed in g.get("editions", []) if ed.get("status") == "published"]
    total_events = sum(editions_map[ed["dataFile"]]["stats"]["events"] for ed in pub_editions)
    total_entries = sum(editions_map[ed["dataFile"]]["stats"]["entries"] for ed in pub_editions)

    genre_cards = []
    for g in reg["genres"]:
        pubs = [ed for ed in g.get("editions", []) if ed.get("status") == "published"]
        if pubs:
            ed = pubs[0]
            st = editions_map[ed["dataFile"]]["stats"]
            badge = f'<span class="m-badge m-badge--gold">2026年 公開中（{st["events"]}大会・{st["entries"]}件）</span>'
            cta = f'<a class="m-link-pill" href="{esc(ed["url"])}">2026年 公式記録を見る →</a>'
        else:
            badge = '<span class="m-badge">2026年 順次追加予定</span>'
            cta = '<a class="m-link-pill" href="/music/records/">公開予定一覧を見る →</a>'
        genre_cards.append(f"""          <article class="m-card m-card--accent" style="--card-accent:{esc(g['accent'])}">
            {badge}
            <h3>{esc(g['number'])}｜{esc(g['name'])}</h3>
            <p>{esc(g['summary'])}</p>
            <div class="m-card-foot">{cta}</div>
          </article>""")

    cal_preview = []
    for it in cal["items"][:4]:
        cal_preview.append(f"""          <article class="m-card m-card--accent" style="--card-accent:{esc(it['accent'])}">
            <span class="m-badge">{esc(it['monthLabel'])} ｜ {esc(it['genreLabel'])}</span>
            <h3>{esc(it['name'])}</h3>
            <p>{esc(it['dateDisplay'])} ／ {esc(it['location'])}</p>
            <div class="m-card-foot">
              <a class="m-link-pill" href="{esc(it['officialUrl'])}" target="_blank" rel="noopener noreferrer">{esc(it['officialLabel'])} ↗</a>
            </div>
          </article>""")

    ev_preview = []
    for it in evs["items"][:4]:
        ev_preview.append(f"""          <article class="m-card m-card--accent" style="--card-accent:{esc(it['accent'])}">
            <span class="m-badge">{esc(it['monthLabel'])} ｜ {esc(it['genreLabel'])}</span>
            <h3>{esc(it['name'])}</h3>
            <p>{esc(it['summary'])}</p>
            <div class="m-card-foot">
              <a class="m-link-pill" href="{esc(it['officialUrl'])}" target="_blank" rel="noopener noreferrer">{esc(it['officialLabel'])} ↗</a>
            </div>
          </article>""")

    body = f"""    <section class="m-hero">
      <div class="wrap">
        <nav class="m-crumb" aria-label="現在位置">
          <a href="/">Ban.Tai 公式HP</a><span aria-hidden="true">›</span><span aria-current="page">Ban.Tai MUSIC</span>
        </nav>
        <div class="m-hero-grid">
          <div>
            <p class="m-eyebrow">BAN.TAI MUSIC / ARCHIVE, CALENDAR &amp; EVENTS</p>
            <h1>音楽の公式記録を残し、<br>次の舞台と出会う。</h1>
            <p class="m-lead">吹奏楽・合唱・マーチングバンド・カラーガード・バトントワーリング・管弦楽・和太鼓とお囃子・箏曲・軽音楽・クラシック・国際コンクールの詳しい解説と一次公式記録、2027年コンクール日程・音楽イベント案内を収録した独立型の音楽ポータルです。</p>
            <p class="m-meta-note">最終照合日：{esc(reg['updatedAt'])} ／ すべての大会結果・日程は主催団体の一次公式発表に基づき整備しています。</p>
            <div class="m-hero-actions">
              <a class="m-btn" href="/music/records/">2026年 公式大会記録を見る →</a>
              <a class="m-btn m-btn-ghost" href="/music/calendar/">2027年 コンクール予定</a>
              <a class="m-btn m-btn-ghost" href="/music/events/">2027年 音楽イベント案内</a>
            </div>
          </div>
          <div class="m-kpi-grid" aria-label="収録状況">
            <div class="m-kpi"><strong>{len(pub_editions)} / {len(reg['genres'])}</strong><span>2026年 公式記録 公開ジャンル</span></div>
            <div class="m-kpi"><strong>{total_entries:,}</strong><span>一次公式記録 収録団体・入賞件数</span></div>
            <div class="m-kpi"><strong>{len(cal['items'])}</strong><span>2027年 主要コンクール予定</span></div>
            <div class="m-kpi"><strong>{len(evs['items'])}</strong><span>2027年 注目音楽祭・イベント</span></div>
          </div>
        </div>
      </div>
    </section>

    <section class="m-section">
      <div class="wrap">
        <div class="m-sec-head">
          <p class="m-eyebrow" style="color:#4324c7">THREE PILLARS</p>
          <h2>Ban.Tai MUSIC の3つの柱</h2>
          <p>「過去の公式記録を調べる」「これからのコンクール日程を把握する」「生演奏や講習会に参加する」を一貫して支えます。</p>
        </div>
        <div class="m-grid-3">
          <article class="m-card m-card--accent" style="--card-accent:#e6c173">
            <span class="m-badge m-badge--gold">01 / OFFICIAL RECORDS</span>
            <h3>音楽大会 公式記録＆分野別ガイド</h3>
            <p>吹奏楽・合唱・マーチング・カラーガード・バトントワーリング・和太鼓・お囃子・箏曲・軽音楽・クラシックまで、各分野の詳しい解説と見どころ、全国大会の一次公式記録を高速検索できます。</p>
            <div class="m-card-foot"><a class="m-link-pill" href="/music/records/">公式記録アーカイブへ →</a></div>
          </article>
          <article class="m-card m-card--accent" style="--card-accent:#6d4aff">
            <span class="m-badge">02 / CONTEST CALENDAR</span>
            <h3>2027年 コンクール年間予定</h3>
            <p>吹奏楽・合唱・マーチングバンド・カラーガード・学校合奏・クラシック個人・国際コンクールの2027年公式日程と会場、要項リンクを一覧。Googleカレンダー登録や .ics 出力にも対応。</p>
            <div class="m-card-foot"><a class="m-link-pill" href="/music/calendar/">コンクール予定表へ →</a></div>
          </article>
          <article class="m-card m-card--accent" style="--card-accent:#10b981">
            <span class="m-badge m-badge--live">03 / MUSIC EVENTS</span>
            <h3>音楽祭・演奏会・講習会案内</h3>
            <p>ベートーヴェン没後200年となる2027年の主要音楽祭、親子・子ども向けオーケストラ公演、全国高総文祭、指導者向け講習会を地域・対象別に探せます。</p>
            <div class="m-card-foot"><a class="m-link-pill" href="/music/events/">音楽イベント案内へ →</a></div>
          </article>
        </div>
      </div>
    </section>

    <section class="m-section m-section-white">
      <div class="wrap">
        <div class="m-sec-head">
          <p class="m-eyebrow" style="color:#4324c7">OFFICIAL RECORDS BY GENRE</p>
          <h2>ジャンル別の2026年 公式大会記録</h2>
          <p>一次公式発表と照合した各ジャンルの公式記録ページへ移動できます（現在 {total_events} 大会・{total_entries:,} 件を収録）。</p>
        </div>
        <div class="m-grid-3">
{chr(10).join(genre_cards)}
        </div>
      </div>
    </section>

    <section class="m-section">
      <div class="wrap">
        <div class="m-sec-head">
          <p class="m-eyebrow" style="color:#4324c7">UPCOMING 2027 CONTESTS</p>
          <h2>2027年 注目コンクール予定（抜粋）</h2>
          <p>全日本吹奏楽・Nコン・全日本合唱・浜松国際ピアノなど、2027年の公式発表日程を時系列で掲載しています。</p>
        </div>
        <div class="m-grid-2">
{chr(10).join(cal_preview)}
        </div>
        <p style="margin-top:18px"><a class="m-btn" href="/music/calendar/">2027年コンクール予定をすべて見る（全{len(cal['items'])}件） →</a></p>
      </div>
    </section>

    <section class="m-section m-section-white">
      <div class="wrap">
        <div class="m-sec-head">
          <p class="m-eyebrow" style="color:#4324c7">2027 FESTIVALS &amp; CONCERTS</p>
          <h2>2027年 注目の音楽祭・イベント（抜粋）</h2>
          <p>2027年はベートーヴェン没後200年。東京・春・音楽祭、ラ・フォル・ジュルネTOKYO第20回記念、PMF札幌、霧島、松本など全国の主要イベントを厳選収録。</p>
        </div>
        <div class="m-grid-2">
{chr(10).join(ev_preview)}
        </div>
        <p style="margin-top:18px"><a class="m-btn" href="/music/events/">音楽イベント・講習会をすべて見る（全{len(evs['items'])}件） →</a></p>
      </div>
    </section>

    <section class="m-section">
      <div class="wrap">
        <div class="m-sec-head">
          <p class="m-eyebrow" style="color:#4324c7">MUSIC FEATURES &amp; TOOLS</p>
          <h2>マーチング・カラーガード特集と音楽教材</h2>
          <p>全国大会の公式記録から日々の楽譜・五線紙づくりまで、音楽活動の現場を幅広く支えます。</p>
        </div>
        <div class="m-grid-3">
          <article class="m-card m-card--accent" style="--card-accent:#f472b6">
            <span class="m-badge m-badge--gold">新設ジャンル</span>
            <h3>マーチングバンド・カラーガード</h3>
            <p>第54回マーチングバンド全国大会（全100団体・得点付き）および第9回カラーガード（カラーフラッグ等）・マーチングパーカッション全国大会（全46団体）を収録しています。</p>
            <div class="m-card-foot"><a class="m-link-pill" href="/music/records/marching-colorguard/2026/">2026年 公式記録を開く →</a></div>
          </article>
          <article class="m-card m-card--accent" style="--card-accent:#e6c173">
            <span class="m-badge m-badge--gold">音楽教材ツール</span>
            <h3>楽譜・五線紙 作成メーカー＆音楽教材</h3>
            <p>授業・部活・合唱・個人練習に合わせて五線間隔や音部記号を自在に設計できる五線紙作成ツールと関連コラムをご紹介します。</p>
            <div class="m-card-foot">
              <a class="m-link-pill" href="/products/music-tools/">五線紙・音楽教材へ →</a>
              <a class="m-link-pill" href="/columns/first-music-staff-method/">音楽コラム →</a>
            </div>
          </article>
          <article class="m-card m-card--accent" style="--card-accent:#6d4aff">
            <span class="m-badge">2027年スケジュール</span>
            <h3>2027年 コンクール予定・音楽イベント</h3>
            <p>第10回カラーガード・マーチングパーカッション全国大会（高崎）や第75回全日本吹奏楽、第13回浜松国際ピアノなどの予定をカレンダー登録できます。</p>
            <div class="m-card-foot">
              <a class="m-link-pill" href="/music/calendar/">コンクール予定 →</a>
              <a class="m-link-pill" href="/music/events/">音楽イベント →</a>
            </div>
          </article>
        </div>
      </div>
    </section>"""

    ld = json.dumps({
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "Ban.Tai MUSIC｜音楽大会公式記録・コンクール予定・音楽イベント",
        "url": f"{SITE}/music/",
        "inLanguage": "ja",
    }, ensure_ascii=False, indent=2)
    return wrap_page("音楽大会公式記録・コンクール予定・音楽イベント", "吹奏楽・合唱・マーチング・カラーガード・バトントワーリング・和太鼓・お囃子・箏曲・軽音楽・クラシック・国際コンクールの詳しい解説と一次公式記録、2027年予定・イベントをまとめた Ban.Tai MUSIC ポータル。", "/music/", "home", body, "#e6c173", ld)


def render_records_hub(reg: dict, editions_map: dict) -> str:
    pub_editions = [ed for g in reg["genres"] for ed in g.get("editions", []) if ed.get("status") == "published"]
    total_events = sum(editions_map[ed["dataFile"]]["stats"]["events"] for ed in pub_editions)
    total_divs = sum(editions_map[ed["dataFile"]]["stats"]["divisions"] for ed in pub_editions)
    total_entries = sum(editions_map[ed["dataFile"]]["stats"]["entries"] for ed in pub_editions)

    cards = []
    for g in reg["genres"]:
        pubs = [ed for ed in g.get("editions", []) if ed.get("status") == "published"]
        if pubs:
            ed = pubs[0]
            st = editions_map[ed["dataFile"]]["stats"]
            status_html = f'<span class="m-badge m-badge--gold">公開中 ｜ {st["events"]}大会・{st["divisions"]}部門・{st["entries"]}件</span>'
            hl_html = f'<p style="font-size:.84rem;color:#2b3454">{esc(ed["highlights"])}</p>'
            btn_html = f'<a class="m-btn" href="{esc(ed["url"])}">{esc(ed["year"])}年 公式記録を開く →</a>'
        else:
            status_html = '<span class="m-badge">順次公開予定</span>'
            hl_html = ""
            btn_html = '<span style="font-size:.83rem;color:#525c7a">2026年公式記録を整備中</span>'
        cards.append(f"""          <article class="m-card m-card--accent" style="--card-accent:{esc(g['accent'])}">
            {status_html}
            <h3>{esc(g['number'])}｜{esc(g['name'])}（{esc(g['nameEn'])}）</h3>
            <p>{esc(g['summary'])}</p>
            {hl_html}
            <div class="m-card-foot">{btn_html}</div>
          </article>""")

    body = f"""    <section class="m-hero">
      <div class="wrap">
        <nav class="m-crumb" aria-label="現在位置">
          <a href="/">Ban.Tai 公式HP</a><span aria-hidden="true">›</span><a href="/music/">Ban.Tai MUSIC</a><span aria-hidden="true">›</span><span aria-current="page">公式大会記録アーカイブ</span>
        </nav>
        <div class="m-hero-grid">
          <div>
            <p class="m-eyebrow">OFFICIAL MUSIC RECORDS ARCHIVE</p>
            <h1>音楽大会 公式記録アーカイブ</h1>
            <p class="m-lead">全日本吹奏楽連盟・全日本合唱連盟・日本マーチングバンド協会（JMBA）・日本バトン協会・日本太鼓財団・全国高文連・全国高等学校軽音楽連盟・毎日新聞社・各国際音楽コンクール主催団体の一次公式発表に基づき、各分野の詳しい解説と大会結果を保存しています。</p>
            <p class="m-meta-note">最終更新日：{esc(reg['updatedAt'])} ／ すべての収録記録について自動件数照合（誤差0件）を実施しています。</p>
          </div>
          <div class="m-kpi-grid">
            <div class="m-kpi"><strong>{len(pub_editions)}</strong><span>公開ジャンル数</span></div>
            <div class="m-kpi"><strong>{total_events}</strong><span>収録公式大会数</span></div>
            <div class="m-kpi"><strong>{total_divs}</strong><span>収録部門数</span></div>
            <div class="m-kpi"><strong>{total_entries:,}</strong><span>収録団体・入賞件数</span></div>
          </div>
        </div>
      </div>
    </section>

    <section class="m-section">
      <div class="wrap">
        <div class="m-sec-head">
          <h2>ジャンル一覧（2026年 公式大会記録）</h2>
          <p>各ジャンルページでは、学校名・団体名・演奏者名・都道府県・支部・賞別での即時絞り込みができます。</p>
        </div>
        <div class="m-grid-2">
{chr(10).join(cards)}
        </div>
        <div class="m-notice" style="margin-top:26px">
          著作権および個人情報への配慮方針：本アーカイブは、各主催団体が公式に公表している審査結果・受賞団体・入賞者等の事実記録のみを掲載し、楽譜や歌詞等の著作物は転載しません。詳細は各大会ページの一次公式出典リンクをご参照ください。
        </div>
      </div>
    </section>"""

    return wrap_page("音楽大会 公式記録アーカイブ", "吹奏楽・合唱・管弦楽・クラシック・国際コンクールの公式審査結果を年度別にまとめた Ban.Tai MUSIC 公式記録アーカイブ。", "/music/records/", "records", body)


def render_edition_page(data: dict, url_path: str) -> str:
    g = data["genre"]
    st = data["stats"]

    group_pills = ['<button type="button" class="m-pill is-active" data-filter-type="group" data-filter-value="all" aria-pressed="true">すべて（' + str(st["events"]) + '大会）</button>']
    for grp in data["groups"]:
        cnt = sum(1 for ev in data["events"] if ev["group"] == grp["id"])
        group_pills.append(f'<button type="button" class="m-pill" data-filter-type="group" data-filter-value="{esc(grp["id"])}" aria-pressed="false">{esc(grp["label"])}（{cnt}）</button>')

    div_pills = ['<button type="button" class="m-pill is-active" data-filter-type="division" data-filter-value="all" aria-pressed="true">全部門</button>']
    for dv in data["divisions"]:
        div_pills.append(f'<button type="button" class="m-pill" data-filter-type="division" data-filter-value="{esc(dv["id"])}" aria-pressed="false">{esc(dv["label"])}</button>')

    award_pills = [
        '<button type="button" class="m-pill is-active" data-filter-type="award" data-filter-value="all" aria-pressed="true">すべて</button>',
        '<button type="button" class="m-pill" data-filter-type="award" data-filter-value="gold" aria-pressed="false">金賞・1位・最優秀</button>',
        '<button type="button" class="m-pill" data-filter-type="award" data-filter-value="silver" aria-pressed="false">銀賞・2位・優秀</button>',
        '<button type="button" class="m-pill" data-filter-type="award" data-filter-value="bronze" aria-pressed="false">銅賞・3位</button>',
    ]

    ev_cards = []
    for ev in data["events"]:
        div_blocks = []
        for idx, dv in enumerate(ev["divisions"]):
            open_attr = " open" if (ev.get("defaultOpen") and idx < 2) else ""
            ths = "".join(
                f'<th class="{"is-" + c.get("align", "left")}">{esc(c["label"])}</th>'
                for c in dv["columns"]
            )
            trs = []
            for r in dv["rows"]:
                tier = r.get("awardTier", "other")
                tds = []
                for c in dv["columns"]:
                    val = r.get(c["key"], "—")
                    cls = "is-" + c.get("align", "left")
                    if c.get("isAward"):
                        chip_cls = f"m-award-chip m-award-{tier}"
                        cell_html = f'<span class="{chip_cls}">{esc(val)}</span>'
                    else:
                        cell_html = esc(val)
                    tds.append(f'<td class="{cls}">{cell_html}</td>')
                trs.append(f'              <tr data-award-tier="{esc(tier)}">{"".join(tds)}</tr>')
            div_blocks.append(f"""          <details class="m-div-block" data-div-block data-division="{esc(dv['division'])}"{open_attr}>
            <summary class="m-div-summary"><span>{esc(dv['label'])}<span class="m-div-count" data-div-count>{len(dv['rows'])}件</span></span></summary>
            <div class="m-table-wrap">
              <table class="m-table">
                <thead><tr>{ths}</tr></thead>
                <tbody>
{chr(10).join(trs)}
                </tbody>
              </table>
            </div>
          </details>""")

        ev_cards.append(f"""        <article class="m-event-card" id="{esc(ev['id'])}" data-event-card data-group="{esc(ev['group'])}">
          <div class="m-event-head">
            <div>
              <span class="m-badge">{esc(ev['groupLabel'])}</span>
              <h3>{esc(ev['name'])}</h3>
              <p class="m-event-meta">日程：{esc(ev['dates'])} ／ 会場：{esc(ev['location'])} ／ 主催：{esc(ev['organizer'])}</p>
              <p class="m-event-note">{esc(ev['note'])}</p>
            </div>
            <a class="m-source-link" href="{esc(ev['sourceUrl'])}" target="_blank" rel="noopener noreferrer">{esc(ev['sourceLabel'])} ↗</a>
          </div>
{chr(10).join(div_blocks)}
        </article>""")

    rel_links = "".join(
        f'<a class="m-link-pill" href="{esc(rl["url"])}">{esc(rl["label"])} →</a>'
        for rl in data.get("relatedLinks", [])
    )

    guide_html = ""
    if data.get("guideSections"):
        gcards = []
        for sec in data["guideSections"]:
            paras = "\n".join(f"            <p>{esc(p)}</p>" for p in sec.get("body", []))
            pts_html = ""
            if sec.get("points"):
                lis = "\n".join(
                    f"              <li><strong>{esc(pt['label'])}</strong>{esc(pt['detail'])}</li>"
                    for pt in sec["points"]
                )
                pts_html = f'\n            <ul class="m-guide-points">\n{lis}\n            </ul>'
            eyebrow = f'<p class="m-eyebrow" style="color:#4324c7;margin:0">{esc(sec["eyebrow"])}</p>\n            ' if sec.get("eyebrow") else ""
            gcards.append(f"""          <article class="m-guide-card">
            {eyebrow}<h3>{esc(sec['title'])}</h3>
{paras}{pts_html}
          </article>""")
        guide_title = data.get("guideHeading") or f"{g['name']}の詳しい解説と見どころ"
        guide_lead = data.get("guideLead") or "競技・演奏の成り立ち、編成・楽器や手具の特徴、審査や鑑賞の着眼点をまとめています。"
        guide_html = f"""
    <section class="m-section m-guide-section" aria-label="分野の詳しい解説">
      <div class="wrap">
        <div class="m-sec-head">
          <p class="m-eyebrow" style="color:#4324c7">DETAILED GUIDE &amp; APPRECIATION</p>
          <h2>{esc(guide_title)}</h2>
          <p>{esc(guide_lead)}</p>
        </div>
        <div class="m-guide-grid">
{chr(10).join(gcards)}
        </div>
      </div>
    </section>"""

    body = f"""    <section class="m-hero">
      <div class="wrap">
        <nav class="m-crumb" aria-label="現在位置">
          <a href="/">Ban.Tai 公式HP</a><span aria-hidden="true">›</span><a href="/music/">Ban.Tai MUSIC</a><span aria-hidden="true">›</span><a href="/music/records/">公式記録アーカイブ</a><span aria-hidden="true">›</span><span aria-current="page">{esc(g['name'])} {esc(data['year'])}年</span>
        </nav>
        <div class="m-hero-grid">
          <div>
            <p class="m-eyebrow">OFFICIAL MUSIC RECORDS / {esc(g['nameEn'])} {esc(data['year'])}</p>
            <h1>{esc(data['title'])}</h1>
            <p class="m-lead">{esc(data['subtitle'])}</p>
            <p class="m-meta-note">{esc(data['sourceSummary'])}</p>
            <p class="m-meta-note">最終照合日：{esc(data['verifiedAt'])} ／ {esc(data['verificationLabel'])}</p>
          </div>
          <div class="m-kpi-grid">
            <div class="m-kpi"><strong>{st['events']}</strong><span>収録公式大会数</span></div>
            <div class="m-kpi"><strong>{st['divisions']}</strong><span>収録部門数</span></div>
            <div class="m-kpi"><strong>{st['entries']:,}</strong><span>収録団体・入賞件数</span></div>
            <div class="m-kpi"><strong>100%</strong><span>一次公式記録照合済み</span></div>
          </div>
        </div>
      </div>
    </section>{guide_html}

    <section class="m-section" data-music-records>
      <div class="wrap">
        <div class="m-toolbar" aria-label="記録の絞り込みと検索">
          <div class="m-filter-row">
            <span class="m-filter-label">大会区分</span>
            {"".join(group_pills)}
          </div>
          <div class="m-filter-row">
            <span class="m-filter-label">部門</span>
            {"".join(div_pills)}
          </div>
          <div class="m-filter-row">
            <span class="m-filter-label">受賞</span>
            {"".join(award_pills)}
          </div>
          <div class="m-search-row">
            <input class="m-search-input" type="search" data-music-search placeholder="{esc(data['searchPlaceholder'])}" aria-label="記録を検索">
            <button type="button" class="m-action-btn" data-expand-all>すべて展開</button>
            <button type="button" class="m-action-btn" data-collapse-all>折りたたむ</button>
            <button type="button" class="m-action-btn" data-reset-filters>条件を戻す</button>
          </div>
          <div class="m-status-bar">
            <span data-music-status role="status" aria-live="polite">表示中：{st['events']}大会・{st['entries']}件</span>
            <div style="display:flex;gap:8px;flex-wrap:wrap">{rel_links}</div>
          </div>
        </div>

{chr(10).join(ev_cards)}

        <div class="m-notice" style="margin-top:24px">
          {esc(data['coverageNote'])}
        </div>
      </div>
    </section>"""

    ld = json.dumps({
        "@context": "https://schema.org",
        "@type": "Dataset",
        "name": data["title"],
        "description": data["subtitle"],
        "url": f"{SITE}{url_path}",
        "inLanguage": "ja",
        "dateModified": data["verifiedAt"],
    }, ensure_ascii=False, indent=2)
    return wrap_page(data["title"], data["subtitle"], url_path, "marching" if g["id"] == "marching-colorguard" else "records", body, g["accent"], ld)


def render_calendar_page(cal: dict) -> str:
    genre_pills = [
        ("all", "全ジャンル"),
        ("wind-band", "吹奏楽"),
        ("chorus", "合唱"),
        ("marching-colorguard", "マーチング・カラーガード"),
        ("baton-twirling", "バトントワーリング"),
        ("orchestra", "管弦楽・合奏"),
        ("japanese-traditional", "和太鼓・お囃子・箏曲"),
        ("light-music", "軽音楽"),
        ("classical", "クラシック個人"),
        ("international", "国際コンクール"),
    ]
    target_pills = [
        ("all", "全対象"),
        ("elem", "小学生"),
        ("junior", "中学生"),
        ("high", "高校生"),
        ("univ", "大学・若手"),
        ("general", "一般・プロ"),
    ]

    cards = []
    for it in cal["items"]:
        gcal = gcal_url(it["name"], it["startDate"], it["endDate"], it["location"], it["officialUrl"])
        rec_btn = f'<a class="m-cal-btn" href="{esc(it["recordUrl"])}">2026年記録 →</a>' if it.get("recordUrl") else ""
        cards.append(f"""        <article class="m-schedule-card" style="--card-accent:{esc(it['accent'])}" data-schedule-item data-genre="{esc(it['genre'])}" data-targets="{esc(','.join(it['targets']))}" data-region="{esc(it['region'])}" data-fee="all" data-start="{esc(it['startDate'])}" data-end="{esc(it['endDate'])}">
          <div class="m-date-box">
            <span class="m-month">{esc(it['monthLabel'])}</span>
            <span class="m-days">{esc(it['dateDisplay'])}</span>
          </div>
          <div class="m-sched-body">
            <div class="m-sched-tags">
              <span class="m-badge" data-live-status>開催予定</span>
              <span class="m-badge m-badge--gold">{esc(it['genreLabel'])}</span>
              <span class="m-badge m-badge--silver">{esc(it['targetLabel'])}</span>
            </div>
            <h3>{esc(it['name'])}</h3>
            <p class="m-sched-meta">会場：{esc(it['location'])} ／ 主催：{esc(it['organizer'])}</p>
            <p class="m-sched-desc">{esc(it['summary'])}</p>
          </div>
          <div class="m-sched-actions">
            <a class="m-cal-btn" href="{esc(it['officialUrl'])}" target="_blank" rel="noopener noreferrer">{esc(it['officialLabel'])} ↗</a>
            <a class="m-cal-btn" href="{esc(gcal)}" target="_blank" rel="noopener noreferrer">Googleカレンダーに追加 ↗</a>
            <button type="button" class="m-cal-btn" data-ics-download data-id="{esc(it['id'])}" data-title="{esc(it['name'])}" data-start="{esc(it['startDate'])}" data-end="{esc(it['endDate'])}" data-location="{esc(it['location'])}" data-url="{esc(it['officialUrl'])}">予定ファイル(.ics)保存</button>
            {rec_btn}
          </div>
        </article>""")

    body = f"""    <section class="m-hero">
      <div class="wrap">
        <nav class="m-crumb" aria-label="現在位置">
          <a href="/">Ban.Tai 公式HP</a><span aria-hidden="true">›</span><a href="/music/">Ban.Tai MUSIC</a><span aria-hidden="true">›</span><span aria-current="page">2027年 コンクール予定</span>
        </nav>
        <div class="m-hero-grid">
          <div>
            <p class="m-eyebrow">MUSIC CONTEST CALENDAR 2027</p>
            <h1>{esc(cal['title'])}</h1>
            <p class="m-lead">{esc(cal['subtitle'])}</p>
            <p class="m-meta-note">最終確認日：{esc(cal['verifiedAt'])} ／ 終了した大会は日付に応じて自動で「開催終了」表示へ切り替わります。</p>
          </div>
          <div class="m-kpi-grid">
            <div class="m-kpi"><strong>{len(cal['items'])}</strong><span>2027年 主要コンクール</span></div>
            <div class="m-kpi"><strong>9</strong><span>対応音楽ジャンル</span></div>
            <div class="m-kpi"><strong>.ics</strong><span>カレンダー登録対応</span></div>
            <div class="m-kpi"><strong>100%</strong><span>公式一次発表リンク付き</span></div>
          </div>
        </div>
      </div>
    </section>

    <section class="m-section" data-music-schedule>
      <div class="wrap">
        <div class="m-toolbar">
          <div class="m-filter-row">
            <span class="m-filter-label">ジャンル</span>
            {"".join(f'<button type="button" class="m-pill{" is-active" if k=="all" else ""}" data-sfilter-type="genre" data-sfilter-value="{k}" aria-pressed="{"true" if k=="all" else "false"}">{v}</button>' for k,v in genre_pills)}
          </div>
          <div class="m-filter-row">
            <span class="m-filter-label">対象</span>
            {"".join(f'<button type="button" class="m-pill{" is-active" if k=="all" else ""}" data-sfilter-type="target" data-sfilter-value="{k}" aria-pressed="{"true" if k=="all" else "false"}">{v}</button>' for k,v in target_pills)}
          </div>
          <div class="m-search-row">
            <input class="m-search-input" type="search" data-schedule-search placeholder="大会名・会場・分野で検索（例：バトン、和太鼓、箏曲、軽音楽、カラーガード、幕張、浜松）" aria-label="コンクール予定を検索">
            <button type="button" class="m-action-btn" data-sreset>条件を戻す</button>
          </div>
          <div class="m-status-bar">
            <span data-schedule-status role="status" aria-live="polite">表示中：{len(cal['items'])}件</span>
            <a class="m-link-pill" href="/music/records/">2026年 公式大会記録へ →</a>
          </div>
        </div>

        <div class="m-schedule-list">
{chr(10).join(cards)}
        </div>

        <div class="m-notice" style="margin-top:24px">{esc(cal['note'])}</div>
      </div>
    </section>"""

    return wrap_page(cal["title"], cal["subtitle"], "/music/calendar/", "calendar", body, "#b794f4")


def render_events_page(evs: dict) -> str:
    cat_pills = [
        ("all", "全カテゴリ"),
        ("festival", "音楽祭・フェスティバル"),
        ("family", "親子・子ども向け演奏会"),
        ("school", "学校・学生演奏会"),
        ("workshop", "講習会・マスタークラス"),
    ]
    region_pills = [
        ("all", "全国・オンライン"),
        ("hokkaido", "北海道・東北"),
        ("kanto", "関東"),
        ("chubu", "中部・北陸"),
        ("kansai", "関西"),
        ("kyushu", "中国・四国・九州"),
        ("online", "全国・オンライン併用"),
    ]
    fee_pills = [
        ("all", "すべて"),
        ("free", "無料・整理券制"),
        ("mixed", "無料企画あり・有料併用"),
        ("paid", "有料公演"),
    ]

    cards = []
    for it in evs["items"]:
        gcal = gcal_url(it["name"], it["startDate"], it["endDate"], it["location"], it["officialUrl"])
        cards.append(f"""        <article class="m-schedule-card" style="--card-accent:{esc(it['accent'])}" data-schedule-item data-genre="{esc(it['genre'])}" data-targets="{esc(','.join(it['targets']))}" data-region="{esc(it['region'])}" data-fee="{esc(it['fee'])}" data-start="{esc(it['startDate'])}" data-end="{esc(it['endDate'])}">
          <div class="m-date-box">
            <span class="m-month">{esc(it['monthLabel'])}</span>
            <span class="m-days">{esc(it['dateDisplay'])}</span>
          </div>
          <div class="m-sched-body">
            <div class="m-sched-tags">
              <span class="m-badge" data-live-status>開催予定</span>
              <span class="m-badge m-badge--gold">{esc(it['genreLabel'])}</span>
              <span class="m-badge m-badge--silver">{esc(it['targetLabel'])}</span>
              <span class="m-badge m-badge--live">{esc(it['feeLabel'])}</span>
            </div>
            <h3>{esc(it['name'])}</h3>
            <p class="m-sched-meta">会場：{esc(it['location'])} ／ 主催：{esc(it['organizer'])}</p>
            <p class="m-sched-desc">{esc(it['summary'])}</p>
          </div>
          <div class="m-sched-actions">
            <a class="m-cal-btn" href="{esc(it['officialUrl'])}" target="_blank" rel="noopener noreferrer">{esc(it['officialLabel'])} ↗</a>
            <a class="m-cal-btn" href="{esc(gcal)}" target="_blank" rel="noopener noreferrer">Googleカレンダーに追加 ↗</a>
            <button type="button" class="m-cal-btn" data-ics-download data-id="{esc(it['id'])}" data-title="{esc(it['name'])}" data-start="{esc(it['startDate'])}" data-end="{esc(it['endDate'])}" data-location="{esc(it['location'])}" data-url="{esc(it['officialUrl'])}">予定ファイル(.ics)保存</button>
          </div>
        </article>""")

    body = f"""    <section class="m-hero">
      <div class="wrap">
        <nav class="m-crumb" aria-label="現在位置">
          <a href="/">Ban.Tai 公式HP</a><span aria-hidden="true">›</span><a href="/music/">Ban.Tai MUSIC</a><span aria-hidden="true">›</span><span aria-current="page">2027年 音楽イベント・演奏会案内</span>
        </nav>
        <div class="m-hero-grid">
          <div>
            <p class="m-eyebrow">MUSIC FESTIVALS, CONCERTS &amp; WORKSHOPS 2027</p>
            <h1>{esc(evs['title'])}</h1>
            <p class="m-lead">{esc(evs['subtitle'])}</p>
            <p class="m-meta-note">最終確認日：{esc(evs['verifiedAt'])} ／ 地域・カテゴリ・料金区分で絞り込み、予定をそのままカレンダーへ保存できます。</p>
          </div>
          <div class="m-kpi-grid">
            <div class="m-kpi"><strong>{len(evs['items'])}</strong><span>2027年 注目音楽イベント</span></div>
            <div class="m-kpi"><strong>200th</strong><span>ベートーヴェン没後200年</span></div>
            <div class="m-kpi"><strong>4</strong><span>イベントカテゴリ</span></div>
            <div class="m-kpi"><strong>100%</strong><span>公式一次発表確認済み</span></div>
          </div>
        </div>
      </div>
    </section>

    <section class="m-section" data-music-schedule>
      <div class="wrap">
        <div class="m-toolbar">
          <div class="m-filter-row">
            <span class="m-filter-label">カテゴリ</span>
            {"".join(f'<button type="button" class="m-pill{" is-active" if k=="all" else ""}" data-sfilter-type="genre" data-sfilter-value="{k}" aria-pressed="{"true" if k=="all" else "false"}">{v}</button>' for k,v in cat_pills)}
          </div>
          <div class="m-filter-row">
            <span class="m-filter-label">地域</span>
            {"".join(f'<button type="button" class="m-pill{" is-active" if k=="all" else ""}" data-sfilter-type="region" data-sfilter-value="{k}" aria-pressed="{"true" if k=="all" else "false"}">{v}</button>' for k,v in region_pills)}
          </div>
          <div class="m-filter-row">
            <span class="m-filter-label">料金区分</span>
            {"".join(f'<button type="button" class="m-pill{" is-active" if k=="all" else ""}" data-sfilter-type="fee" data-sfilter-value="{k}" aria-pressed="{"true" if k=="all" else "false"}">{v}</button>' for k,v in fee_pills)}
          </div>
          <div class="m-search-row">
            <input class="m-search-input" type="search" data-schedule-search placeholder="音楽祭名・地域・キーワードで検索（例：ベートーヴェン、サントリーホール、札幌、松本、子ども、講習会）" aria-label="音楽イベントを検索">
            <button type="button" class="m-action-btn" data-sreset>条件を戻す</button>
          </div>
          <div class="m-status-bar">
            <span data-schedule-status role="status" aria-live="polite">表示中：{len(evs['items'])}件</span>
            <a class="m-link-pill" href="/contact/">掲載希望の演奏会・講習会のご相談 →</a>
          </div>
        </div>

        <div class="m-schedule-list">
{chr(10).join(cards)}
        </div>

        <div class="m-notice" style="margin-top:24px">{esc(evs['note'])}</div>
      </div>
    </section>"""

    return wrap_page(evs["title"], evs["subtitle"], "/music/events/", "events", body, "#86efac")


def write_or_check(path: Path, content: str, check: bool) -> bool:
    if check:
        if not path.is_file():
            print(f"MISSING: {path.relative_to(ROOT)}")
            return False
        existing = path.read_text(encoding="utf-8")
        if existing != content:
            print(f"OUT OF SYNC: {path.relative_to(ROOT)}")
            return False
        return True
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")
    print(f"WROTE: {path.relative_to(ROOT)} ({len(content.encode('utf-8')):,} bytes)")
    return True


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    reg = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    cal = json.loads(CALENDAR_PATH.read_text(encoding="utf-8"))
    evs = json.loads(EVENTS_PATH.read_text(encoding="utf-8"))

    editions_map: dict[str, dict] = {}
    ok = True

    for g in reg["genres"]:
        for ed in g.get("editions", []):
            if ed.get("status") != "published":
                continue
            data = json.loads((ROOT / ed["dataFile"]).read_text(encoding="utf-8"))
            editions_map[ed["dataFile"]] = data
            out_path = ROOT / ed["url"].strip("/") / "index.html"
            ok &= write_or_check(out_path, render_edition_page(data, ed["url"]), args.check)

    ok &= write_or_check(ROOT / "music" / "index.html", render_portal_top(reg, cal, evs, editions_map), args.check)
    ok &= write_or_check(ROOT / "music" / "records" / "index.html", render_records_hub(reg, editions_map), args.check)
    ok &= write_or_check(ROOT / "music" / "calendar" / "index.html", render_calendar_page(cal), args.check)
    ok &= write_or_check(ROOT / "music" / "events" / "index.html", render_events_page(evs), args.check)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
