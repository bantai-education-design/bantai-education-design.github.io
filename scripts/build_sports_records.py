#!/usr/bin/env python3
"""Build Ban.Tai SPORTS official records hub and sport/year pages from JSON data.

Usage:
  python scripts/build_sports_records.py           # generate HTML pages
  python scripts/build_sports_records.py --check   # verify generated HTML is up to date
"""
from __future__ import annotations

import argparse
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://bantai-education-design.github.io"
REGISTRY_PATH = ROOT / "sports" / "records" / "data" / "registry.json"
CSS_VER = "20270102-ekiden"

COUNTRY_JA = {
    "JPN": "日本", "USA": "アメリカ", "CAN": "カナダ", "FRA": "フランス",
    "ITA": "イタリア", "GER": "ドイツ", "GBR": "イギリス", "CHN": "中国",
    "KOR": "韓国", "KAZ": "カザフスタン", "GEO": "ジョージア", "EST": "エストニア",
    "BEL": "ベルギー", "SUI": "スイス", "CZE": "チェコ", "HUN": "ハンガリー",
    "FIN": "フィンランド", "POL": "ポーランド", "ESP": "スペイン", "LAT": "ラトビア",
    "LTU": "リトアニア", "AUS": "オーストラリア", "UKR": "ウクライナ", "AUT": "オーストリア",
    "NED": "オランダ", "SWE": "スウェーデン", "NOR": "ノルウェー", "DEN": "デンマーク",
    "SVK": "スロバキア", "SLO": "スロベニア", "ARM": "アルメニア", "AZE": "アゼルバイジャン",
    "ISR": "イスラエル", "TUR": "トルコ", "MEX": "メキシコ", "TPE": "チャイニーズ・タイペイ",
    "HKG": "香港", "THA": "タイ", "SGP": "シンガポール", "PHI": "フィリピン",
    "NZL": "ニュージーランド", "BRA": "ブラジル", "BUL": "ブルガリア", "ROU": "ルーマニア",
    "CYP": "キプロス", "CRO": "クロアチア", "UZB": "ウズベキスタン", "AIN": "個人中立",
    "AIN1": "個人中立", "AIN2": "個人中立",
}

