/**
 * Ban.Tai Education Design 公式サイト - GA4 / KARTE イベント計測共通スクリプト
 * 
 * [概要]
 * サイト全体の主要なユーザーアクション（BOOTH、モニター登録、ライセンス申請、
 * 製品詳細、DBナビゲーション、お問い合わせ等）を計測します。
 * GA4 (Google Analytics 4) を正本とし、KARTE既存処理も維持します。
 * 
 * [固定仕様・プライバシーポリシー]
 * 1. GA4測定ID: G-KPGJ0R2KXR
 * 2. 公開カウンターは作成しない（GA4を正本とする）
 * 3. 本人除外（bantai_ga_disable）またはローカル環境（localhost, 127.0.0.1, file:）ではGA4送信を完全停止
 * 4. PII（個人識別情報）、URLクエリパラメータ、ハッシュ、mailtoアドレスはサニタイズ除去
 * 5. ファイルダウンロード（file_download）はGA4拡張計測に委ね、手動二重送信を行わない
 * 6. KARTE既存処理および教育計画PV計測を維持
 */

(function() {
  'use strict';

  /**
   * GA4計測除外状態の判定
   * @returns {boolean} trueの場合はGA4イベント送信を停止
   */
  function isTrackingDisabled() {
    if (typeof window === 'undefined') return true;
    if (window['ga-disable-G-KPGJ0R2KXR']) return true;

    const isLocal = window.location.hostname === 'localhost' ||
                    window.location.hostname === '127.0.0.1' ||
                    window.location.protocol === 'file:';
    let isExcluded = false;
    try {
      isExcluded = localStorage.getItem('bantai_admin') === 'true' || localStorage.getItem('bantai_ga_disable') === 'true';
    } catch (e) {}

    return isLocal || isExcluded;
  }

  /**
   * URLおよびPIIのサニタイズ関数
   * クエリパラメータ、ハッシュ、mailto等の個人情報を除去
   * @param {string} rawUrl - サニタイズ対象URL
   * @returns {string} サニタイズされた安全なURL
   */
  function sanitizeUrl(rawUrl) {
    if (!rawUrl) return '';
    const trimmed = rawUrl.trim();
    if (trimmed.startsWith('mailto:')) {
      return 'mailto:[redacted]';
    }
    if (trimmed.startsWith('tel:')) {
      return 'tel:[redacted]';
    }
    try {
      const parsed = new URL(trimmed, window.location.href);
      return parsed.origin + parsed.pathname;
    } catch (e) {
      return trimmed.split('?')[0].split('#')[0];
    }
  }

  /**
   * GA4カスタムイベント送信ヘルパー
   * @param {string} eventName - GA4イベント名
   * @param {Object} params - イベントパラメータ
   */
  function sendGA4Event(eventName, params = {}) {
    if (isTrackingDisabled()) {
      return;
    }
    if (typeof window.gtag === 'function') {
      window.gtag('event', eventName, params);
    }
  }

  /**
   * KARTEカスタムイベント送信ヘルパー
   * @param {string} eventName - KARTEイベント名
   * @param {Object} params - イベントパラメータ
   */
  function sendKarteEvent(eventName, params = {}) {
    if (typeof window.krt === 'function') {
      window.krt('send', eventName, params);
    }
  }

  // トップからの移動は一覧・書影・メニューも含め、行き先別に集計する。
  // 詳細ページ専用イベントとは別の指標。両方の件数を足さない。
  const isHome = ['/', '/index.html'].includes(window.location.pathname);
  if (isHome) {
    document.addEventListener('click', event => {
      const link = event.target.closest('a[href]');
      if (!link) return;
      let url;
      try { url = new URL(link.href); } catch { return; }
      if (url.origin !== window.location.origin) return;
      const name = url.pathname.startsWith('/books/') ? 'home_book_click' :
        url.pathname.startsWith('/products/') ? 'home_product_click' : null;
      if (name) sendGA4Event(name, {page_path: '/', link_url: sanitizeUrl(link.href)});
    }, true);
  }

  // 個別コラム用。一覧のモーダルは columns.js で計測する。
  const article = window.location.pathname.match(/^\/columns\/([a-z0-9-]+)\/(?:index\.html)?$/i);
  if (article) {
    document.addEventListener('DOMContentLoaded', () => {
      const main = document.querySelector('main');
      if (!main) return;
      // 旧モーダルと個別ページで同じ記事IDを使う。
      const legacyIds = {
        "print-gocco-ginza-itoya-20261219": "column-print-gocco-20261219",
        "skating-dignity-international-governance-20261217": "column-skating-dignity-20261217",
        "first-music-staff-method": "column-first-music-staff",
        "roster-management-tips": "column-roster-management"
      };
      const column_id = legacyIds[article[1]] || 'column-' + article[1];
      sendGA4Event('column_view', { column_id, column_title: document.title });
      main.addEventListener('click', (event) => {
        const link = event.target.closest('a[href]');
        if (!link) return;
        let target;
        try { target = new URL(link.getAttribute('href'), window.location.href); }
        catch { return; }
        if (target.origin !== window.location.origin) return;
        const path = target.pathname;
        let action_type;
        if (path === '/sports/ekiden/' && target.hash === '#books') action_type = 'book';
        else if (path.startsWith('/books/')) action_type = 'book';
        else if (path.startsWith('/products/')) action_type = 'product';
        else if (/^\/columns\/[a-z0-9-]+\/$/i.test(path) && path !== '/columns/' + article[1] + '/') action_type = 'related_column';
        else if (path.startsWith('/sports/')) action_type = 'sports';
        else if (path.startsWith('/tools/') || path.startsWith('/databases/')) action_type = 'database';
        else return;
        const params = { column_id, action_type, link_url: sanitizeUrl(link.href) };
        if (action_type === 'related_column') {
          const position = link.dataset.readingPosition;
          params.reading_position = ['body', 'end'].includes(position) ? position : 'other';
        }
        sendGA4Event('column_next_action', params);
      });
    });
  }

  document.addEventListener('DOMContentLoaded', () => {
    const interactiveElements = document.querySelectorAll('a, button');

    interactiveElements.forEach(element => {
      const href = element.getAttribute('href') || '';
      const text = (element.textContent || element.innerText || '').trim();
      const cleanHref = sanitizeUrl(href);

      // --- 1. ダウンロードリンクの判定 ---
      // GA4拡張計測（file_download）に任せるため、GA4向けの手動file_download二重送信は行わない。
      // KARTEの既存 click_action のみ維持する。
      if (
        href.endsWith('.zip') ||
        href.endsWith('.exe') ||
        element.hasAttribute('download') ||
        href.includes('/downloads/') ||
        href.includes('/releases/download/')
      ) {
        const appName = getAppNameFromContext(href, text);
        const itemName = `${appName} - 無料ダウンロード`;

        element.addEventListener('click', () => {
          sendKarteEvent('click_action', { item_name: itemName });
          // GA4へは手動file_downloadを重ねない（拡張計測の自動収集に任せる）
        });
      }

      // --- 2. BOOTH（販売・配布ページ）への遷移の判定 ---
      else if (href.includes('booth.pm')) {
        const appName = getAppNameFromContext(href, text);
        const itemName = `${appName} - BOOTH遷移`;

        element.addEventListener('click', () => {
          sendKarteEvent('click_action', { item_name: itemName });
          sendGA4Event('booth_click', {
            item_name: itemName,
            product_name: appName,
            link_url: cleanHref
          });
        });
      }

      // --- 2b. Amazon（書籍）への遷移の判定 ---
      else if (href.includes('amazon.co.jp')) {
        const bookName = getBookNameFromAmazonUrl(href);
        element.addEventListener('click', () => {
          sendKarteEvent('click_action', { item_name: `${bookName} - Amazon遷移` });
          sendGA4Event('amazon_click', {
            book_name: bookName,
            source_type: isHome ? 'home' : window.location.pathname.startsWith('/tools/') ? 'database' :
              article ? 'column' : window.location.pathname.startsWith('/sports/') ? 'sports' : 'other',
            link_url: cleanHref,
            page_path: window.location.pathname
          });
        });
      }

      // --- 2c. コラムから書籍紹介ページへ進んだクリック ---
      else if (element.hasAttribute('data-book-detail-link') && (href.startsWith('/books/') || href === '/sports/ekiden/#books' || href === '/sports/ekiden/#ekiden-sample')) {
        const bookId = element.getAttribute('data-book-detail-link');
        element.addEventListener('click', () => {
          sendGA4Event('book_detail_click', {
            detail_type: href.endsWith('-sample') ? 'sample' : 'overview',
            book_id: bookId,
            link_url: cleanHref,
            page_path: window.location.pathname
          });
        });
      }

      // --- 3. Google フォーム（モニター登録やライセンス申請など）への遷移の判定 ---
      else if (href.includes('docs.google.com/forms')) {
        const appName = getAppNameFromContext(href, text);
        let actionType = 'フォーム遷移';
        let ga4EventName = 'form_click';

        if (text.includes('モニター')) {
          actionType = 'モニター登録フォーム遷移';
          ga4EventName = 'monitor_click';
        } else if (text.includes('ライセンス')) {
          actionType = 'ライセンス申請フォーム遷移';
          ga4EventName = 'license_form_click';
        }

        const itemName = `${appName} - ${actionType}`;

        element.addEventListener('click', () => {
          sendKarteEvent('click_action', { item_name: itemName });
          sendGA4Event(ga4EventName, {
            item_name: itemName,
            product_name: appName,
            link_url: cleanHref
          });
        });
      }

      // --- 4. 製品詳細ページへの遷移判定（画像・パネルリンク） ---
      else if (
        element.hasAttribute('data-task-product') ||
        (window.location.pathname === '/products/' && /^\/products\/[\w-]+\/$/.test(href) &&
          (element.classList.contains('catalog-card-hit-area') || element.classList.contains('catalog-btn'))) ||
        element.classList.contains('showcase-panel-link') ||
        element.classList.contains('category-card-media-link') ||
        element.classList.contains('feature-image-link') ||
        element.classList.contains('product-card-image-link')
      ) {
        const appName = getAppNameFromContext(href, text);
        const itemName = `${appName} - 詳細ページ遷移`;

        element.addEventListener('click', () => {
          sendKarteEvent('click_action', { item_name: itemName });
          sendGA4Event('product_detail_click', {
            item_name: itemName,
            product_name: appName,
            link_url: cleanHref
          });
        });
      }

      // --- 5. データベース関連ナビゲーションの判定 ---
      else if (
        href.includes('/tools/school-database/') ||
        href.includes('/tools/university-database/') ||
        href.includes('/tools/museum-database/') ||
        href.includes('/tools/kyosai-database/') ||
        href.includes('/databases/')
      ) {
        let dbName = 'データベースポータル';
        if (href.includes('/tools/school-database/analytics')) {
          dbName = '全国学校データ・ダッシュボード';
        } else if (href.includes('/tools/school-database/')) {
          dbName = '全国学校データベース';
        } else if (href.includes('/tools/university-database/')) {
          dbName = '大学データベース';
        } else if (href.includes('/tools/museum-database/')) {
          dbName = '博物館・美術館総合データベース';
        } else if (href.includes('/tools/kyosai-database/')) {
          dbName = '全国教員採用試験データベース';
        }

        element.addEventListener('click', () => {
          sendGA4Event('database_nav_click', {
            database_name: dbName,
            link_url: cleanHref
          });
        });
      }

      // --- 6. お問い合わせリンクの判定 ---
      else if (href.includes('/contact/') || href.startsWith('mailto:')) {
        element.addEventListener('click', () => {
          sendGA4Event('contact_click', {
            contact_type: href.startsWith('mailto:') ? 'email_client' : 'contact_page',
            link_url: cleanHref
          });
        });
      }
    });
  });

  // --- 教育計画PV計測（既存処理維持） ---
  document.addEventListener('DOMContentLoaded', () => {
    const sendEducationEvent = (eventName, params = {}) => {
      sendKarteEvent(eventName, params);
      sendGA4Event(eventName, params);
    };

    const pv = document.querySelector('[data-education-pv]');
    if (pv) {
      let played = false;
      let halfway = false;
      let completed = false;
      let playbackEnded = false;

      const resetPlaybackTracking = () => {
        played = false;
        halfway = false;
        completed = false;
        playbackEnded = false;
      };

      pv.addEventListener('play', () => {
        if (playbackEnded) {
          resetPlaybackTracking();
        }
        if (played) return;
        played = true;
        sendEducationEvent('education_pv_play', {
          item_name: '小学校教育計画作成・運営システム - PV再生開始'
        });
      });

      pv.addEventListener('timeupdate', () => {
        if (halfway || !pv.duration || Number.isNaN(pv.duration)) return;
        if (pv.currentTime / pv.duration >= 0.5) {
          halfway = true;
          sendEducationEvent('education_pv_50', {
            item_name: '小学校教育計画作成・運営システム - PV 50%視聴'
          });
        }
      });

      pv.addEventListener('ended', () => {
        if (completed) return;
        completed = true;
        sendEducationEvent('education_pv_complete', {
          item_name: '小学校教育計画作成・運営システム - PV完了'
        });
        playbackEnded = true;
      });
    }

    document.querySelectorAll('[data-education-event]').forEach(element => {
      element.addEventListener('click', () => {
        sendEducationEvent(element.dataset.educationEvent, {
          item_name: (element.textContent || '').trim()
        });
      });
    });
  });

  /**
   * リンクのURLやボタンのテキスト、現在のページのタイトルからアプリ名を推測するヘルパー関数
   * @param {string} url - リンク先URL
   * @param {string} text - リンク/ボタンのテキスト
   * @returns {string} 推測されたアプリ名
   */
  function getBookNameFromAmazonUrl(url) {
    if (/B0HX9ZSC2L/i.test(url)) return '迷わないGitHub';
    if (/B0HT3VVJY3|B0H95MJHBM/i.test(url)) return '担任の実務ハンドブック';
    if (/B0HT5QPSXY|B0HSC8S4XD/i.test(url)) return '言葉からわかるAI入門';
    if (/B0HVWVLB7R/i.test(url)) return 'フィギュアスケート完全ガイド';
    if (/B0HVXLYC37/i.test(url)) return '駅伝完全ガイド';
    if (/B0HX1QZFCH/i.test(url)) return '大相撲大全';
    if (/B0HVBWG8FM/i.test(url)) return '体操大全&観戦ガイド';
    if (url.includes('B0HY1VPSGN') || url.includes('B0HLSZPLPQ')) {
      return '学校の時間割が変わる。';
    }
    if (url.includes('B0HLQCX3GJ') || url.includes('B0HNBS2XCD')) {
      return 'その一言、保護者にどう届く？';
    }
    return 'Amazon商品';
  }

  function getAppNameFromContext(url, text) {
    const lowerUrl = url.toLowerCase();
    if (lowerUrl.includes('/items/9191154')) return 'みんなのクラス・キャンバス';
    if (lowerUrl.includes('/items/8893762')) return '教務支援システム';
    if (lowerUrl.includes('/items/8893534')) return '週案システム';
    if (lowerUrl.includes('/items/8893790')) return '教育計画統合版';
    if (lowerUrl.includes('bannerstudio') || lowerUrl.includes('banner-studio')) {
      return 'Ban.Tai バナースタジオ';
    }
    if (lowerUrl.includes('classrostermaker') || lowerUrl.includes('gakkyu-meibo')) {
      return '学級名簿メーカー';
    }
    if (lowerUrl.includes('kanji-practice') || lowerUrl.includes('8305799')) {
      return '漢字練習帳';
    }
    if (lowerUrl.includes('houganshi') || lowerUrl.includes('8479863')) {
      return '方眼紙メーカー';
    }
    if (lowerUrl.includes('id-photo') || lowerUrl.includes('8467855')) {
      return '証明写真メーカー';
    }
    if (lowerUrl.includes('first-staff-paper')) {
      return 'はじめての五線紙メーカー';
    }
    if (lowerUrl.includes('staff-paper') || lowerUrl.includes('8302315') || lowerUrl.includes('1faipqlsc76qki1tyyd3uke_42lb3rmgpxcwcwkfirz_7szifphq1c_g')) {
      return '五線紙作成メーカー';
    }
    if (lowerUrl.includes('observation-card') || lowerUrl.includes('8579732')) {
      return '観察カード';
    }
    if (lowerUrl.includes('text-overlay') || lowerUrl.includes('image-text')) {
      return '画像文字入れくん';
    }
    if (lowerUrl.includes('resume-generator')) {
      return 'スマート履歴書ジェネレーター';
    }
    if (lowerUrl.includes('education-planning') || lowerUrl.includes('education-hero')) {
      return '小学校教育計画作成・運営システム';
    }

    const title = document.title || '';
    const path = window.location.pathname;

    if (title.includes('Noteバナー') || path.includes('banner-studio')) return 'Ban.Tai バナースタジオ';
    if (title.includes('名簿') || path.includes('gakkyu-meibo')) return '学級名簿メーカー';
    if (title.includes('漢字') || path.includes('kanji-practice')) return '漢字練習帳';
    if (title.includes('方眼紙') || path.includes('houganshi')) return '方眼紙メーカー';
    if (title.includes('証明写真') || path.includes('id-photo')) return '証明写真メーカー';
    if (title.includes('はじめての五線紙') || path.includes('first-staff-paper')) return 'はじめての五線紙メーカー';
    if (title.includes('五線紙') || title.includes('楽譜') || path.includes('staff-paper')) return '五線紙作成メーカー';
    if (title.includes('観察') || path.includes('observation-card')) return '観察カード';
    if (title.includes('文字入れ') || path.includes('text-overlay')) return '画像文字入れくん';
    if (title.includes('履歴書') || path.includes('resume-generator')) return 'スマート履歴書ジェネレーター';
    if (title.includes('教育計画') || path.includes('education-planning')) return '小学校教育計画作成・運営システム';

    if (text.includes('バナー')) return 'Ban.Tai バナースタジオ';
    if (text.includes('名簿')) return '学級名簿メーカー';
    if (text.includes('漢字')) return '漢字練習帳';
    if (text.includes('方眼紙')) return '方眼紙メーカー';
    if (text.includes('証明写真')) return '証明写真メーカー';
    if (text.includes('はじめての五線紙')) return 'はじめての五線紙メーカー';
    if (text.includes('五線紙') || text.includes('楽譜')) return '五線紙作成メーカー';
    if (text.includes('観察カード')) return '観察カード';
    if (text.includes('文字入れ')) return '画像文字入れくん';
    if (text.includes('履歴書')) return 'スマート履歴書ジェネレーター';
    if (text.includes('教育計画') || text.includes('モニター')) return '小学校教育計画作成・運営システム';

    return 'その他の製品';
  }

  // --- School DB analytics overlay（既存処理維持） ---
  (() => {
    if (!window.location.pathname.startsWith('/tools/school-database/analytics')) return;

    const MAIN = '/data/school-database/national-analytics-dataset.json';
    const ABS = '/data/school-database/mext-absenteeism-r6-ground-truth.json';
    const MOV = '/data/school-database/population-movement-2025.json';
    const originalFetch = window.fetch.bind(window);
    const officialNational = {};

    const rank = (data, keys) => {
      keys.forEach((key) => {
        [...data.prefectures]
          .sort((a, b) => (b[key] ?? -Infinity) - (a[key] ?? -Infinity))
          .forEach((pref, index) => {
            pref.ranks = pref.ranks || {};
            pref.ranks[key] = index + 1;
          });
      });
    };

    const mergeAbsenteeism = (data, official) => {
      const byCode = new Map(official.prefectures.map((p) => [p.prefecture_code, p]));
      if (byCode.size !== 47) throw new Error(`MEXT absenteeism prefecture count mismatch: ${byCode.size}`);
      const keys = [
        'absenteeism_combined_rate', 'absenteeism_combined_count',
        'elem_absenteeism_rate', 'elem_absenteeism_count',
        'jhs_absenteeism_rate', 'jhs_absenteeism_count'
      ];
      data.national_summary = data.national_summary || {};
      Object.assign(data.national_summary, official.national);
      Object.assign(officialNational, official.national);
      data.prefectures.forEach((pref) => {
        const source = byCode.get(pref.code);
        if (!source) throw new Error(`MEXT absenteeism missing prefecture: ${pref.code}`);
        keys.forEach((key) => { pref[key] = source[key]; });
      });
      data.indicators_definition = data.indicators_definition || {};
      const source = '文部科学省「令和6年度 児童生徒の問題行動・不登校等生徒指導上の諸課題に関する調査」表4-15（都道府県別・国公私立）';
      const base = '2024年度（令和6年度）実績';
      Object.assign(data.indicators_definition, {
        absenteeism_combined_rate: {label:'小中学校 1,000人当たり不登校児童生徒数',unit:'人/1,000人',description:'小学校・中学校の在籍児童生徒1,000人当たり不登校児童生徒数。都道府県別（国公私立）の公式公表値。',source,base_date:base},
        absenteeism_combined_count: {label:'小中学校 不登校児童生徒数',unit:'人',description:'小学校・中学校の不登校児童生徒数の合計。都道府県別（国公私立）の公式公表値。',source,base_date:base},
        elem_absenteeism_rate: {label:'小学校 1,000人当たり不登校児童数',unit:'人/1,000人',description:'小学校の在籍児童1,000人当たり不登校児童数。',source,base_date:base},
        elem_absenteeism_count: {label:'小学校 不登校児童数',unit:'人',description:'小学校の不登校児童数。',source,base_date:base},
        jhs_absenteeism_rate: {label:'中学校 1,000人当たり不登校生徒数',unit:'人/1,000人',description:'中学校の在籍生徒1,000人当たり不登校生徒数。',source,base_date:base},
        jhs_absenteeism_count: {label:'中学校 不登校生徒数',unit:'人',description:'中学校の不登校生徒数。',source,base_date:base}
      });
      rank(data, keys);
    };

    const mergeMovement = (data, official) => {
      const byCode = new Map(official.prefectures.map((p) => [p.prefecture_code, p]));
      if (byCode.size !== 47) throw new Error(`Population movement prefecture count mismatch: ${byCode.size}`);
      const allKeys = ['interpref_in_migrants','interpref_out_migrants','net_migration_2025','net_migration_rate_2025'];
      data.national_summary = data.national_summary || {};
      Object.assign(data.national_summary, official.national);
      Object.assign(officialNational, official.national);
      data.prefectures.forEach((pref) => {
        const source = byCode.get(pref.code);
        if (!source) throw new Error(`Population movement missing prefecture: ${pref.code}`);
        allKeys.forEach((key) => { pref[key] = source[key]; });
      });
      data.indicators_definition = data.indicators_definition || {};
      const source = '総務省統計局「住民基本台帳人口移動報告 2025年（令和7年）結果」表7・表27';
      Object.assign(data.indicators_definition, {
        net_migration_2025: {label:'2025年 転入超過数（－は転出超過）',unit:'人',description:'他都道府県からの転入者数から他都道府県への転出者数を差し引いた人数。プラスは転入超過、マイナスは転出超過を示します。',source,base_date:'2025年年間'},
        net_migration_rate_2025: {label:'2025年 転入超過率（住民基本台帳人口比）',unit:'%',description:'2025年の転入超過数を2025年1月1日現在の住民基本台帳人口で除した比率。プラスは転入超過、マイナスは転出超過を示します。',source,base_date:'2025年／人口は2025年1月1日現在'}
      });
      rank(data, ['net_migration_2025','net_migration_rate_2025']);
    };

    window.fetch = async (input, init) => {
      const url = typeof input === 'string' ? new URL(input, window.location.href) : new URL(input.url, window.location.href);
      if (url.pathname !== MAIN) return originalFetch(input, init);

      const [mainRes, absRes, movRes] = await Promise.all([
        originalFetch(input, init), originalFetch(ABS), originalFetch(MOV)
      ]);
      if (!mainRes.ok) return mainRes;
      const data = await mainRes.clone().json();
      if (!absRes.ok) throw new Error(`Official absenteeism data load failed: HTTP ${absRes.status}`);
      if (!movRes.ok) throw new Error(`Population movement data load failed: HTTP ${movRes.status}`);
      mergeAbsenteeism(data, await absRes.json());
      mergeMovement(data, await movRes.json());
      return new Response(JSON.stringify(data), {
        status: mainRes.status,
        statusText: mainRes.statusText,
        headers: {'Content-Type':'application/json; charset=utf-8'}
      });
    };

    const select = document.getElementById('metric-select');
    if (select) {
      const add = (group, value, label) => {
        const option = document.createElement('option');
        option.value = value;
        option.textContent = label;
        group.appendChild(option);
      };
      const absence = document.createElement('optgroup');
      absence.label = '🚸 不登校（文部科学省 2024年度公式値）';
      add(absence,'absenteeism_combined_rate','🚸 小中学校 1,000人当たり不登校児童生徒数');
      add(absence,'elem_absenteeism_rate','🎒 小学校 1,000人当たり不登校児童数');
      add(absence,'jhs_absenteeism_rate','🏫 中学校 1,000人当たり不登校生徒数');
      add(absence,'absenteeism_combined_count','🚸 小中学校 不登校児童生徒数（人）');
      select.appendChild(absence);

      const movement = document.createElement('optgroup');
      movement.label = '🚚 人口移動（総務省 2025年）';
      add(movement,'net_migration_2025','🚚 転入超過数（－は転出超過）');
      add(movement,'net_migration_rate_2025','📈 転入超過率（住民基本台帳人口比 %）');
      select.appendChild(movement);

      const patchPresentation = () => {
        const key = select.value;
        const isAbsenteeismRate = key.includes('absenteeism') && key.endsWith('_rate');
        if (key === 'net_migration_rate_2025' || isAbsenteeismRate) {
          const label = document.getElementById('metric-national-avg-label');
          const value = document.getElementById('metric-national-avg');
          if (label) label.textContent = key === 'net_migration_rate_2025' ? '全国転入超過率' : '全国値（1,000人当たり）';
          if (value && officialNational[key] !== undefined) {
            const digits = key === 'net_migration_rate_2025' ? 2 : 1;
            const unit = key === 'net_migration_rate_2025' ? '%' : '人/1,000人';
            value.innerHTML = `${Number(officialNational[key]).toFixed(digits)} <span style="font-size:0.85rem; font-weight:600;">${unit}</span>`;
          }
        }
        if (key === 'net_migration_2025' || key === 'net_migration_rate_2025') {
          const rows = [...document.querySelectorAll('#bar-chart-container .bar-row')];
          const parsed = rows.map((row) => {
            const text = row.querySelector('.bar-value')?.textContent || '';
            const match = text.replace(/,/g,'').match(/-?\d+(?:\.\d+)?/);
            return match ? Number(match[0]) : 0;
          });
          const maxAbs = Math.max(...parsed.map(Math.abs), 1);
          rows.forEach((row, i) => {
            const fill = row.querySelector('.bar-fill');
            if (fill) fill.style.width = `${Math.max(4, Math.abs(parsed[i]) / maxAbs * 100)}%`;
          });
        }
      };
      select.addEventListener('change', () => setTimeout(patchPresentation, 0));
    }
  })();
})();


