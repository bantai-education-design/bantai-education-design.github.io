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
PRESCHOOL_PATH = DATA_DIR / "preschool.json"
GUIDE_PATH = DATA_DIR / "guide.json"
PRACTICE_PATH = DATA_DIR / "practice.json"
JSDF_PATH = DATA_DIR / "jsdf-bands.json"
ORCH_PATH = DATA_DIR / "orchestras.json"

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
        ("/music/records/", "公式記録", "records"),
        ("/music/preschool/", "幼児", "preschool"),
        ("/music/elementary/", "小学生", "elementary"),
        ("/music/general/", "一般・大人", "general"),
        ("/music/guide/", "楽器図鑑・楽典", "guide"),
        ("/music/practice/", "参加・練習", "practice"),
        ("/music/orchestras/", "交響楽団", "orchestras"),
        ("/music/jsdf/", "自衛隊音楽隊", "jsdf"),
        ("/music/calendar/", "予定", "calendar"),
        ("/music/events/", "イベント", "events"),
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
          <a href="/music/preschool/">幼児・リトミック</a>
          <a href="/music/elementary/">小学生・親子向け</a>
          <a href="/music/general/">一般・社会人・シニア向け</a>
          <a href="/music/guide/">楽器図鑑＆やさしい楽典</a>
          <a href="/music/practice/">参加方法・練習会場・練習法</a>
          <a href="/music/orchestras/">日本の交響楽団（日程・案内）</a>
          <a href="/music/jsdf/">自衛隊（陸・海・空）音楽隊</a>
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
              <a class="m-btn m-btn-ghost" href="/music/preschool/">幼児・リトミック</a>
              <a class="m-btn m-btn-ghost" href="/music/elementary/">小学生・親子向け</a>
              <a class="m-btn m-btn-ghost" href="/music/general/">一般・大人・シニア</a>
              <a class="m-btn m-btn-ghost" href="/music/guide/">楽器図鑑・楽典</a>
              <a class="m-btn m-btn-ghost" href="/music/practice/">参加方法・練習会場</a>
              <a class="m-btn m-btn-ghost" href="/music/orchestras/">日本の交響楽団</a>
              <a class="m-btn m-btn-ghost" href="/music/jsdf/">陸海空 自衛隊音楽隊</a>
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
        <div class="m-grid-2" style="margin-top:20px">
          <article class="m-card m-card--accent" style="--card-accent:#f59e0b">
            <span class="m-badge m-badge--gold">未就学児・幼児向けガイド</span>
            <h3>幼児リトミック＆0歳からの音楽体験</h3>
            <p>0〜2歳・3〜4歳・5〜6歳の発達段階に合わせたリトミックと家庭の音遊び、0歳から入場できる2027年親子コンサート、はじめての五線紙教材をまとめて解説しています。</p>
            <div class="m-card-foot"><a class="m-btn" href="/music/preschool/">幼児・リトミックページを見る →</a></div>
          </article>
          <article class="m-card m-card--accent" style="--card-accent:#38bdf8">
            <span class="m-badge">初心者・学びの図鑑＆コラム</span>
            <h3>楽器図鑑（全19系統）＆やさしい楽典</h3>
            <p>木管・金管・弦楽器・打楽器＆カラーフラッグ・和楽器（箏・和太鼓・お囃子）・軽音楽の図鑑と、音符・拍子・音階・強弱・和音・間を学べる6章の楽典コラムを収録。</p>
            <div class="m-card-foot"><a class="m-btn" href="/music/guide/">楽器図鑑＆楽典ガイドを見る →</a></div>
          </article>
          <article class="m-card m-card--accent" style="--card-accent:#10b981">
            <span class="m-badge m-badge--live">小学生・親子向け特設ガイド</span>
            <h3>小学生が参加・鑑賞できる音楽大会とコンサート</h3>
            <p>全日本小学生バンドフェスティバル（全36校）、全日本合唱小学生部門（40団体）、Nコン小学校、マーチング・バトン・学校合奏・箏曲・学生音コン小学校の部、TBSこども音楽コンクール、サントリーホール「こども定期演奏会」までをまとめて解説しています。</p>
            <div class="m-card-foot"><a class="m-btn" href="/music/elementary/">小学生・親子向けページを見る →</a></div>
          </article>
          <article class="m-card m-card--accent" style="--card-accent:#6d4aff">
            <span class="m-badge">一般・社会人・シニア向け特設ガイド</span>
            <h3>大人・市民楽団・シニアの音楽大会と生涯音楽ガイド</h3>
            <p>職場・一般吹奏楽、全日本合唱一般部門、全日本おかあさんコーラス（全67団体・2027年は第50回女声ハーモニーフェス）、マーチング一般＆カラーガード一般、バトンOPEN、ピティナ・グランミューズ（大人ピアノ）、日本太鼓シニア（60歳以上）をまとめて解説しています。</p>
            <div class="m-card-foot"><a class="m-btn" href="/music/general/">一般・大人・シニア向けページを見る →</a></div>
          </article>
        </div>
        <div class="m-grid-3" style="margin-top:20px">
          <article class="m-card m-card--accent" style="--card-accent:#10b981">
            <span class="m-badge m-badge--live">実践ハウツー・現場の知恵</span>
            <h3>音楽大会の参加方法・練習会場の工夫・分野別の実践練習ガイド</h3>
            <p>個人コンクールや学校・市民楽団への参加手順、自宅の防音・制振、公民館・文化ホールピアノ開放・体育館マーチング・スタジオの賢い確保法、全分野に効く5ステップ練習法と本番前チェックリストを実践的にまとめました。</p>
            <div class="m-card-foot"><a class="m-btn" href="/music/practice/">参加方法・練習会場・練習法ガイドを見る →</a></div>
          </article>
          <article class="m-card m-card--accent" style="--card-accent:#e6c173">
            <span class="m-badge m-badge--gold">日本の交響楽団 特集</span>
            <h3>日本の代表的な交響楽団 演奏会日程・ガイド（2027年）</h3>
            <p>N響・読響・都響・東響・東京フィル・新日本フィル・日本フィル、大阪フィル・京響・名フィル・札響・仙台フィル・広響・九響まで全国14楽団の2027年公演日程とサントリーホール改修に伴う会場案内をまとめています。</p>
            <div class="m-card-foot"><a class="m-btn" href="/music/orchestras/">日本の交響楽団ページを見る →</a></div>
          </article>
          <article class="m-card m-card--accent" style="--card-accent:#38bdf8">
            <span class="m-badge m-badge--gold">陸・海・空 自衛隊音楽隊 特集</span>
            <h3>自衛隊（陸・海・空）音楽隊の演奏会ガイド＆2027年公演一覧</h3>
            <p>陸上自衛隊中央音楽隊・海上自衛隊東京音楽隊・航空自衛隊航空中央音楽隊および全国の方面・地方音楽隊の2027年定期演奏会や自衛隊音楽まつり（日本武道館）、入場無料・事前抽選応募のコツを詳しく解説しています。</p>
            <div class="m-card-foot"><a class="m-btn" href="/music/jsdf/">自衛隊（陸・海・空）音楽隊ページを見る →</a></div>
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
        ("orchestra", "日本の交響楽団"),
        ("jsdf", "自衛隊音楽隊（陸・海・空）"),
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
            <div class="m-kpi"><strong>6</strong><span>イベントカテゴリ</span></div>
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
            <input class="m-search-input" type="search" data-schedule-search placeholder="交響楽団・自衛隊音楽隊・音楽祭・地域で検索（例：N響、読響、京響、自衛隊、ベートーヴェン、サントリーホール）" aria-label="音楽イベントを検索">
            <button type="button" class="m-action-btn" data-sreset>条件を戻す</button>
          </div>
          <div class="m-status-bar">
            <span data-schedule-status role="status" aria-live="polite">表示中：{len(evs['items'])}件</span>
            <div style="display:flex;gap:8px;flex-wrap:wrap">
              <a class="m-link-pill" href="/music/orchestras/">日本の交響楽団 特設ガイドへ →</a>
              <a class="m-link-pill" href="/music/jsdf/">自衛隊（陸・海・空）音楽隊 特設ガイドへ →</a>
              <a class="m-link-pill" href="/contact/">掲載希望の演奏会・講習会のご相談 →</a>
            </div>
          </div>
        </div>

        <div class="m-schedule-list">
{chr(10).join(cards)}
        </div>

        <div class="m-notice" style="margin-top:24px">{esc(evs['note'])}</div>
      </div>
    </section>"""

    return wrap_page(evs["title"], evs["subtitle"], "/music/events/", "events", body, "#86efac")


def render_audience_page(mode: str, reg: dict, cal: dict, evs: dict) -> str:
    is_elem = mode == "elementary"
    target_key = "elem" if is_elem else "general"
    cal_items = [it for it in cal["items"] if target_key in it.get("targets", [])]
    ev_items = [it for it in evs["items"] if target_key in it.get("targets", [])]

    if is_elem:
        title = "小学生・親子向け 音楽コンクール・公式記録・コンサート案内"
        desc = "小学生が出場できる全国大会（バンドフェス・合唱・Nコン・マーチング・バトン・学校合奏・箏曲・和太鼓・ピアノ・バイオリン）の詳しい解説と2026年公式記録、2027年予定・親子コンサート案内。"
        url_path = "/music/elementary/"
        accent = "#10b981"
        eyebrow = "FOR ELEMENTARY STUDENTS & FAMILIES"
        hero_h1 = "小学生・親子で楽しむ音楽大会とコンサートの案内"
        hero_lead = "吹奏楽・金管バンド・合唱・マーチング・バトン・合奏・和太鼓・箏曲・ピアノ・バイオリンまで、小学生が主役となる全国大会の詳しい解説、2026年公式記録、2027年予定と親子向けオーケストラ公演をひとつにまとめました。"
        guide_cards = [
            (
                "01 / ELEMENTARY BAND & CHORUS",
                "学校のクラブや地域団で挑む合奏・合唱の全国舞台",
                [
                    "小学生の音楽活動には、学校の吹奏楽部・金管バンド部・合唱部・合奏部のほか、地域の少年少女合唱団やジュニアマーチングバンド、こども箏曲教室・ジュニア和太鼓団体など多様な入口があります。",
                    "全日本小学生バンドフェスティバル（座奏のステージ部門・動きのあるフロア部門）や全日本合唱コンクール小学生部門、NHK全国学校音楽コンクール（Nコン）、日本学校合奏コンクール、TBSこども音楽コンクールなど、順位だけでなく音楽づくりの到達度を讃える大会が多く、子どもたちの大きな成長の場になっています。"
                ],
                [
                    ("第45回 全日本小学生バンドフェスティバル（2026）", "ステージ部門22校（金賞9）・フロア部門14校（金賞6）の全36団体を吹奏楽2026ページに完全収録。鹿児島市立星峯西小が両部門金賞。"),
                    ("合唱・学校合奏（2026）", "全日本合唱小学生部門40団体、Nコン小学校金賞（日野市立平山小）、日本学校合奏小学校12校（文部科学大臣賞：習志野市立谷津小）を収録。")
                ],
            ),
            (
                "02 / MARCHING, BATON & TRADITIONAL",
                "マーチング・バトン・和太鼓・箏曲 ― 身体と伝統の音楽",
                [
                    "音楽と身体表現を融合させた「マーチングバンド全国大会（小学生の部30団体）」や「バトントワーリング全国大会（小学校の部・U-12）」では、広いアリーナいっぱいに描かれる隊形美と子どもたちの集中力が観客を魅了します。",
                    "また、和太鼓（日本太鼓ジュニアコンクール）や箏曲（全国小・中学生箏曲コンクール・福山）では、小学生の段階から日本の伝統楽器の響きと礼儀・作法に親しむ全国舞台が開かれています。"
                ],
                [
                    ("2026年 小学生の主な最高賞", "バトン小学校最優秀賞：金沢市立鞍月小（金賞・ノードロップ賞）、小中学生箏曲小学校個人金賞：森鳰真緒さん（野村小）、同団体金賞：西予市立野村小。"),
                    ("2026年 マーチング小学生の部", "第54回全国大会（クロコくんホール）全30団体の金・銀賞をマーチング・カラーガードページに完全収録。")
                ],
            ),
            (
                "03 / PIANO, VIOLIN & SOLO",
                "ピアノ・バイオリンの個人コンクールと学びの段階",
                [
                    "個人レッスンで学ぶ小学生には、毎日新聞社主催の「全日本学生音楽コンクール（ピアノ・バイオリン小学校の部）」や、未就学児（A2級）から小学1・2年（A1級）、3・4年（B級）、5・6年（C級）まで細かく段階が分かれる「ピティナ・ピアノコンペティション」が代表的な目標となっています。"
                ],
                [
                    ("第80回 全日本学生音楽コンクール（2026）", "ピアノ小学校の部1位：福田真大さん・熊谷歩実さん（同位1位）、バイオリン小学校の部1位：山形玲維さん。"),
                    ("家庭学習の五線紙ツール", "Ban.Taiの「楽譜・五線紙 作成メーカー」では、小学生が音符を大きく書きやすい広い五線紙を自宅で印刷できます。")
                ],
            ),
            (
                "04 / FAMILY CONCERTS 2027",
                "2027年 小学生・親子で生演奏を体験するコンサート",
                [
                    "コンクールに出るだけでなく、本格的なホールの生演奏を親子で聴く体験もかけがえのない財産です。2027年はベートーヴェン没後200年にあたり、サントリーホール「こども定期演奏会」（小学校1年生から入場可）やラ・フォル・ジュルネTOKYOの0歳からのコンサート、東京・春・音楽祭の子ども向けプログラムなど全国各地で充実した企画が予定されています。"
                ],
                [
                    ("サントリーホール「こども定期演奏会」2027", "テーマ「音楽が描く世界」。第101回「祭り」、第102回「物語」、第103回「いのち」（12/12 ベートーヴェン没後200年）など全4回公演。")
                ],
            ),
        ]
        record_links = [
            ("吹奏楽 2026（小学生バンドフェス全36校）", "/music/records/wind-band/2026/#ajba-45-elem-festival-2026"),
            ("合唱 2026（全日本合唱小学生40団体・Nコン小）", "/music/records/chorus/2026/"),
            ("マーチング 2026（小学生の部30団体）", "/music/records/marching-colorguard/2026/"),
            ("バトントワーリング（小学校・U-12）", "/music/records/baton-twirling/2026/"),
            ("学校合奏 2026（小学校12校）", "/music/records/orchestra/2026/"),
            ("和太鼓・箏曲 2026（小中学生箏曲・ジュニア太鼓）", "/music/records/japanese-traditional/2026/"),
            ("クラシック個人 2026（学生音コン小学校の部）", "/music/records/classical/2026/"),
            ("五線紙・音楽教材ツール", "/products/music-tools/"),
        ]
    else:
        title = "一般・社会人・シニア向け 音楽大会・公式記録・生涯音楽ガイド"
        desc = "社会人・市民楽団・女声合唱団・シニアが出場・鑑賞できる全国大会（職場一般吹奏楽・一般合唱・おかあさんコーラス・マーチング一般・バトンOPEN・大人ピアノ・日本太鼓シニア）の詳しい解説と公式記録・2027年予定。"
        url_path = "/music/general/"
        accent = "#6d4aff"
        eyebrow = "FOR ADULTS, COMMUNITY ENSEMBLES & SENIORS"
        hero_h1 = "一般・社会人・シニアの音楽大会と生涯音楽ガイド"
        hero_lead = "学校を卒業してからも、仕事や子育て、定年後の時間を通じて音楽を楽しみ続ける社会人とシニアのための特集ページです。職場・一般吹奏楽、一般合唱、おかあさんコーラス（2027年より全日本女声ハーモニーフェスティバル）、マーチング一般、大人ピアノ、60歳以上の日本太鼓シニアまで詳しい解説と公式記録を収録しています。"
        guide_cards = [
            (
                "01 / WORKPLACE & COMMUNITY BANDS",
                "職場・市民吹奏楽団とマーチング一般の熱気",
                [
                    "日本の吹奏楽文化の大きな特徴は、学生時代の部活動で終わらず、企業楽団や市民吹奏楽団として生涯にわたって演奏を続ける層が非常に厚い点にあります。全日本吹奏楽コンクール「職場・一般の部」や「全日本アンサンブルコンテスト」では、仕事後に練習を重ねた社会人が圧巻の音楽表現を聴かせます。",
                    "マーチングバンド全国大会「一般の部（全20団体）」、カラーガード全国大会「一般の部（全15団体）」、バトントワーリング全国大会「OPEN（年齢制限なし）」でも、学生と社会人が一体となった高難度のショーが展開されます。"
                ],
                [
                    ("2026年 一般部門の主な最高賞", "第54回マーチング一般グランプリ（内閣総理大臣賞）：天理教愛町分教会吹奏楽団（96.20点）、カラーガード一般最優秀賞：創価エアレンデル、バトンOPEN内閣総理大臣賞：GENESIS。"),
                    ("吹奏楽 職場・一般の部", "第74回全日本吹奏楽コンクール職場・一般の部26団体（金賞10）と第49回アンサンブル職場・一般22団体を完全収録。")
                ],
            ),
            (
                "02 / COMMUNITY CHORUS & HARMONY",
                "一般合唱とおかあさんコーラス ― 2027年に第50回の節目",
                [
                    "全日本合唱コンクール一般部門は、少人数で緻密な響きを磨く「室内合唱」、女声・男声による「同声合唱」、厚みのある「混声合唱」の3区分に分かれ、全国から集う一般合唱団が競演します。",
                    "さらに1978年創設の「全日本おかあさんコーラス全国大会」は、地域の女声合唱団にとって憧れの全国舞台です。2026年の第49回福山大会（全67団体）を経て、第50回となる2027年からは「全日本女声ハーモニーフェスティバル」へ名称を改め、横浜みなとみらいホールで3日間にわたり開催されます。"
                ],
                [
                    ("第49回 全日本おかあさんコーラス（2026）", "第1日30団体・第2日37団体の全67団体（ひまわり賞23団体・オーディエンス賞・選考委員奨励賞含む）を合唱2026ページに完全収録。")
                ],
            ),
            (
                "03 / ADULT PIANO & SENIOR TAIKO",
                "大人のピアノ「グランミューズ」と60歳以上の日本太鼓シニア",
                [
                    "個人で挑戦できる一般・シニア向け全国大会も充実しています。ピティナ・ピアノコンペティションの「グランミューズ部門」は、23歳以上・40歳以上・45歳以上・55歳以上の年齢区分と経歴区分、さらに連弾部門まで用意され、社会人やシニアが愛奏曲で全国大会の舞台を目指せます。",
                    "和太鼓では、60歳以上の個人・団体のみが出場できる「日本太鼓シニアコンクール」が毎年開催され、長年培った深いバチさばきと音色で「名人位（内閣総理大臣賞）」を競います。"
                ],
                [
                    ("2026年 大人・シニア個人大会の頂点", "第50回ピティナ グランミューズ全国大会 全7カテゴリー第1位（白取晃司・浅田陽子・内山健・田村美和・田邊雅美・大橋亮介・岸田衛＆松隈有咲）、第23回日本太鼓シニア名人位：松波広美さん（愛知）。")
                ],
            ),
            (
                "04 / CITIZEN ORCHESTRAS & 2027 FESTIVALS",
                "ベートーヴェン没後200年 ― 2027年の市民参加・鑑賞ガイド",
                [
                    "2027年はベートーヴェン没後200年にあたる記念年です。東京・春・音楽祭やラ・フォル・ジュルネTOKYO、セイジ・オザワ松本フェスティバル、霧島国際音楽祭といった一流の音楽祭での鑑賞に加え、秋〜冬にかけて全国各都市で開催される市民参加型の「第九」合唱公演や市民オーケストラ特別公演に自ら参加する絶好の機会となります。"
                ],
                [
                    ("参加公募のタイミング", "年末の市民「第九」合唱団は5月〜8月頃に公募が始まる地域が多いため、春先から地元ホールや合唱連盟の案内を確認しておくと安心です。")
                ],
            ),
        ]
        record_links = [
            ("吹奏楽 2026（職場・一般26団体＆アンサンブル22団体）", "/music/records/wind-band/2026/"),
            ("合唱 2026（おかあさんコーラス67団体＆一般40団体）", "/music/records/chorus/2026/#jca-49-okasan-2026"),
            ("マーチング・カラーガード 2026（一般20＋15団体）", "/music/records/marching-colorguard/2026/"),
            ("バトントワーリング（OPEN 19団体）", "/music/records/baton-twirling/2026/"),
            ("クラシック個人 2026（ピティナ グランミューズ7部門）", "/music/records/classical/2026/#ptna-50-grandmuse-2026"),
            ("和太鼓 2026（日本太鼓シニア［60歳以上］13賞）", "/music/records/japanese-traditional/2026/#taiko-senior-23-2026"),
        ]

    gcards = []
    for eb, h3, paras, pts in guide_cards:
        p_html = "\n".join(f"            <p>{esc(p)}</p>" for p in paras)
        lis = "\n".join(f"              <li><strong>{esc(k)}</strong>{esc(v)}</li>" for k, v in pts)
        gcards.append(f"""          <article class="m-guide-card">
            <p class="m-eyebrow" style="color:#4324c7;margin:0">{esc(eb)}</p>
            <h3>{esc(h3)}</h3>
{p_html}
            <ul class="m-guide-points">
{lis}
            </ul>
          </article>""")

    rec_pills = "".join(f'<a class="m-link-pill" href="{esc(u)}">{esc(lbl)} →</a>' for lbl, u in record_links)

    def render_sched_cards(items: list[dict], show_rec: bool) -> str:
        out = []
        for it in items:
            gcal = gcal_url(it["name"], it["startDate"], it["endDate"], it["location"], it["officialUrl"])
            rec_btn = f'<a class="m-cal-btn" href="{esc(it["recordUrl"])}">関連公式記録 →</a>' if (show_rec and it.get("recordUrl")) else ""
            fee_badge = f'<span class="m-badge m-badge--live">{esc(it["feeLabel"])}</span>' if it.get("feeLabel") else ""
            out.append(f"""        <article class="m-schedule-card" style="--card-accent:{esc(it['accent'])}" data-schedule-item data-genre="{esc(it['genre'])}" data-targets="{esc(','.join(it['targets']))}" data-region="{esc(it['region'])}" data-fee="{esc(it.get('fee', 'all'))}" data-start="{esc(it['startDate'])}" data-end="{esc(it['endDate'])}">
          <div class="m-date-box">
            <span class="m-month">{esc(it['monthLabel'])}</span>
            <span class="m-days">{esc(it['dateDisplay'])}</span>
          </div>
          <div class="m-sched-body">
            <div class="m-sched-tags">
              <span class="m-badge" data-live-status>開催予定</span>
              <span class="m-badge m-badge--gold">{esc(it['genreLabel'])}</span>
              <span class="m-badge m-badge--silver">{esc(it['targetLabel'])}</span>
              {fee_badge}
            </div>
            <h3>{esc(it['name'])}</h3>
            <p class="m-sched-meta">会場：{esc(it['location'])} ／ 主催：{esc(it['organizer'])}</p>
            <p class="m-sched-desc">{esc(it['summary'])}</p>
          </div>
          <div class="m-sched-actions">
            <a class="m-cal-btn" href="{esc(it['officialUrl'])}" target="_blank" rel="noopener noreferrer">{esc(it['officialLabel'])} ↗</a>
            <a class="m-cal-btn" href="{esc(gcal)}" target="_blank" rel="noopener noreferrer">Googleカレンダーに追加 ↗</a>
            {rec_btn}
          </div>
        </article>""")
        return "\n".join(out)

    body = f"""    <section class="m-hero">
      <div class="wrap">
        <nav class="m-crumb" aria-label="現在位置">
          <a href="/">Ban.Tai 公式HP</a><span aria-hidden="true">›</span><a href="/music/">Ban.Tai MUSIC</a><span aria-hidden="true">›</span><span aria-current="page">{"小学生・親子向け" if is_elem else "一般・大人・シニア向け"}</span>
        </nav>
        <div class="m-hero-grid">
          <div>
            <p class="m-eyebrow">{eyebrow}</p>
            <h1>{esc(hero_h1)}</h1>
            <p class="m-lead">{esc(hero_lead)}</p>
            <p class="m-meta-note">最終更新日：{esc(reg['updatedAt'])} ／ すべての大会結果・日程は主催団体の一次公式発表に基づいています。</p>
            <div class="m-hero-actions">
              <a class="m-btn" href="#audience-calendar">2027年 対象コンクール予定を見る →</a>
              <a class="m-btn m-btn-ghost" href="#audience-events">2027年 対象イベント・演奏会</a>
              <a class="m-btn m-btn-ghost" href="{"/music/general/" if is_elem else "/music/elementary/"}">{"一般・大人向けを見る" if is_elem else "小学生・親子向けを見る"}</a>
            </div>
          </div>
          <div class="m-kpi-grid">
            <div class="m-kpi"><strong>{len(cal_items)}</strong><span>2027年 対象コンクール</span></div>
            <div class="m-kpi"><strong>{len(ev_items)}</strong><span>2027年 対象イベント・公演</span></div>
            <div class="m-kpi"><strong>{len(record_links)}</strong><span>収録公式記録ページ</span></div>
            <div class="m-kpi"><strong>100%</strong><span>一次公式発表照合済み</span></div>
          </div>
        </div>
      </div>
    </section>

    <section class="m-section m-guide-section">
      <div class="wrap">
        <div class="m-sec-head">
          <p class="m-eyebrow" style="color:#4324c7">DETAILED GUIDE</p>
          <h2>{"小学生が輝ける音楽の舞台と詳しいガイド" if is_elem else "一般・社会人・シニアの音楽活動と全国大会ガイド"}</h2>
          <p>{"参加の仕組みから鑑賞の楽しみ方、2026年全国大会のハイライトまで詳しく解説しています。" if is_elem else "生涯にわたって音楽を続けるための全国大会・フェスティバル・市民参加の仕組みを詳しく解説しています。"}</p>
        </div>
        <div class="m-guide-grid">
{chr(10).join(gcards)}
        </div>
        <div class="m-toolbar" style="margin-top:24px;margin-bottom:0">
          <div class="m-status-bar" style="border-top:0;padding-top:0">
            <span>{"小学生部門を収録している公式記録ページ一覧：" if is_elem else "一般・大人・シニア部門を収録している公式記録ページ一覧："}</span>
            <div style="display:flex;gap:8px;flex-wrap:wrap">{rec_pills}</div>
          </div>
        </div>
      </div>
    </section>

    <section class="m-section" id="audience-calendar" data-music-schedule>
      <div class="wrap">
        <div class="m-sec-head">
          <p class="m-eyebrow" style="color:#4324c7">2027 CONTEST SCHEDULE</p>
          <h2>{"2027年 小学生対象の主なコンクール予定" if is_elem else "2027年 一般・社会人・シニア対象の主な大会予定"}（{len(cal_items)}件）</h2>
          <p>主催団体の公式発表に基づく2027年の対象大会を時系列で一覧しています。</p>
        </div>
        <div class="m-schedule-list">
{render_sched_cards(cal_items, True)}
        </div>
      </div>
    </section>

    <section class="m-section m-section-white" id="audience-events">
      <div class="wrap">
        <div class="m-sec-head">
          <p class="m-eyebrow" style="color:#4324c7">2027 CONCERTS &amp; FESTIVALS</p>
          <h2>{"2027年 小学生・親子向けイベント・演奏会" if is_elem else "2027年 一般・大人向け音楽祭・演奏会・講習会"}（{len(ev_items)}件）</h2>
          <p>生演奏の鑑賞や参加・学びの機会としておすすめの2027年注目イベントです。</p>
        </div>
        <div class="m-schedule-list">
{render_sched_cards(ev_items, False)}
        </div>
      </div>
    </section>"""

    return wrap_page(title, desc, url_path, mode, body, accent)


def render_preschool_page(pre: dict) -> str:
    stage_cards = []
    for st in pre["stages"]:
        acts = "\n".join(f"              <li>{esc(a)}</li>" for a in st["activities"])
        stage_cards.append(f"""          <article class="m-card m-card--accent" style="--card-accent:{esc(pre['accent'])}">
            <span class="m-badge m-badge--gold">{esc(st['age'])} ｜ {esc(st['tag'])}</span>
            <h3>{esc(st['title'])}</h3>
            <p>{esc(st['body'])}</p>
            <ul class="m-guide-points" style="margin-top:8px">
{acts}
            </ul>
          </article>""")

    gcards = []
    for sec in pre["guideSections"]:
        paras = "\n".join(f"            <p>{esc(p)}</p>" for p in sec["body"])
        lis = "\n".join(f"              <li><strong>{esc(pt['label'])}</strong>{esc(pt['detail'])}</li>" for pt in sec["points"])
        gcards.append(f"""          <article class="m-guide-card">
            <p class="m-eyebrow" style="color:#4324c7;margin:0">{esc(sec['eyebrow'])}</p>
            <h3>{esc(sec['title'])}</h3>
{paras}
            <ul class="m-guide-points">
{lis}
            </ul>
          </article>""")

    ccards = []
    for c in pre["concerts2027"]:
        ccards.append(f"""          <article class="m-card m-card--accent" style="--card-accent:#10b981">
            <span class="m-badge m-badge--live">{esc(c['age'])}</span>
            <h3>{esc(c['title'])}</h3>
            <p style="font-size:.84rem;color:#4324c7;font-weight:700">{esc(c['season'])}</p>
            <p>{esc(c['detail'])}</p>
            <div class="m-card-foot">
              <a class="m-link-pill" href="{esc(c['url'])}" target="_blank" rel="noopener noreferrer">{esc(c['label'])} ↗</a>
            </div>
          </article>""")

    body = f"""    <section class="m-hero">
      <div class="wrap">
        <nav class="m-crumb" aria-label="現在位置">
          <a href="/">Ban.Tai 公式HP</a><span aria-hidden="true">›</span><a href="/music/">Ban.Tai MUSIC</a><span aria-hidden="true">›</span><span aria-current="page">幼児・未就学児（リトミック＆音楽体験）</span>
        </nav>
        <div class="m-hero-grid">
          <div>
            <p class="m-eyebrow">{esc(pre['eyebrow'])}</p>
            <h1>{esc(pre['title'])}</h1>
            <p class="m-lead">{esc(pre['subtitle'])}</p>
            <p class="m-meta-note">最終更新日：{esc(pre['updatedAt'])} ／ ご家庭での音遊びから音楽教室・親子コンサート選びまで実践的にまとめています。</p>
            <div class="m-hero-actions">
              <a class="m-btn" href="#preschool-stages">年齢別の音楽体験を見る →</a>
              <a class="m-btn m-btn-ghost" href="/music/elementary/">小学生・親子向けへ</a>
              <a class="m-btn m-btn-ghost" href="/music/guide/">楽器図鑑＆やさしい楽典</a>
            </div>
          </div>
          <div class="m-kpi-grid">
            <div class="m-kpi"><strong>0〜6歳</strong><span>3段階の発達別ガイド</span></div>
            <div class="m-kpi"><strong>3本柱</strong><span>リトミックの基礎解説</span></div>
            <div class="m-kpi"><strong>{len(pre['concerts2027'])}</strong><span>2027年 幼児向け注目企画</span></div>
            <div class="m-kpi"><strong>連動</strong><span>幼児向け五線紙ツール</span></div>
          </div>
        </div>
      </div>
    </section>

    <section class="m-section" id="preschool-stages">
      <div class="wrap">
        <div class="m-sec-head">
          <p class="m-eyebrow" style="color:#4324c7">BY AGE STAGE (0-6 YEARS)</p>
          <h2>年齢別・幼児期の音楽体験とご家庭の音遊び</h2>
          <p>発達の段階に合わせて無理なく楽しめるリズム遊び・聴く体験・就学前準備の目安です。</p>
        </div>
        <div class="m-grid-3">
{chr(10).join(stage_cards)}
        </div>
      </div>
    </section>

    <section class="m-section m-guide-section">
      <div class="wrap">
        <div class="m-sec-head">
          <p class="m-eyebrow" style="color:#4324c7">EURHYTHMICS &amp; PARENT GUIDE</p>
          <h2>リトミックの仕組みと教室選び・家庭での関わり方</h2>
          <p>「耳で聴き、身体で感じ、自分で表現する」幼児期音楽教育の核心をわかりやすく解説します。</p>
        </div>
        <div class="m-guide-grid">
{chr(10).join(gcards)}
        </div>
      </div>
    </section>

    <section class="m-section">
      <div class="wrap">
        <div class="m-sec-head">
          <p class="m-eyebrow" style="color:#4324c7">2027 CONCERTS &amp; DEBUT STAGES</p>
          <h2>2027年 0歳・未就学児から参加できる音楽イベント・入門ステージ</h2>
          <p>赤ちゃんや幼児でも安心して本格的な生演奏やピアノの舞台を体験できる2027年の主要企画です。</p>
        </div>
        <div class="m-grid-3">
{chr(10).join(ccards)}
        </div>
        <div class="m-toolbar" style="margin-top:24px;margin-bottom:0">
          <div class="m-status-bar" style="border-top:0;padding-top:0">
            <span>幼児期からの音楽学習に役立つ関連ページ：</span>
            <div style="display:flex;gap:8px;flex-wrap:wrap">
              <a class="m-link-pill" href="/products/music-tools/">幼児向け広い五線紙を作る（五線紙作成メーカー） →</a>
              <a class="m-link-pill" href="/columns/first-music-staff-method/">コラム：はじめての五線紙の学び方 →</a>
              <a class="m-link-pill" href="/music/elementary/">小学生・親子向けガイドへ →</a>
            </div>
          </div>
        </div>
      </div>
    </section>"""

    return wrap_page(pre["title"], pre["subtitle"], "/music/preschool/", "preschool", body, pre["accent"])


def render_guide_page(gd: dict) -> str:
    cat_pills = "".join(
        f'<button type="button" class="m-pill{" is-active" if c["id"]=="all" else ""}" data-sfilter-type="genre" data-sfilter-value="{esc(c["id"])}" aria-pressed="{"true" if c["id"]=="all" else "false"}">{esc(c["label"])}</button>'
        for c in gd["categories"]
    )
    inst_cards = []
    for ins in gd["instruments"]:
        inst_cards.append(f"""          <article class="m-guide-card" data-schedule-item data-genre="{esc(ins['cat'])}" data-targets="all" data-region="all" data-fee="all">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap">
              <span class="m-badge m-badge--gold">{esc(ins['catLabel'])}</span>
              <span style="font-size:.76rem;color:#525c7a;font-weight:700">{esc(ins['nameEn'])}</span>
            </div>
            <h3>{esc(ins['name'])}</h3>
            <ul class="m-guide-points">
              <li><strong>音域・編成の特徴</strong>{esc(ins['range'])}</li>
              <li><strong>音色と魅力</strong>{esc(ins['timbre'])}</li>
              <li><strong>合奏・舞台での役割</strong>{esc(ins['role'])}</li>
              <li><strong>活躍する主な分野</strong>{esc(ins['genres'])}</li>
              <li><strong>初めて触れる・聴くときのポイント</strong>{esc(ins['tip'])}</li>
            </ul>
          </article>""")

    theory_cards = []
    for ch in gd["theoryChapters"]:
        paras = "\n".join(f"            <p>{esc(p)}</p>" for p in ch["body"])
        theory_cards.append(f"""          <article class="m-guide-card">
            <p class="m-eyebrow" style="color:#4324c7;margin:0">{esc(ch['num'])} / MUSIC THEORY</p>
            <h3>{esc(ch['title'])}</h3>
            <p style="font-weight:700;color:#11172d">{esc(ch['lead'])}</p>
{paras}
            <ul class="m-guide-points">
              <li><strong>{esc(ch['boxTitle'])}</strong>{esc(ch['boxText'])}</li>
            </ul>
          </article>""")

    body = f"""    <section class="m-hero">
      <div class="wrap">
        <nav class="m-crumb" aria-label="現在位置">
          <a href="/">Ban.Tai 公式HP</a><span aria-hidden="true">›</span><a href="/music/">Ban.Tai MUSIC</a><span aria-hidden="true">›</span><span aria-current="page">楽器図鑑＆やさしい楽典</span>
        </nav>
        <div class="m-hero-grid">
          <div>
            <p class="m-eyebrow">{esc(gd['eyebrow'])}</p>
            <h1>{esc(gd['title'])}</h1>
            <p class="m-lead">{esc(gd['subtitle'])}</p>
            <p class="m-meta-note">最終更新日：{esc(gd['updatedAt'])} ／ 部活動の楽器選び、コンクール鑑賞の予習、大人の学び直しまで幅広く活用できます。</p>
            <div class="m-hero-actions">
              <a class="m-btn" href="#instrument-encyclopedia">楽器・手具図鑑を見る（全{len(gd['instruments'])}系統） →</a>
              <a class="m-btn m-btn-ghost" href="#music-theory">やさしい楽典コラム（全{len(gd['theoryChapters'])}章）</a>
              <a class="m-btn m-btn-ghost" href="/products/music-tools/">五線紙作成ツール</a>
            </div>
          </div>
          <div class="m-kpi-grid">
            <div class="m-kpi"><strong>{len(gd['instruments'])}</strong><span>収録楽器・手具系統</span></div>
            <div class="m-kpi"><strong>6</strong><span>楽器カテゴリ分類</span></div>
            <div class="m-kpi"><strong>{len(gd['theoryChapters'])}章</strong><span>やさしい楽典コラム</span></div>
            <div class="m-kpi"><strong>全世代</strong><span>幼児〜大人まで対応</span></div>
          </div>
        </div>
      </div>
    </section>

    <section class="m-section" id="instrument-encyclopedia" data-music-schedule>
      <div class="wrap">
        <div class="m-sec-head">
          <p class="m-eyebrow" style="color:#4324c7">INSTRUMENT &amp; EQUIPMENT ENCYCLOPEDIA</p>
          <h2>分野別 楽器・手具図鑑（全{len(gd['instruments'])}系統）</h2>
          <p>木管・金管・弦楽器・打楽器＆マーチング手具・和楽器・軽音楽まで、カテゴリ切替やキーワード検索で音色と役割を調べられます。</p>
        </div>
        <div class="m-toolbar">
          <div class="m-filter-row">
            <span class="m-filter-label">カテゴリ</span>
            {cat_pills}
          </div>
          <div class="m-search-row">
            <input class="m-search-input" type="search" data-schedule-search placeholder="楽器名・手具・キーワードで検索（例：フルート、ホルン、カラーフラッグ、箏、和太鼓、篠笛、ベース）" aria-label="楽器図鑑を検索">
            <button type="button" class="m-action-btn" data-sreset>条件を戻す</button>
          </div>
          <div class="m-status-bar">
            <span data-schedule-status role="status" aria-live="polite">表示中：{len(gd['instruments'])}件（全{len(gd['instruments'])}件）</span>
            <a class="m-link-pill" href="#music-theory">やさしい楽典コラムへ ↓</a>
          </div>
        </div>
        <div class="m-guide-grid">
{chr(10).join(inst_cards)}
        </div>
      </div>
    </section>

    <section class="m-section m-guide-section" id="music-theory">
      <div class="wrap">
        <div class="m-sec-head">
          <p class="m-eyebrow" style="color:#4324c7">EASY MUSIC THEORY COLUMN</p>
          <h2>やさしい楽典コラム ― 音楽のきほん全6章</h2>
          <p>音符と拍子、五線と音部記号、音階と調、強弱と速度、和音と純正律、フレーズと「間」まで、演奏にも鑑賞にもすぐ役立つ基礎をまとめました。</p>
        </div>
        <div class="m-guide-grid">
{chr(10).join(theory_cards)}
        </div>
        <div class="m-toolbar" style="margin-top:24px;margin-bottom:0">
          <div class="m-status-bar" style="border-top:0;padding-top:0">
            <span>楽典の学習を実践につなげる：</span>
            <div style="display:flex;gap:8px;flex-wrap:wrap">
              <a class="m-link-pill" href="/products/music-tools/">楽譜・五線紙 作成メーカーを見る →</a>
              <a class="m-link-pill" href="/music/practice/">大会の参加方法・練習会場・練習法ガイド →</a>
              <a class="m-link-pill" href="/columns/first-music-staff-method/">はじめての五線紙コラムを読む →</a>
              <a class="m-link-pill" href="/music/records/">全9ジャンルの公式記録へ →</a>
            </div>
          </div>
        </div>
      </div>
    </section>"""

    return wrap_page(gd["title"], gd["subtitle"], "/music/guide/", "guide", body, gd["accent"])


def render_practice_page(pr: dict) -> str:
    flow_cards = []
    for sec in pr["participationFlows"]:
        paras = "\n".join(f"            <p>{esc(p)}</p>" for p in sec["body"])
        lis = "\n".join(
            f"              <li><strong>{esc(pt['label'])}</strong>{esc(pt['detail'])}</li>"
            for pt in sec["points"]
        )
        flow_cards.append(f"""          <article class="m-guide-card">
            <p class="m-eyebrow" style="color:#4324c7;margin:0">{esc(sec['eyebrow'])}</p>
            <h3>{esc(sec['title'])}</h3>
{paras}
            <ul class="m-guide-points">
{lis}
            </ul>
          </article>""")

    cat_pills = "".join(
        f'<button type="button" class="m-pill{" is-active" if c["id"]=="all" else ""}" data-sfilter-type="genre" data-sfilter-value="{esc(c["id"])}" aria-pressed="{"true" if c["id"]=="all" else "false"}">{esc(c["label"])}</button>'
        for c in pr["categories"]
    )

    practice_cards = []
    for c in pr["cards"]:
        tips_html = []
        for t in c["tips"]:
            if "：" in t:
                head, tail = t.split("：", 1)
                tips_html.append(f"              <li><strong>{esc(head)}</strong>{esc(tail)}</li>")
            else:
                tips_html.append(f"              <li>{esc(t)}</li>")
        practice_cards.append(f"""          <article class="m-guide-card" data-schedule-item data-genre="{esc(c['cat'])}" data-targets="all" data-region="all" data-fee="all">
            <span class="m-badge m-badge--gold" style="align-self:flex-start">{esc(c['catLabel'])}</span>
            <h3>{esc(c['title'])}</h3>
            <p>{esc(c['summary'])}</p>
            <ul class="m-guide-points">
{chr(10).join(tips_html)}
            </ul>
          </article>""")

    venue_cnt = sum(1 for c in pr["cards"] if c["cat"] == "venue")
    method_cnt = sum(1 for c in pr["cards"] if c["cat"] == "method")

    body = f"""    <section class="m-hero">
      <div class="wrap">
        <nav class="m-crumb" aria-label="現在位置">
          <a href="/">Ban.Tai 公式HP</a><span aria-hidden="true">›</span><a href="/music/">Ban.Tai MUSIC</a><span aria-hidden="true">›</span><span aria-current="page">参加方法・練習会場・練習法ガイド</span>
        </nav>
        <div class="m-hero-grid">
          <div>
            <p class="m-eyebrow">{esc(pr['eyebrow'])}</p>
            <h1>{esc(pr['title'])}</h1>
            <p class="m-lead">{esc(pr['subtitle'])}</p>
            <p class="m-meta-note">最終更新日：{esc(pr['updatedAt'])} ／ 幼児・小学生・中高生・社会人・指導者の現場ですぐ活かせる実務ポイントをまとめています。</p>
            <div class="m-hero-actions">
              <a class="m-btn" href="#participation-flow">大会・団体への参加方法 →</a>
              <a class="m-btn m-btn-ghost" href="#practice-database">練習会場の工夫＆実践練習法</a>
              <a class="m-btn m-btn-ghost" href="/music/calendar/">2027年 コンクール予定</a>
            </div>
          </div>
          <div class="m-kpi-grid">
            <div class="m-kpi"><strong>{len(pr['participationFlows'])}</strong><span>対象別の参加ステップ</span></div>
            <div class="m-kpi"><strong>{venue_cnt}</strong><span>練習会場・防音の工夫</span></div>
            <div class="m-kpi"><strong>{method_cnt}</strong><span>分野別の実践練習法</span></div>
            <div class="m-kpi"><strong>100%</strong><span>現場で使える実践知見</span></div>
          </div>
        </div>
      </div>
    </section>

    <section class="m-section m-guide-section" id="participation-flow">
      <div class="wrap">
        <div class="m-sec-head">
          <p class="m-eyebrow" style="color:#4324c7">HOW TO PARTICIPATE</p>
          <h2>大会・コンクール・市民楽団への参加方法とマナー</h2>
          <p>個人エントリーから学校部活動、社会人の市民団体・公募公演、初めて鑑賞する際のポイントまでを整理しました。</p>
        </div>
        <div class="m-guide-grid">
{chr(10).join(flow_cards)}
        </div>
      </div>
    </section>

    <section class="m-section" id="practice-database" data-music-schedule>
      <div class="wrap">
        <div class="m-sec-head">
          <p class="m-eyebrow" style="color:#4324c7">VENUES, SOUNDPROOFING &amp; PRACTICE METHODS</p>
          <h2>練習会場の工夫・分野別の実践練習法・本番準備（全{len(pr['cards'])}テーマ）</h2>
          <p>自宅の防音・公共音楽室や体育館の確保法から、吹奏楽・合唱・マーチング・バトン・和太鼓・お囃子・箏曲・軽音楽の練習法まで検索・絞込みできます。</p>
        </div>
        <div class="m-toolbar">
          <div class="m-filter-row">
            <span class="m-filter-label">テーマ</span>
            {cat_pills}
          </div>
          <div class="m-search-row">
            <input class="m-search-input" type="search" data-schedule-search placeholder="キーワードで検索（例：防音、公民館、ピアノ開放、体育館、ノードロップ、口唱歌、録音、リード）" aria-label="練習会場・練習方法を検索">
            <button type="button" class="m-action-btn" data-sreset>条件を戻す</button>
          </div>
          <div class="m-status-bar">
            <span data-schedule-status role="status" aria-live="polite">表示中：{len(pr['cards'])}件（全{len(pr['cards'])}件）</span>
            <div style="display:flex;gap:8px;flex-wrap:wrap">
              <a class="m-link-pill" href="/music/guide/">楽器図鑑＆やさしい楽典 →</a>
              <a class="m-link-pill" href="/products/music-tools/">五線紙・音楽教材 →</a>
            </div>
          </div>
        </div>
        <div class="m-guide-grid">
{chr(10).join(practice_cards)}
        </div>
      </div>
    </section>"""

    return wrap_page(pr["title"], pr["subtitle"], "/music/practice/", "practice", body, pr["accent"])


def render_jsdf_page(jsdf: dict) -> str:
    guide_cards = []
    for sec in jsdf["guideSections"]:
        paras = "\n".join(f"            <p>{esc(p)}</p>" for p in sec["body"])
        lis = "\n".join(
            f"              <li><strong>{esc(pt['label'])}</strong>{esc(pt['detail'])}</li>"
            for pt in sec["points"]
        )
        guide_cards.append(f"""          <article class="m-guide-card">
            <p class="m-eyebrow" style="color:#4324c7;margin:0">{esc(sec['eyebrow'])}</p>
            <h3>{esc(sec['title'])}</h3>
{paras}
            <ul class="m-guide-points">
{lis}
            </ul>
          </article>""")

    branch_pills = [
        ("all", "すべて（陸・海・空）"),
        ("gsdf", "陸上自衛隊"),
        ("msdf", "海上自衛隊"),
        ("asdf", "航空自衛隊"),
        ("joint", "陸・海・空 合同"),
    ]
    region_pills = [
        ("all", "全国"),
        ("hokkaido", "北海道・東北"),
        ("kanto", "関東"),
        ("chubu", "中部・北陸"),
        ("kansai", "関西"),
        ("kyushu", "中国・四国・九州・沖縄"),
    ]
    fee_pills = [
        ("all", "すべて"),
        ("free", "入場無料（事前申込・抽選等）"),
        ("mixed", "有料・詳細は主催案内"),
    ]

    concert_cards = []
    for it in jsdf["concerts"]:
        gcal = gcal_url(it["name"], it["startDate"], it["endDate"], it["location"], it["officialUrl"])
        concert_cards.append(f"""        <article class="m-schedule-card" style="--card-accent:{esc(it['accent'])}" data-schedule-item data-genre="{esc(it['branch'])}" data-targets="all" data-region="{esc(it['region'])}" data-fee="{esc(it['fee'])}" data-start="{esc(it['startDate'])}" data-end="{esc(it['endDate'])}">
          <div class="m-date-box">
            <span class="m-month">{esc(it['monthLabel'])}</span>
            <span class="m-days">{esc(it['dateDisplay'])}</span>
          </div>
          <div class="m-sched-body">
            <div class="m-sched-tags">
              <span class="m-badge" data-live-status>開催予定</span>
              <span class="m-badge m-badge--gold">{esc(it['branchLabel'])}</span>
              <span class="m-badge m-badge--silver">{esc(it['targetLabel'])}</span>
              <span class="m-badge m-badge--live">{esc(it['feeLabel'])}</span>
            </div>
            <h3>{esc(it['name'])}</h3>
            <p class="m-sched-meta">会場：{esc(it['location'])} ／ 主催：{esc(it['organizer'])}</p>
            <p class="m-sched-desc">{esc(it['summary'])}</p>
            <p class="m-sched-meta" style="margin-top:6px;color:#334155">主な演目・出演：{esc(it['program'])}</p>
          </div>
          <div class="m-sched-actions">
            <a class="m-cal-btn" href="{esc(it['officialUrl'])}" target="_blank" rel="noopener noreferrer">{esc(it['officialLabel'])} ↗</a>
            <a class="m-cal-btn" href="{esc(gcal)}" target="_blank" rel="noopener noreferrer">Googleカレンダーに追加 ↗</a>
            <button type="button" class="m-cal-btn" data-ics-download data-id="{esc(it['id'])}" data-title="{esc(it['name'])}" data-start="{esc(it['startDate'])}" data-end="{esc(it['endDate'])}" data-location="{esc(it['location'])}" data-url="{esc(it['officialUrl'])}">予定ファイル(.ics)保存</button>
          </div>
        </article>""")

    dir_blocks = []
    for br in jsdf["directory"]:
        unit_cards = []
        for u in br["units"]:
            unit_cards.append(f"""          <article class="m-card m-card--accent" style="--card-accent:{esc(br['accent'])}">
            <span class="m-badge m-badge--silver">{esc(u['base'])}</span>
            <h3>{esc(u['name'])}</h3>
            <p style="font-size:.82rem;color:#4324c7;font-weight:700;margin:0 0 6px">主な活動範囲：{esc(u['coverage'])}</p>
            <p>{esc(u['detail'])}</p>
            <div class="m-card-foot">
              <a class="m-link-pill" href="{esc(u['url'])}" target="_blank" rel="noopener noreferrer">{esc(u['urlLabel'])} ↗</a>
            </div>
          </article>""")
        dir_blocks.append(f"""        <div style="margin-bottom:28px">
          <h3 style="margin:0 0 6px;font-size:1.15rem;color:#0b1024;border-left:4px solid {esc(br['accent'])};padding-left:10px">{esc(br['branchName'])}</h3>
          <p style="margin:0 0 14px;color:#525c7a;font-size:.92rem">{esc(br['summary'])}</p>
          <div class="m-grid-3">
{chr(10).join(unit_cards)}
          </div>
        </div>""")

    gsdf_cnt = sum(1 for c in jsdf["concerts"] if c["branch"] == "gsdf")
    msdf_cnt = sum(1 for c in jsdf["concerts"] if c["branch"] == "msdf")
    asdf_cnt = sum(1 for c in jsdf["concerts"] if c["branch"] == "asdf")

    body = f"""    <section class="m-hero">
      <div class="wrap">
        <nav class="m-crumb" aria-label="現在位置">
          <a href="/">Ban.Tai 公式HP</a><span aria-hidden="true">›</span><a href="/music/">Ban.Tai MUSIC</a><span aria-hidden="true">›</span><span aria-current="page">自衛隊（陸・海・空）音楽隊の演奏会</span>
        </nav>
        <div class="m-hero-grid">
          <div>
            <p class="m-eyebrow">{esc(jsdf['eyebrow'])}</p>
            <h1>{esc(jsdf['title'])}</h1>
            <p class="m-lead">{esc(jsdf['subtitle'])}</p>
            <p class="m-meta-note">最終確認日：{esc(jsdf['updatedAt'])} ／ 陸・海・空 自衛隊および防衛省の公式情報に基づき整備しています。</p>
            <div class="m-hero-actions">
              <a class="m-btn" href="#jsdf-concerts-2027">2027年 公演スケジュールを見る（{len(jsdf['concerts'])}公演） →</a>
              <a class="m-btn m-btn-ghost" href="#jsdf-overview">陸・海・空の特徴と応募のコツ</a>
              <a class="m-btn m-btn-ghost" href="#jsdf-directory">全国音楽隊ディレクトリ</a>
            </div>
          </div>
          <div class="m-kpi-grid">
            <div class="m-kpi"><strong>陸・海・空</strong><span>3自衛隊すべての音楽隊を網羅</span></div>
            <div class="m-kpi"><strong>{len(jsdf['concerts'])}</strong><span>2027年 主要公演（陸{gsdf_cnt}・海{msdf_cnt}・空{asdf_cnt}＋合同）</span></div>
            <div class="m-kpi"><strong>無料中心</strong><span>事前応募・抽選制の公演多数</span></div>
            <div class="m-kpi"><strong>.ics</strong><span>カレンダー登録＆公式リンク</span></div>
          </div>
        </div>
      </div>
    </section>

    <section class="m-section m-guide-section" id="jsdf-overview">
      <div class="wrap">
        <div class="m-sec-head">
          <p class="m-eyebrow" style="color:#4324c7">GUIDE TO JSDF BANDS</p>
          <h2>陸上・海上・航空 自衛隊音楽隊の特徴と演奏会応募ガイド</h2>
          <p>3自衛隊それぞれの編成・音色の魅力から、日本武道館「自衛隊音楽まつり」や無料抽選公演の応募のコツまで詳しく解説します。</p>
        </div>
        <div class="m-guide-grid">
{chr(10).join(guide_cards)}
        </div>
      </div>
    </section>

    <section class="m-section" id="jsdf-concerts-2027" data-music-schedule>
      <div class="wrap">
        <div class="m-sec-head">
          <p class="m-eyebrow" style="color:#4324c7">2027 CONCERT SCHEDULE</p>
          <h2>2027年 陸・海・空 自衛隊音楽隊 演奏会一覧（全{len(jsdf['concerts'])}公演）</h2>
          <p>所属（陸上・海上・航空・合同）、地域、キーワードで絞り込み、そのままGoogleカレンダーや .ics へ予定を保存できます。</p>
        </div>
        <div class="m-toolbar">
          <div class="m-filter-row">
            <span class="m-filter-label">所属</span>
            {"".join(f'<button type="button" class="m-pill{" is-active" if k=="all" else ""}" data-sfilter-type="genre" data-sfilter-value="{k}" aria-pressed="{"true" if k=="all" else "false"}">{v}</button>' for k,v in branch_pills)}
          </div>
          <div class="m-filter-row">
            <span class="m-filter-label">地域</span>
            {"".join(f'<button type="button" class="m-pill{" is-active" if k=="all" else ""}" data-sfilter-type="region" data-sfilter-value="{k}" aria-pressed="{"true" if k=="all" else "false"}">{v}</button>' for k,v in region_pills)}
          </div>
          <div class="m-filter-row">
            <span class="m-filter-label">料金</span>
            {"".join(f'<button type="button" class="m-pill{" is-active" if k=="all" else ""}" data-sfilter-type="fee" data-sfilter-value="{k}" aria-pressed="{"true" if k=="all" else "false"}">{v}</button>' for k,v in fee_pills)}
          </div>
          <div class="m-search-row">
            <input class="m-search-input" type="search" data-schedule-search placeholder="音楽隊名・会場・曲名・地域で検索（例：中央音楽隊、東京音楽隊、航空中央、武道館、舞鶴、札幌、八戸、那覇）" aria-label="自衛隊音楽隊の演奏会を検索">
            <button type="button" class="m-action-btn" data-sreset>条件を戻す</button>
          </div>
          <div class="m-status-bar">
            <span data-schedule-status role="status" aria-live="polite">表示中：{len(jsdf['concerts'])}件（全{len(jsdf['concerts'])}件）</span>
            <div style="display:flex;gap:8px;flex-wrap:wrap">
              <a class="m-link-pill" href="/music/events/">2027年 音楽イベント一覧へ →</a>
              <a class="m-link-pill" href="/music/records/wind-band/2026/">吹奏楽 公式記録 2026 →</a>
            </div>
          </div>
        </div>
        <div class="m-schedule-list">
{chr(10).join(concert_cards)}
        </div>
        <div class="m-notice" style="margin-top:24px">{esc(jsdf['note'])}</div>
      </div>
    </section>

    <section class="m-section m-section-white" id="jsdf-directory">
      <div class="wrap">
        <div class="m-sec-head">
          <p class="m-eyebrow" style="color:#4324c7">NATIONWIDE BAND DIRECTORY</p>
          <h2>全国の陸・海・空 自衛隊音楽隊 拠点と公式案内</h2>
          <p>お住まいの地域を担当する音楽隊の公式サイトから、最新の定期演奏会・ふれあいコンサート募集案内を確認できます。</p>
        </div>
{chr(10).join(dir_blocks)}
      </div>
    </section>"""

    return wrap_page(jsdf["title"], jsdf["subtitle"], "/music/jsdf/", "jsdf", body, jsdf["accent"])


def render_orchestras_page(orch: dict) -> str:
    guide_cards = []
    for sec in orch["guideSections"]:
        paras = "\n".join(f"            <p>{esc(p)}</p>" for p in sec["body"])
        lis = "\n".join(
            f"              <li><strong>{esc(pt['label'])}</strong>{esc(pt['detail'])}</li>"
            for pt in sec["points"]
        )
        guide_cards.append(f"""          <article class="m-guide-card">
            <p class="m-eyebrow" style="color:#4324c7;margin:0">{esc(sec['eyebrow'])}</p>
            <h3>{esc(sec['title'])}</h3>
{paras}
            <ul class="m-guide-points">
{lis}
            </ul>
          </article>""")

    area_pills = [
        ("all", "すべて（全国14楽団）"),
        ("tokyo", "在京オーケストラ"),
        ("regional", "中部・関西・地方オーケストラ"),
    ]
    region_pills = [
        ("all", "全国"),
        ("hokkaido", "北海道・東北"),
        ("kanto", "関東"),
        ("chubu", "中部"),
        ("kansai", "関西"),
        ("kyushu", "中国・九州"),
    ]

    concert_cards = []
    for it in orch["concerts"]:
        gcal = gcal_url(it["name"], it["startDate"], it["endDate"], it["location"], it["officialUrl"])
        concert_cards.append(f"""        <article class="m-schedule-card" style="--card-accent:{esc(it['accent'])}" data-schedule-item data-genre="{esc(it['area'])}" data-targets="all" data-region="{esc(it['region'])}" data-fee="all" data-start="{esc(it['startDate'])}" data-end="{esc(it['endDate'])}">
          <div class="m-date-box">
            <span class="m-month">{esc(it['monthLabel'])}</span>
            <span class="m-days">{esc(it['dateDisplay'])}</span>
          </div>
          <div class="m-sched-body">
            <div class="m-sched-tags">
              <span class="m-badge" data-live-status>開催予定</span>
              <span class="m-badge m-badge--gold">{esc(it['orchestra'])}</span>
              <span class="m-badge m-badge--silver">{esc(it['areaLabel'])}</span>
            </div>
            <h3>{esc(it['name'])}</h3>
            <p class="m-sched-meta">会場：{esc(it['location'])}</p>
            <p class="m-sched-desc">指揮・独奏：{esc(it['conductor'])}</p>
            <p class="m-sched-meta" style="margin-top:6px;color:#334155">主な曲目・内容：{esc(it['program'])}</p>
          </div>
          <div class="m-sched-actions">
            <a class="m-cal-btn" href="{esc(it['officialUrl'])}" target="_blank" rel="noopener noreferrer">{esc(it['officialLabel'])} ↗</a>
            <a class="m-cal-btn" href="{esc(gcal)}" target="_blank" rel="noopener noreferrer">Googleカレンダーに追加 ↗</a>
            <button type="button" class="m-cal-btn" data-ics-download data-id="{esc(it['id'])}" data-title="{esc(it['name'])}" data-start="{esc(it['startDate'])}" data-end="{esc(it['endDate'])}" data-location="{esc(it['location'])}" data-url="{esc(it['officialUrl'])}">予定ファイル(.ics)保存</button>
          </div>
        </article>""")

    dir_blocks = []
    for grp in orch["directory"]:
        cards = []
        for it in grp["items"]:
            cards.append(f"""          <article class="m-card m-card--accent" style="--card-accent:{esc(grp['accent'])}">
            <span class="m-badge m-badge--silver">{esc(it['base'])}</span>
            <h3>{esc(it['name'])}</h3>
            <p>{esc(it['detail'])}</p>
            <div class="m-card-foot">
              <a class="m-link-pill" href="{esc(it['url'])}" target="_blank" rel="noopener noreferrer">公式ホームページ ↗</a>
            </div>
          </article>""")
        dir_blocks.append(f"""        <div style="margin-bottom:28px">
          <h3 style="margin:0 0 12px;font-size:1.15rem;color:#0b1024;border-left:4px solid {esc(grp['accent'])};padding-left:10px">{esc(grp['group'])}</h3>
          <div class="m-grid-3">
{chr(10).join(cards)}
          </div>
        </div>""")

    total_dir = sum(len(g["items"]) for g in orch["directory"])
    body = f"""    <section class="m-hero">
      <div class="wrap">
        <nav class="m-crumb" aria-label="現在位置">
          <a href="/">Ban.Tai 公式HP</a><span aria-hidden="true">›</span><a href="/music/">Ban.Tai MUSIC</a><span aria-hidden="true">›</span><span aria-current="page">日本の代表的な交響楽団</span>
        </nav>
        <div class="m-hero-grid">
          <div>
            <p class="m-eyebrow">{esc(orch['eyebrow'])}</p>
            <h1>{esc(orch['title'])}</h1>
            <p class="m-lead">{esc(orch['subtitle'])}</p>
            <p class="m-meta-note">最終確認日：{esc(orch['updatedAt'])} ／ 各楽団の公式発表に基づき整備しています。</p>
            <div class="m-hero-actions">
              <a class="m-btn" href="#orch-concerts-2027">2027年 公演日程を見る（{len(orch['concerts'])}公演） →</a>
              <a class="m-btn m-btn-ghost" href="#orch-overview">楽団の特徴と2027年会場ガイド</a>
              <a class="m-btn m-btn-ghost" href="#orch-directory">全国{total_dir}楽団ディレクトリ</a>
            </div>
          </div>
          <div class="m-kpi-grid">
            <div class="m-kpi"><strong>{total_dir}楽団</strong><span>全国主要オーケストラ網羅</span></div>
            <div class="m-kpi"><strong>{len(orch['concerts'])}</strong><span>2027年 主要定期公演</span></div>
            <div class="m-kpi"><strong>200th</strong><span>ベートーヴェン没後200年</span></div>
            <div class="m-kpi"><strong>.ics</strong><span>カレンダー登録＆公式リンク</span></div>
          </div>
        </div>
      </div>
    </section>

    <section class="m-section m-guide-section" id="orch-overview">
      <div class="wrap">
        <div class="m-sec-head">
          <p class="m-eyebrow" style="color:#4324c7">GUIDE TO JAPANESE ORCHESTRAS</p>
          <h2>日本の主要交響楽団の特徴と2027年鑑賞ガイド</h2>
          <p>在京・全国主要オーケストラの魅力、サントリーホール改修休館（2027年3〜8月）に伴う会場変更、チケットとマナーを解説します。</p>
        </div>
        <div class="m-guide-grid">
{chr(10).join(guide_cards)}
        </div>
      </div>
    </section>

    <section class="m-section" id="orch-concerts-2027" data-music-schedule>
      <div class="wrap">
        <div class="m-sec-head">
          <p class="m-eyebrow" style="color:#4324c7">2027 CONCERT SCHEDULE</p>
          <h2>2027年 日本の主要交響楽団 演奏会日程（全{len(orch['concerts'])}公演）</h2>
          <p>在京・地方区分、地域、楽団名・指揮者・曲目・会場のキーワードで絞り込み、そのままGoogleカレンダーや .ics へ予定を保存できます。</p>
        </div>
        <div class="m-toolbar">
          <div class="m-filter-row">
            <span class="m-filter-label">区分</span>
            {"".join(f'<button type="button" class="m-pill{" is-active" if k=="all" else ""}" data-sfilter-type="genre" data-sfilter-value="{k}" aria-pressed="{"true" if k=="all" else "false"}">{v}</button>' for k,v in area_pills)}
          </div>
          <div class="m-filter-row">
            <span class="m-filter-label">地域</span>
            {"".join(f'<button type="button" class="m-pill{" is-active" if k=="all" else ""}" data-sfilter-type="region" data-sfilter-value="{k}" aria-pressed="{"true" if k=="all" else "false"}">{v}</button>' for k,v in region_pills)}
          </div>
          <div class="m-search-row">
            <input class="m-search-input" type="search" data-schedule-search placeholder="楽団名・指揮者・曲名・会場で検索（例：N響、読響、都響、京響、大フィル、札響、マーラー、ベートーヴェン）" aria-label="交響楽団の演奏会を検索">
            <button type="button" class="m-action-btn" data-sreset>条件を戻す</button>
          </div>
          <div class="m-status-bar">
            <span data-schedule-status role="status" aria-live="polite">表示中：{len(orch['concerts'])}件（全{len(orch['concerts'])}件）</span>
            <div style="display:flex;gap:8px;flex-wrap:wrap">
              <a class="m-link-pill" href="/music/events/">2027年 音楽イベント一覧へ →</a>
              <a class="m-link-pill" href="/music/records/orchestra/2026/">管弦楽・学校合奏 公式記録 →</a>
            </div>
          </div>
        </div>
        <div class="m-schedule-list">
{chr(10).join(concert_cards)}
        </div>
        <div class="m-notice" style="margin-top:24px">{esc(orch['note'])}</div>
      </div>
    </section>

    <section class="m-section m-section-white" id="orch-directory">
      <div class="wrap">
        <div class="m-sec-head">
          <p class="m-eyebrow" style="color:#4324c7">NATIONWIDE ORCHESTRA DIRECTORY</p>
          <h2>全国14の代表的な交響楽団 公式案内ディレクトリ</h2>
          <p>各楽団の公式サイトから年間全定期演奏会のラインナップ・残席情報・学生席案内を確認できます。</p>
        </div>
{chr(10).join(dir_blocks)}
      </div>
    </section>"""

    return wrap_page(orch["title"], orch["subtitle"], "/music/orchestras/", "orchestras", body, orch["accent"])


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
    pre = json.loads(PRESCHOOL_PATH.read_text(encoding="utf-8"))
    gd = json.loads(GUIDE_PATH.read_text(encoding="utf-8"))
    pr = json.loads(PRACTICE_PATH.read_text(encoding="utf-8"))
    jsdf = json.loads(JSDF_PATH.read_text(encoding="utf-8"))
    orch = json.loads(ORCH_PATH.read_text(encoding="utf-8"))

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
    ok &= write_or_check(ROOT / "music" / "preschool" / "index.html", render_preschool_page(pre), args.check)
    ok &= write_or_check(ROOT / "music" / "elementary" / "index.html", render_audience_page("elementary", reg, cal, evs), args.check)
    ok &= write_or_check(ROOT / "music" / "general" / "index.html", render_audience_page("general", reg, cal, evs), args.check)
    ok &= write_or_check(ROOT / "music" / "guide" / "index.html", render_guide_page(gd), args.check)
    ok &= write_or_check(ROOT / "music" / "practice" / "index.html", render_practice_page(pr), args.check)
    ok &= write_or_check(ROOT / "music" / "jsdf" / "index.html", render_jsdf_page(jsdf), args.check)
    ok &= write_or_check(ROOT / "music" / "orchestras" / "index.html", render_orchestras_page(orch), args.check)
    ok &= write_or_check(ROOT / "music" / "calendar" / "index.html", render_calendar_page(cal), args.check)
    ok &= write_or_check(ROOT / "music" / "events" / "index.html", render_events_page(evs), args.check)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