GA_BLOCK = """  <!-- Google tag (gtag.js) -->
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


def esc(val: object) -> str:
    return html.escape(str(val or ""), quote=True)


def render_header(active_sport_id: str | None = None) -> str:
    sports_nav = [
        ("fencing", "01", "フェンシング"),
        ("sumo", "02", "大相撲"),
        ("ekiden", "03", "駅伝"),
        ("figure-skating", "04", "フィギュアスケート"),
        ("volleyball", "05", "バレーボール"),
        ("basketball", "06", "バスケットボール"),
        ("badminton", "07", "バドミントン"),
        ("gymnastics", "08", "体操"),
    ]
    sport_links = []
    for sid, no, label in sports_nav:
        cur = ' aria-current="page"' if sid == active_sport_id else ""
        sport_links.append(
            f'                <a href="/sports/{sid}/"{cur}><span class="menu-no">{no}</span>{label}<span aria-hidden="true" class="menu-arrow">›</span></a>'
        )
    sport_links_html = "\n".join(sport_links)
    return f"""  <a class="skip" href="#main">本文へ移動</a>
  <header class="sports-header">
    <div class="wrap header-row">
      <a class="brand" href="/sports/">Ban.Tai <b>SPORTS</b></a>
      <nav class="quick-nav" aria-label="主要メニュー">
        <a href="/sports/#sports">競技一覧</a>
        <a href="/sports/#calendar">大会日程</a>
        <a href="/sports/records/" aria-current="page">大会・記録</a>
        <a href="/sports/#books">書籍</a>
        <a href="/books/">書籍一覧</a>
      </nav>
      <a class="official-home" href="/" aria-label="Ban.Tai 公式ホームページへ戻る"><span aria-hidden="true">←</span> 公式HPへ</a>
      <details class="site-menu">
        <summary>メニュー <span aria-hidden="true">☰</span></summary>
        <div class="menu-panel">
          <nav aria-label="全メニュー">
            <div class="menu-home">
              <a href="/sports/">スポーツHOME <span aria-hidden="true">›</span></a>
            </div>
            <div class="menu-groups">
              <section aria-label="競技から探す">
                <h2>競技から探す</h2>
                <div class="menu-links">
{sport_links_html}
                </div>
              </section>
              <section aria-label="目的から探す">
                <h2>目的から探す</h2>
                <div class="menu-links">
                  <a href="/sports/records/">公式記録アーカイブ<span aria-hidden="true" class="menu-arrow">›</span></a>
                  <a href="/sports/#features">特集・読みもの<span aria-hidden="true" class="menu-arrow">›</span></a>
                  <a href="/sports/#calendar">大会日程<span aria-hidden="true" class="menu-arrow">›</span></a>
                  <a href="/databases/">学校・大学DB<span aria-hidden="true" class="menu-arrow">›</span></a>
                  <a href="/sports/#quiz">クイズ<span aria-hidden="true" class="menu-arrow">›</span></a>
                  <a href="/sports/#books">スポーツ書籍<span aria-hidden="true" class="menu-arrow">›</span></a>
                  <a href="/books/">書籍一覧<span aria-hidden="true" class="menu-arrow">›</span></a>
                  <a href="/sports/reader-resources/">読者特典の準備状況<span aria-hidden="true" class="menu-arrow">›</span></a>
                  <a href="/">公式HP<span aria-hidden="true" class="menu-arrow">›</span></a>
                </div>
              </section>
            </div>
          </nav>
        </div>
      </details>
    </div>
  </header>"""


def render_footer() -> str:
    return """  <footer class="sports-footer">
    <div class="wrap">
      <div class="footer-grid">
        <div>
          <p class="footer-brand">Ban.Tai <b>SPORTS</b></p>
          <p class="footer-note">競技のルール・技・採点・歴史と公式大会記録をつなぎ、スポーツ観戦の入口を広げる Ban.Tai Education Design の公式スポーツポータルです。</p>
        </div>
        <nav class="footer-links" aria-label="フッターナビゲーション">
          <a href="/sports/">スポーツHOME</a>
          <a href="/sports/records/">公式記録アーカイブ</a>
          <a href="/books/">書籍一覧</a>
          <a href="/sports/reader-resources/">読者特典準備</a>
          <a href="/databases/">データベース</a>
          <a href="/">Ban.Tai 公式HP</a>
          <a href="/site-map/">サイトマップ</a>
          <a href="/contact/">お問い合わせ</a>
          <a href="/legal/">利用規約・免責事項</a>
        </nav>
      </div>
      <div class="footer-bottom">
        <span>© Ban.Tai Education Design.</span>
        <a class="back-top" href="#main">ページ上部へ ↑</a>
      </div>
    </div>
  </footer>"""


def rank_cell_html(rank: str) -> str:
    r = str(rank).strip()
    if r in ("1", "2", "3"):
        return f'<span class="rec-medal rec-medal--{r}">{esc(r)}</span>'
    return esc(r)


def render_podium_box(div: dict) -> str:
    top_rows = [r for r in div["rows"] if str(r.get("rank", "")).strip() in ("1", "2", "3")][:3]
    if not top_rows:
        top_rows = div["rows"][:3]
    items = []
    for r in top_rows:
        rk = str(r.get("rank", "")).strip()
        medal = rank_cell_html(rk)
        jpn = '<span class="rec-jpn-tag">JPN</span>' if r.get("isJapan") and r.get("affiliation") == "JPN" else ""
        aff = f' <small>({esc(r["affiliation"])})</small>' if r.get("affiliation") and r.get("affiliation") != "JPN" else ""
        items.append(
            f'<li><span>{medal}</span><span>{esc(r["name"])}{jpn}{aff}</span><span class="rec-podium-score">{esc(r.get("total", ""))}</span></li>'
        )
    return (
        f'<div class="rec-podium-box" data-podium-disc="{esc(div["discipline"])}">'
        f'<h4><span>{esc(div["label"])}</span><small>{len(div["rows"])}件</small></h4>'
        f'<ol class="rec-podium-list">{"".join(items)}</ol>'
        f"</div>"
    )


def align_code(align: str) -> str:
    return {"center": "c", "right": "r", "left": "l"}.get(align, "")


def render_division_details(ev: dict, div: dict, default_open: bool) -> str:
    cols = div["columns"]
    thead = "".join(
        f'<th scope="col" class="{align_code(c.get("align", "left"))}">{esc(c["label"])}</th>'
        for c in cols
    )
    body_rows = []
    for r in div["rows"]:
        is_jpn = bool(r.get("isJapan"))
        cc = str(r.get("countryCode", ""))
        cc_ja = COUNTRY_JA.get(cc, "")
        tds = []
        for idx, c in enumerate(cols):
            key = c["key"]
            ac = align_code(c.get("align", "left"))
            cls_parts = []
            if ac and ac != "l":
                cls_parts.append(ac)
            if c.get("primary"):
                cls_parts.append("p")
            cls_attr = f' class="{" ".join(cls_parts)}"' if cls_parts else ""
            raw_val = r.get(key, "")
            if key == "rank":
                inner = rank_cell_html(raw_val)
            elif key == "name":
                sub = f'<span class="rec-name-sub">{esc(r["nameOriginal"])}</span>' if r.get("nameOriginal") else ""
                inner = f'{esc(raw_val)}{sub}'
            elif key == "affiliation":
                if not ev.get("isDomestic") and raw_val == "JPN":
                    inner = '<span class="rec-jpn-tag" style="margin-left:0">JPN</span>'
                else:
                    inner = esc(raw_val)
            else:
                inner = esc(raw_val)
            tag = "th" if idx == 0 else "td"
            scope = ' scope="row"' if idx == 0 else ""
            tds.append(f'<{tag}{scope}{cls_attr}>{inner}</{tag}>')
        tr_cls = ' class="is-jpn"' if (is_jpn and not ev.get("isDomestic")) else ""
        jpn_attr = ' data-jpn="1"' if is_jpn else ""
        cc_attr = f' data-cc="{esc(cc_ja)}"' if (cc_ja and not ev.get("isDomestic")) else ""
        body_rows.append(f'<tr{tr_cls}{jpn_attr}{cc_attr}>{"".join(tds)}</tr>')

    seg_links = ""
    if div.get("segmentUrls"):
        parts = []
        for i, su in enumerate(div["segmentUrls"], start=1):
            label = f"詳細スコア{i}"
            if len(cols) >= 6:
                label = f"{cols[3 + i]['label']}詳細"
            parts.append(f'<a href="{esc(su)}" target="_blank" rel="noopener noreferrer">{esc(label)} ↗</a>')
        seg_links = " ／ " + " ・ ".join(parts)

    open_attr = " open" if default_open else ""
    def_attr = "1" if default_open else "0"
    summary_suffix = "" if "（" in div["label"] else "（全順位・公式記録）"
    return f"""              <details class="rec-division" data-division data-discipline="{esc(div['discipline'])}" data-default-open="{def_attr}"{open_attr}>
                <summary>
                  <span>{esc(div['label'])}{summary_suffix}</span>
                  <span class="rec-div-summary-meta"><span data-div-match-count>{len(div['rows'])}件</span></span>
                </summary>
                <div class="rec-table-wrap">
                  <table class="rec-table">
                    <caption class="skip">{esc(ev['name'])} {esc(div['label'])} 公式記録</caption>
                    <thead><tr>{thead}</tr></thead>
                    <tbody>
                      {"".join(body_rows)}
                    </tbody>
                  </table>
                </div>
                <div class="rec-div-footer">
                  <span>公式区分：{esc(div.get('officialTitle', div['label']))}</span>
                  <span>出典：<a href="{esc(div['sourceUrl'])}" target="_blank" rel="noopener noreferrer">一次公式記録 ↗</a>{seg_links}</span>
                </div>
              </details>"""


def render_edition_page(data: dict, url_path: str) -> str:
    sport = data["sport"]
    year = data["year"]
    title = data["title"]
    subtitle = data["subtitle"]
    stats = data["stats"]
    canonical = f"{SITE}{url_path}"
    og_img = f"{SITE}{sport['book']['cover']}" if sport.get("book") and sport["book"].get("cover") else f"{SITE}/sports/assets/images/sports-hero-trio.webp"

    # Build group chips and discipline chips
    group_chips = ['<button type="button" class="rec-chip" data-filter-group="all" aria-pressed="true">すべて（' + str(stats["events"]) + '大会）</button>']
    for g in data["groups"]:
        cnt = sum(1 for e in data["events"] if e["group"] == g["id"])
        group_chips.append(
            f'<button type="button" class="rec-chip" data-filter-group="{esc(g["id"])}" aria-pressed="false">{esc(g["label"])}（{cnt}）</button>'
        )

    disc_chips = []
    for d in data["disciplines"]:
        pressed = "true" if d["id"] == "all" else "false"
        disc_chips.append(
            f'<button type="button" class="rec-chip" data-filter-discipline="{esc(d["id"])}" aria-pressed="{pressed}">{esc(d["label"])}</button>'
        )

    # Quick TOC
    toc_links = []
    for ev in data["events"]:
        toc_links.append(
            f'          <a class="rec-toc-link" href="#{esc(ev["id"])}"><strong>{esc(ev["shortName"])}</strong><small>{esc(ev["dateDisplay"])} ｜ {esc(ev["location"])}</small></a>'
        )

    # Group blocks & event cards
    default_open_ids = set(data.get("defaultOpenEventIds") or ["owg-2026"])
    group_blocks_html = []
    for g in data["groups"]:
        evs = [e for e in data["events"] if e["group"] == g["id"]]
        if not evs:
            continue
        cards_html = []
        for ev in evs:
            ev_search = " ".join([ev["name"], ev["shortName"], ev["officialName"], ev["location"], ev.get("venue", ""), ev["dateDisplay"]])
            badges = [f'<span class="rec-badge">{esc(ev["groupLabel"])}</span>']
            if ev.get("featured"):
                badges.append('<span class="rec-badge rec-badge--major">主要大会</span>')
            if ev.get("isDomestic"):
                badges.append('<span class="rec-badge rec-badge--dom">国内大会</span>')
            venue_part = f' ／ 会場：{esc(ev["venue"])}' if ev.get("venue") else ""
            podium_divs = [div for div in ev["divisions"] if div.get("showInPodium", True)]
            podiums = "".join(render_podium_box(div) for div in podium_divs)
            podium_block = (
                f'            <div class="rec-podium-grid" aria-label="{esc(ev["shortName"])} 上位結果サマリー">\n              {podiums}\n            </div>\n'
                if podiums else ""
            )
            divs_html = "\n".join(
                render_division_details(
                    ev,
                    div,
                    (ev["id"] in default_open_ids) and (div.get("showInPodium", True) or len(evs) <= 5 and div["key"] == "overall"),
                )
                for div in ev["divisions"]
            )
            special_btn = ""
            if ev.get("specialPageUrl"):
                special_btn = f'<a class="rec-special-link" href="{esc(ev["specialPageUrl"])}">{esc(ev.get("specialPageLabel", "特別ページを見る →"))}</a>'
            feat_cls = " is-featured" if ev.get("featured") else ""
            cards_html.append(f"""          <article class="rec-event-card{feat_cls}" id="{esc(ev['id'])}" data-event-card data-event-group="{esc(ev['group'])}" data-event-search="{esc(ev_search)}">
            <div class="rec-event-head">
              <div>
                <div class="rec-event-badges">{"".join(badges)}</div>
                <h3>{esc(ev['name'])}</h3>
                <p class="rec-event-meta">開催：{esc(ev['dateDisplay'])} ｜ 開催地：{esc(ev['location'])}{venue_part} ｜ 主催：{esc(ev['organizer'])}</p>
              </div>
              <div class="rec-event-actions">
                {special_btn}
                <a class="rec-source-link" href="{esc(ev['sourceUrl'])}" target="_blank" rel="noopener noreferrer">{esc(ev['sourceLabel'])} ↗</a>
              </div>
            </div>
{podium_block}{divs_html}
          </article>""")
        group_blocks_html.append(f"""        <div class="rec-group-block" data-group-block>
          <h2 class="rec-group-heading">{esc(g['label'])}（{len(evs)}大会）</h2>
{chr(10).join(cards_html)}
        </div>""")

    # Featured links bar (e.g. Hakone special page, University Ekiden DB)
    featured_section = ""
    if data.get("featuredLinks"):
        fl_cards = []
        for fl in data["featuredLinks"]:
            fl_cards.append(f"""          <article class="rec-featured-card">
            <span class="rec-featured-badge">{esc(fl['badge'])}</span>
            <h2>{esc(fl['title'])}</h2>
            <p>{esc(fl['description'])}</p>
            <a class="rec-featured-cta" href="{esc(fl['url'])}">{esc(fl['cta'])}</a>
          </article>""")
        featured_section = f"""    <section class="rec-featured-section" aria-label="特別ページ・関連データベース">
      <div class="wrap rec-featured-grid">
{chr(10).join(fl_cards)}
      </div>
    </section>