/* Ban.Tai external navigation policy. Independent of analytics and opt-out. */
(function () {
  'use strict';
  if (window.BanTaiExternalLinks) return;
  function isExternal(href) {
    try {
      if (!href || !/^(?:https?:\/\/|\/\/)/i.test(href.trim())) return false;
      const url = new URL(href, location.href);
      return /^https?:$/.test(url.protocol) &&
        url.origin !== location.origin &&
        url.hostname !== 'bantai-education-design.github.io';
    } catch (_) { return false; }
  }
  function apply(link) {
    if (!link || link.hasAttribute('download') || !isExternal(link.getAttribute('href'))) return;
    if (link.getAttribute('target') !== '_blank') link.setAttribute('target', '_blank');
    if (!link.relList.contains('noopener')) link.relList.add('noopener');
  }
  function scan(root) {
    if (root.nodeType === 1 && root.matches('a[href]')) apply(root);
    if (root.querySelectorAll) root.querySelectorAll('a[href]').forEach(apply);
  }
  window.BanTaiExternalLinks = { isExternal, apply };
  scan(document);
  new MutationObserver(records => {
    for (const record of records) {
      if (record.type === 'attributes') apply(record.target);
      else record.addedNodes.forEach(scan);
    }
  }).observe(document.documentElement, {childList:true, subtree:true, attributes:true, attributeFilter:['href']});
  // Synchronous fallback for links inserted immediately before activation.
  for (const type of ['click','auxclick','contextmenu','focusin']) {
    document.addEventListener(type, event => {
      if (event.target.closest) apply(event.target.closest('a[href]'));
    }, true);
  }
})();