"""

    # Book card section if available
    book_section = ""
    if sport.get("book"):
        b = sport["book"]
        book_desc = b.get(
            "description",
            "競技のルール、見どころ、公式記録の読み方を図解で解説しています。公式記録と合わせて読むと、勝負の分かれ目がさらに立体的に見えます。",
        )
        book_status = b.get("statusLabel", "Kindle版")
        bonus_label = b.get("bonusLabel", "読者向けWeb教材")
        amazon_link = (
            f'\n              <a class="record-link" href="{esc(b["amazonUrl"])}" target="_blank" rel="noopener noreferrer">AmazonでKindle版を見る ↗</a>'
            if b.get("amazonUrl")
            else ""
        )
        bonus_link = (
            f'\n              <a class="record-link" href="{esc(b["bonusUrl"])}">{esc(bonus_label)} →</a>'
            if b.get("bonusUrl")
            else ""
        )
        note_html = f'\n            <p class="note">{esc(b["note"])}</p>' if b.get("note") else ""
        book_section = f"""    <section class="section" id="related-book">
      <div class="wrap">
        <p class="eyebrow">BOOKS &amp; GUIDE</p>
        <h2>記録とあわせて観戦ガイド・書籍を読む</h2>
        <article class="guide-book-card">
          <div class="guide-book-cover">
            <img src="{esc(b['cover'])}" alt="{esc(b['title'])} 表紙" width="800" height="1280" loading="lazy" decoding="async">
          </div>
          <div>
            <span class="guide-book-badge">{esc(b['series'])} ｜ {esc(book_status)}</span>
            <h3>{esc(b['title'])}</h3>
            <p>{esc(book_desc)}</p>{note_html}
            <div class="guide-book-actions">
              <a class="button" href="{esc(sport['guideUrl'])}">{esc(sport['name'])}観戦ガイドへ →</a>
              <a class="record-link" href="{esc(b['detailUrl'])}">書籍一覧で詳細を見る →</a>{amazon_link}{bonus_link}
            </div>
          </div>
        </article>
      </div>
    </section>"""

    ld_json = json.dumps(
        {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "BreadcrumbList",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": "Ban.Tai 公式HP", "item": f"{SITE}/"},
                        {"@type": "ListItem", "position": 2, "name": "Ban.Tai SPORTS", "item": f"{SITE}/sports/"},
                        {"@type": "ListItem", "position": 3, "name": "公式記録アーカイブ", "item": f"{SITE}/sports/records/"},
                        {"@type": "ListItem", "position": 4, "name": title, "item": canonical},
                    ],
                },
                {
                    "@type": "Dataset",
                    "name": title,
                    "description": subtitle,
                    "url": canonical,
                    "inLanguage": "ja",
                    "dateModified": data["verifiedAt"],
                    "creator": {"@type": "Organization", "name": "Ban.Tai Education Design", "url": f"{SITE}/"},
                },
            ],
        },
        ensure_ascii=False,
        indent=2,
    )

    source_summary = data.get("sourceSummary", "国際スケート連盟（ISU）・日本スケート連盟（JSF）")
    verify_label = data.get("verificationLabel", f"SP/RD＋FS/FD＝総合 検算誤差：{stats['arithmeticMismatches']}件")
    search_ph = data.get(
        "searchPlaceholder",
        "選手名（和名・英語）・国名（JPN/USA等）・所属・大会名で検索（例：鍵山、中井、島田、五輪）",
    )
    jpn_toggle_html = (
        """          <label class="rec-toggle-jpn">
            <input type="checkbox" data-filter-jpn>
            <span>日本選手（JPN）のみ</span>
          </label>
"""
        if data.get("enableJpnFilter", True) else ""
    )
    entries_kpi_label = data.get("entriesKpiLabel") or (
        "チーム・区間賞の公式記録" if sport["id"] == "ekiden"
        else ("全決勝・種目別の公式記録" if sport["id"] == "gymnastics" else "全出場選手・組の公式記録")
    )
    disc_label = data.get("disciplineFilterLabel") or ("大会" if sport["id"] == "ekiden" else "種目・区分")
    guide_hint = data.get("guideHint") or (
        "各大会の上位3校は常時表示、全出場チームの成績と全区間賞を下の表で閲覧できます。"
        if sport["id"] == "ekiden"
        else (
            "各大会の上位3位を常時表示し、各種目の全順位・D/Eスコア・種目別得点を下の表で閲覧できます。"
            if sport["id"] == "gymnastics"
            else "各大会の上位3位は常時表示、全出場選手の順位・SP/RD・FS/FD得点は種目欄を開いて閲覧できます。"
        )
    )
    detail_note = data.get("detailNote") or (
        "すべての出場チームについて「往路＋復路＝総合タイム」または「全区間タイム合計＝総合タイム」を一次公式記録と自動検算し、誤差0件を確認しています。過去大会の推移や全区間記録の比較は全国大学駅伝データベースもご活用ください。"
        if sport["id"] == "ekiden"
        else (
            "すべての決勝記録について「種目合計＝総合」「Dスコア＋Eスコア＋着地加点−減点＝得点」「予選＋決勝＝総合」「持越点＋最終日＝最終総合」「跳馬1本目・2本目平均（女子別方向加点+0.2含む）＝決定点」を一次公式PDFと自動検算し、誤差0件を確認しています。"
            if sport["id"] == "gymnastics"
            else "各種目の得点表にある「SP」「FS」「RD」「FD」欄は「セグメント得点（セグメント順位）」を表します。すべての出場選手について「SP/RD得点＋FS/FD得点＝総合得点」を一次公式リザルトと自動検算し、誤差0件を確認しています。採点詳細プロトコル（要素別GOE・ジャッジスコア）は各大会の公式リザルトリンク先でご確認いただけます。"
        )
    )

    return f"""<!doctype html>
<html lang="ja">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{esc(title)}（全{stats['events']}大会・全順位）｜Ban.Tai SPORTS</title>
  <meta name="description" content="{esc(subtitle)}">
  <link rel="canonical" href="{esc(canonical)}">
  <link rel="icon" type="image/png" href="/assets/images/favicon.png">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Ban.Tai Education Design">
  <meta property="og:locale" content="ja_JP">
  <meta property="og:title" content="{esc(title)}｜Ban.Tai SPORTS">
  <meta property="og:description" content="{esc(subtitle)}">
  <meta property="og:url" content="{esc(canonical)}">
  <meta property="og:image" content="{esc(og_img)}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(title)}｜Ban.Tai SPORTS">
  <meta name="twitter:description" content="{esc(subtitle)}">
  <meta name="twitter:image" content="{esc(og_img)}">
  <link rel="stylesheet" href="/sports/assets/portal.css?v=20261217-cv">
  <link rel="stylesheet" href="/sports/assets/guide.css?v=20261231-layout">
  <link rel="stylesheet" href="/sports/records/assets/records.css?v={CSS_VER}">
{GA_BLOCK}
  <script type="application/ld+json">
{ld_json}
  </script>
</head>
<body class="rec-page" style="--guide-accent:{esc(sport['accent'])}">
{render_header(sport['id'])}
  <main id="main" data-records-app>
    <nav class="wrap breadcrumb" aria-label="現在の位置">
      <a href="/sports/">スポーツHOME</a>
      <span aria-hidden="true">›</span>
      <a href="/sports/records/">公式記録アーカイブ</a>
      <span aria-hidden="true">›</span>
      <a href="{esc(sport['guideUrl'])}">{esc(sport['name'])}</a>
      <span aria-hidden="true">›</span>
      <span aria-current="page">{year}年 公式大会記録</span>
    </nav>

    <section class="rec-hero">
      <div class="wrap rec-hero-grid">
        <div>
          <p class="eyebrow">OFFICIAL RECORDS ARCHIVE / {esc(sport['nameEn'])} {year}</p>
          <h1>{esc(title)}</h1>
          <p class="lead">{esc(subtitle)}</p>
          <p class="rec-meta-line">
            <span>一次出典：{esc(source_summary)}</span>
            <span>最終照合日：{esc(data['verifiedAt'])}</span>
            <span>{esc(verify_label)}</span>
          </p>
        </div>
        <div class="rec-kpi-grid" aria-label="収録件数サマリー">
          <div class="rec-kpi"><span class="rec-kpi-value">{stats['events']}</span><span class="rec-kpi-label">収録公式大会数</span></div>
          <div class="rec-kpi"><span class="rec-kpi-value">{stats['divisions']}</span><span class="rec-kpi-label">記録区分数</span></div>
          <div class="rec-kpi"><span class="rec-kpi-value">{stats['entries']:,}</span><span class="rec-kpi-label">{entries_kpi_label}</span></div>
          <div class="rec-kpi"><span class="rec-kpi-value">100%</span><span class="rec-kpi-label">一次公式記録照合済み</span></div>
        </div>
      </div>
    </section>

{featured_section}    <section class="rec-controls-section" aria-label="公式記録の絞り込みと検索">
      <div class="wrap rec-controls">
        <div class="rec-control-row">
          <span class="rec-control-label">大会区分</span>
          <div class="rec-chip-group" role="group" aria-label="大会区分で絞り込む">
            {"".join(group_chips)}
          </div>
        </div>
        <div class="rec-control-row">
          <span class="rec-control-label">{disc_label}</span>
          <div class="rec-chip-group" role="group" aria-label="{disc_label}で絞り込む">
            {"".join(disc_chips)}
          </div>
        </div>
        <div class="rec-search-bar">
          <label class="skip" for="rec-search-input">公式記録を検索</label>
          <input id="rec-search-input" class="rec-search-input" type="search" data-records-search placeholder="{esc(search_ph)}">
{jpn_toggle_html}          <button type="button" class="rec-action-btn" data-records-expand>すべて展開</button>
          <button type="button" class="rec-action-btn" data-records-collapse>折りたたむ</button>
          <button type="button" class="rec-action-btn" data-records-reset>条件を戻す</button>
        </div>
        <p class="rec-status-line">
          <span data-records-status aria-live="polite">表示中：{stats['events']}大会・{stats['divisions']}区分・{stats['entries']:,}件の公式記録</span>
          <span>{guide_hint}</span>
        </p>
      </div>
    </section>

    <section class="rec-toc-section" aria-labelledby="rec-toc-heading">
      <div class="wrap">
        <h2 id="rec-toc-heading">収録{stats['events']}大会 クイック目次</h2>
        <div class="rec-toc-grid">
{chr(10).join(toc_links)}
        </div>
      </div>
    </section>

    <section class="rec-events-section" aria-label="大会別 公式記録一覧">
      <div class="wrap">
{chr(10).join(group_blocks_html)}
        <div class="rec-empty" data-records-empty hidden>
          条件に一致する公式記録が見つかりませんでした。検索語を短くするか、「条件を戻す」を押してください。
        </div>
        <aside class="rec-note-box" aria-label="収録範囲と出典について">
          <p><strong>収録範囲とデータの確認方法</strong>：{esc(data['coverageNote'])}</p>
          <p>{detail_note}</p>
        </aside>
      </div>
    </section>

{book_section}
  </main>
{render_footer()}
  <script src="/sports/assets/portal.js" defer></script>
  <script src="/sports/records/assets/records.js?v={CSS_VER}" defer></script>
  <script src="/assets/js/site-search-entry.js?v=20261220" defer></script>
</body>
</html>
"""


def render_hub_page(registry: dict, loaded_editions: dict[str, dict]) -> str:
    canonical = f"{SITE}{registry['hubUrl']}"
    published_count = 0
    total_events = 0
    total_entries = 0
    published_names = []
    for sp in registry["sports"]:
        for ed in sp.get("editions", []):
            if ed.get("status") == "published" and ed.get("dataFile") in loaded_editions:
                published_count += 1
                st = loaded_editions[ed["dataFile"]]["stats"]
                total_events += st["events"]
                total_entries += st["entries"]
                published_names.append(f"{sp['name']}{ed['year']}年（全{st['events']}大会）")
    hub_lead_list = "、".join(published_names)

    cards = []
    for sp in registry["sports"]:
        ed_links = []
        for ed in sp.get("editions", []):
            if ed.get("status") == "published" and ed.get("url"):
                st = loaded_editions.get(ed.get("dataFile") or "", {}).get("stats", {})
                meta_txt = f"（{st['events']}大会・{st['entries']:,}件）" if st else ""
                ed_links.append(
                    f'<a class="rec-edition-btn" href="{esc(ed["url"])}">{esc(ed["label"])}{meta_txt} →</a>'
                )
            else:
                ed_links.append(f'<span class="rec-edition-planned">{esc(ed["label"])}</span>')
        for ext in sp.get("externalRecords", []):
            ed_links.append(f'<a class="rec-edition-sub" href="{esc(ext["url"])}">{esc(ext["label"])} →</a>')
        if not ed_links:
            ed_links.append('<span class="rec-edition-planned">公式記録ページ準備中</span>')
        ed_links.append(f'<a class="rec-edition-sub" href="{esc(sp["guideUrl"])}">競技ガイド →</a>')
        cards.append(f"""          <article class="rec-hub-card" style="--card-accent:{esc(sp['accent'])}">
            <h3><span>{esc(sp['name'])}</span><small>{esc(sp['nameEn'])}</small></h3>
            <p>{esc(sp['summary'])}</p>
            <div class="rec-hub-editions">
              {"".join(ed_links)}
            </div>
          </article>""")

    ld_json = json.dumps(
        {
            "@context": "https://schema.org",
            "@type": "CollectionPage",
            "name": "Ban.Tai SPORTS 公式記録アーカイブ",
            "description": "各種目の主要国際大会・国内公式選手権の順位と得点を一次公式リザルトから整理して収録するアーカイブ。",
            "url": canonical,
            "inLanguage": "ja",
            "dateModified": registry["updatedAt"],
        },
        ensure_ascii=False,
        indent=2,
    )

    return f"""<!doctype html>
<html lang="ja">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>公式記録アーカイブ（全競技・年度別）｜Ban.Tai SPORTS</title>
  <meta name="description" content="フィギュアスケート2026年全21大会をはじめ、各種目の国際大会・全国公式大会の順位と公式得点を一次出典から整理して掲載する Ban.Tai SPORTS 公式記録アーカイブ。">
  <link rel="canonical" href="{esc(canonical)}">
  <link rel="icon" type="image/png" href="/assets/images/favicon.png">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Ban.Tai Education Design">
  <meta property="og:locale" content="ja_JP">
  <meta property="og:title" content="公式記録アーカイブ｜Ban.Tai SPORTS">
  <meta property="og:description" content="各種目の国際大会・国内公式選手権の順位・公式得点を一次出典から整理して収録。">
  <meta property="og:url" content="{esc(canonical)}">
  <meta property="og:image" content="{SITE}/sports/assets/images/sports-hero-trio.webp">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="stylesheet" href="/sports/assets/portal.css?v=20261217-cv">
  <link rel="stylesheet" href="/sports/assets/guide.css?v=20261231-layout">
  <link rel="stylesheet" href="/sports/records/assets/records.css?v={CSS_VER}">
{GA_BLOCK}
  <script type="application/ld+json">
{ld_json}
  </script>
</head>
<body class="rec-page" style="--guide-accent:#9eddf8">
{render_header(None)}
  <main id="main">
    <nav class="wrap breadcrumb" aria-label="現在の位置">
      <a href="/sports/">スポーツHOME</a>
      <span aria-hidden="true">›</span>
      <span aria-current="page">公式記録アーカイブ</span>
    </nav>

    <section class="rec-hero">
      <div class="wrap rec-hero-grid">
        <div>
          <p class="eyebrow">OFFICIAL RECORDS ARCHIVE</p>
          <h1>公式記録アーカイブ</h1>
          <p class="lead">国際競技連盟（ISU・FIG・FIE・FIVB・FIBA・BWF等）および国内統括団体（JSF・IUAU・日本体操協会・日本相撲協会等）の一次公式記録に基づき、主要大会の順位・記録を種目別・年度別に整理して収録しています。現在、{esc(hub_lead_list)}を公開しています。</p>
          <p class="rec-meta-line">
            <span>最終更新：{esc(registry['updatedAt'])}</span>
            <span>共通データ仕様で全競技へ拡張対応</span>
          </p>
        </div>
        <div class="rec-kpi-grid" aria-label="アーカイブ収録状況">
          <div class="rec-kpi"><span class="rec-kpi-value">{published_count}</span><span class="rec-kpi-label">公開中の年度アーカイブ</span></div>
          <div class="rec-kpi"><span class="rec-kpi-value">{total_events}</span><span class="rec-kpi-label">収録公式大会数</span></div>
          <div class="rec-kpi"><span class="rec-kpi-value">{total_entries:,}</span><span class="rec-kpi-label">収録公式記録件数</span></div>
          <div class="rec-kpi"><span class="rec-kpi-value">{len(registry['sports'])}</span><span class="rec-kpi-label">対象競技カテゴリ</span></div>
        </div>
      </div>
    </section>

    <section class="rec-events-section" aria-labelledby="hub-sports-heading">
      <div class="wrap">
        <h2 id="hub-sports-heading" class="rec-group-heading">競技別の公式記録一覧</h2>
        <div class="rec-hub-grid">
{chr(10).join(cards)}
        </div>

        <aside class="rec-note-box" aria-label="関連データベースと収録方針">
          <p>既存の<a href="/tools/university-database/ekiden/">全国大学駅伝データベース</a>、<a href="/tools/school-database/awards/">全国大会実績校</a>、<a href="/tools/university-database/awards/">大学の大会実績</a>とも連携しています。</p>
          <p>すべての記録ページは、一次公式ソースからの取得・照合を完了したものだけを「公開中」として掲載します。未照合の競技・年度は「準備中」と明示し、順次追加していきます。</p>
        </aside>
      </div>
    </section>
  </main>
{render_footer()}
  <script src="/sports/assets/portal.js" defer></script>
  <script src="/assets/js/site-search-entry.js?v=20261220" defer></script>
</body>
</html>
"""


def write_or_check(path: Path, content: str, check: bool) -> bool:
    if check:
        if not path.is_file():
            print(f"MISSING: {path.relative_to(ROOT)}")
            return False
        current = path.read_text(encoding="utf-8")
        if current != content:
            print(f"OUTDATED: {path.relative_to(ROOT)}")
            return False
        return True
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")
    print(f"WROTE: {path.relative_to(ROOT)} ({len(content.encode('utf-8')):,} bytes)")
    return True


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    registry = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    loaded: dict[str, dict] = {}
    ok = True

    for sp in registry["sports"]:
        for ed in sp.get("editions", []):
            if ed.get("status") != "published":
                continue
            df = ed.get("dataFile")
            url = ed.get("url")
            if not df or not url:
                raise ValueError(f"Published edition missing dataFile/url: {ed}")
            data = json.loads((ROOT / df).read_text(encoding="utf-8"))
            loaded[df] = data
            out_path = ROOT / url.strip("/") / "index.html"
            ok &= write_or_check(out_path, render_edition_page(data, url), args.check)

    hub_path = ROOT / registry["hubUrl"].strip("/") / "index.html"
    ok &= write_or_check(hub_path, render_hub_page(registry, loaded), args.check)

    if not ok:
        return 1
    if args.check:
        print("OK: sports records HTML matches JSON sources.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
