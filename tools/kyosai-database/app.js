/* 全国教員採用試験データベースUIロジック */
/* XSS対策として、JSONやURL由来の値はすべて textContent で描画する */
(function () {
  'use strict';

  const FLAG_ORDER = ['earlyExam', 'autumnExam', 'exemption', 'adultTrack', 'onlineIct'];
  const DEFAULT_FLAG_LABELS = {
    earlyExam: '大学3年生・前倒し',
    autumnExam: '秋試験・複数回',
    exemption: '経験・免許免除',
    adultTrack: '社会人選考',
    onlineIct: 'オンライン・ICT'
  };
  const SAMPLE_COMPARE_IDS = ['pref-01', 'city-01100'];
  const MAX_COMPARE_COUNT = 6;

  // Drive「公式HP / 都道府県」の自治体別ロゴ。試験データを再生成しても保持する。
  // 各配列は [ロゴファイル名（拡張子なし）, 自治体名, 花のモチーフ]。
  const MUNICIPAL_LOGOS = Object.freeze({
    "pref-01": [["pref-01", "北海道", "ハマナス"]],
    "city-01100": [["city-01100", "札幌市", "ライラック"]],
    "pref-02": [["pref-02", "青森県", "リンゴの花"]],
    "pref-03": [["pref-03", "岩手県", "キリの花"]],
    "pref-04": [["pref-04", "宮城県", "ミヤギノハギ"]],
    "city-04100": [["city-04100", "仙台市", "ハギ"]],
    "pref-05": [["pref-05", "秋田県", "フキノトウ"]],
    "pref-06": [["pref-06", "山形県", "ベニバナ"]],
    "pref-07": [["pref-07", "福島県", "ネモトシャクナゲ"]],
    "pref-08": [["pref-08", "茨城県", "バラ"]],
    "pref-09": [["pref-09", "栃木県", "ヤシオツツジ"]],
    "pref-10": [["pref-10", "群馬県", "レンゲツツジ"]],
    "pref-11": [["pref-11", "埼玉県", "サクラソウ"]],
    "city-11100": [["city-11100", "さいたま市", "サクラソウ"]],
    "pref-12": [["pref-12", "千葉県", "ナノハナ"], ["pref-12-city", "千葉市", "オオガハス"]],
    "pref-13": [["pref-13", "東京都", "ソメイヨシノ"]],
    "pref-14": [["pref-14", "神奈川県", "ヤマユリ"]],
    "city-14100": [["city-14100", "横浜市", "バラ"]],
    "city-14130": [["city-14130", "川崎市", "ツツジ"]],
    "city-14150": [["city-14150", "相模原市", "アジサイ"]],
    "pref-15": [["pref-15", "新潟県", "チューリップ"]],
    "city-15100": [["city-15100", "新潟市", "チューリップ"]],
    "pref-16": [["pref-16", "富山県", "チューリップ"]],
    "pref-17": [["pref-17", "石川県", "クロユリ"]],
    "pref-18": [["pref-18", "福井県", "スイセン"]],
    "pref-19": [["pref-19", "山梨県", "フジザクラ"]],
    "pref-20": [["pref-20", "長野県", "リンドウ"]],
    "pref-21": [["pref-21", "岐阜県", "レンゲソウ"]],
    "pref-22": [["pref-22", "静岡県", "ツツジ"]],
    "city-22100": [["city-22100", "静岡市", "タチバナ"]],
    "city-22130": [["city-22130", "浜松市", "ミカンの花"]],
    "pref-23": [["pref-23", "愛知県", "カキツバタ"]],
    "pref-24": [["pref-24", "三重県", "ハナショウブ"]],
    "city-23100": [["city-23100", "名古屋市", "ユリ"]],
    "pref-25": [["pref-25", "滋賀県", "シャクナゲ"]],
    "pref-26": [["pref-26", "京都府", "シダレザクラ"]],
    "city-26100": [["city-26100", "京都市", "ツバキ"]],
    "pref-27": [["pref-27", "大阪府", "サクラソウ"]],
    "city-27140": [["city-27140", "堺市", "ハナショウブ"]],
    "pref-28": [["pref-28", "兵庫県", "ノジギク"]],
    "city-28100": [["city-28100", "神戸市", "アジサイ"]],
    "pref-29": [["pref-29", "奈良県", "ナラノヤエザクラ"]],
    "pref-30": [["pref-30", "和歌山県", "ウメ"]],
    "city-27100": [["city-27100", "大阪市", "サクラ"]],
    "pref-31": [["pref-31", "鳥取県", "二十世紀梨の花"]],
    "pref-32": [["pref-32", "島根県", "ボタン"]],
    "pref-33": [["pref-33", "岡山県", "モモの花"]],
    "city-33100": [["city-33100", "岡山市", "サザンカ"]],
    "pref-34": [["pref-34", "広島県", "モミジ"], ["city-34100", "広島市", "キョウチクトウ"]],
    "pref-35": [["pref-35", "山口県", "ナツミカンの花"]],
    "pref-36": [["pref-36", "徳島県", "スダチの花"]],
    "pref-37": [["pref-37", "香川県", "オリーブ"]],
    "pref-38": [["pref-38", "愛媛県", "ミカンの花"]],
    "pref-39": [["pref-39", "高知県", "ヤッコソウ"]],
    "pref-40": [["pref-40", "福岡県", "ウメ"]],
    "city-40100": [["city-40100", "北九州市", "ツツジ"]],
    "pref-41": [["pref-41", "佐賀県", "サザンカ"]],
    "pref-42": [["pref-42", "長崎県", "ウンゼンツツジ"]],
    "pref-43": [["pref-43", "熊本県", "リンドウ"]],
    "city-43100": [["city-43100", "熊本市", "ヒゴツバキ"]],
    "pref-44": [["pref-44", "大分県", "ブンゴウメ"]],
    "pref-45": [["pref-45", "宮崎県", "ハマユウ"]],
    "pref-46": [["pref-46", "鹿児島県", "ミヤマキリシマ"]],
    "pref-47": [["pref-47", "沖縄県", "デイゴ"]],
    "city-40130": [["city-40130", "福岡市", "コスモス"]]
  });

  const state = {
    data: null,
    items: [],
    flagLabels: Object.assign({}, DEFAULT_FLAG_LABELS),
    regions: [],
    region: 'all',
    query: '',
    type: 'all',
    sort: 'code',
    flags: new Set(),
    includePending: false,
    compareIds: [],
    currentDetailItem: null,
    lastTrigger: null,
    lastCompareTrigger: null
  };

  const el = {
    heroPhase: document.getElementById('heroPhase'),
    heroUpdatedAt: document.getElementById('heroUpdatedAt'),
    footerUpdatedAt: document.getElementById('footerUpdatedAt'),
    kpiTotal: document.getElementById('kpiTotal'),
    kpiTypes: document.getElementById('kpiTypes'),
    kpiConfirmed: document.getElementById('kpiConfirmed'),
    kpiUpdatedAt: document.getElementById('kpiUpdatedAt'),
    regionTabs: document.getElementById('regionTabs'),
    searchInput: document.getElementById('searchInput'),
    clearSearchBtn: document.getElementById('clearSearchBtn'),
    typeSelect: document.getElementById('typeSelect'),
    sortSelect: document.getElementById('sortSelect'),
    flagCheckboxes: Array.from(document.querySelectorAll('[data-flag-filter]')),
    includePendingFlags: document.getElementById('includePendingFlags'),
    compareQuickPicks: document.getElementById('compareQuickPicks'),
    openCompareTopBtn: document.getElementById('openCompareTopBtn'),
    sampleCompareBtn: document.getElementById('sampleCompareBtn'),
    samplePresetBtns: Array.from(document.querySelectorAll('[data-sample-ids]')),
    clearCompareTopBtn: document.getElementById('clearCompareTopBtn'),
    compareHelperText: document.getElementById('compareHelperText'),
    matchedCount: document.getElementById('matchedCount'),
    totalCount: document.getElementById('totalCount'),
    resetAllBtn: document.getElementById('resetAllBtn'),
    activeChips: document.getElementById('activeChips'),
    errorState: document.getElementById('errorState'),
    cardsGrid: document.getElementById('cardsGrid'),
    emptyState: document.getElementById('emptyState'),
    emptyTitle: document.getElementById('emptyTitle'),
    emptyDesc: document.getElementById('emptyDesc'),
    emptyResetBtn: document.getElementById('emptyResetBtn'),
    compareTray: document.getElementById('compareTray'),
    compareTrayCount: document.getElementById('compareTrayCount'),
    compareTrayChips: document.getElementById('compareTrayChips'),
    openCompareTrayBtn: document.getElementById('openCompareTrayBtn'),
    clearCompareTrayBtn: document.getElementById('clearCompareTrayBtn'),
    dialog: document.getElementById('detailDialog'),
    dialogEmblems: document.getElementById('dialogEmblems'),
    dialogBadges: document.getElementById('dialogBadges'),
    dialogPrefecture: document.getElementById('dialogPrefecture'),
    dialogTitle: document.getElementById('dialogTitle'),
    dialogKana: document.getElementById('dialogKana'),
    dialogFlowerMeta: document.getElementById('dialogFlowerMeta'),
    dialogBody: document.getElementById('dialogBody'),
    dialogCompareToggleBtn: document.getElementById('dialogCompareToggleBtn'),
    dialogOfficialLink: document.getElementById('dialogOfficialLink'),
    dialogCloseBtn: document.getElementById('dialogCloseBtn'),
    dialogCloseFooterBtn: document.getElementById('dialogCloseFooterBtn'),
    compareDialog: document.getElementById('compareDialog'),
    compareDialogSub: document.getElementById('compareDialogSub'),
    compareTableWrap: document.getElementById('compareTableWrap'),
    compareCloseBtn: document.getElementById('compareCloseBtn'),
    compareClearModalBtn: document.getElementById('compareClearModalBtn'),
    compareCloseFooterBtn: document.getElementById('compareCloseFooterBtn')
  };

  function normalizeText(value) {
    return String(value || '')
      .normalize('NFKC')
      .toLowerCase()
      .replace(/[\u30a1-\u30f6]/g, function (ch) {
        return String.fromCharCode(ch.charCodeAt(0) - 0x60);
      });
  }

  function safeExternalUrl(raw) {
    if (typeof raw !== 'string' || !raw.trim()) return null;
    try {
      const parsed = new URL(raw.trim());
      if (parsed.protocol === 'https:' || parsed.protocol === 'http:') {
        return parsed.href;
      }
    } catch (e) {
      return null;
    }
    return null;
  }

  function safeInternalUrl(raw) {
    if (typeof raw !== 'string' || !raw.trim()) return null;
    const trimmed = raw.trim();
    if (trimmed.startsWith('/') && !trimmed.startsWith('//')) {
      return trimmed;
    }
    return safeExternalUrl(trimmed);
  }

  function safeAssetPath(raw) {
    if (typeof raw !== 'string' || !raw.trim()) return null;
    const trimmed = raw.trim();
    if ((trimmed.startsWith('/assets/') || trimmed.startsWith('./assets/')) && trimmed.endsWith('.svg') && !trimmed.includes('..')) {
      return trimmed;
    }
    return null;
  }

  function createEl(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined && text !== null) node.textContent = String(text);
    return node;
  }

  function flagMeta(value) {
    if (value === true) {
      return { modifier: 'kdb-flag--yes', itemClass: 'is-yes', icon: '✓', short: 'あり', detail: 'あり（確認済み）' };
    }
    if (value === false) {
      return { modifier: 'kdb-flag--no', itemClass: 'is-no', icon: '−', short: 'なし', detail: 'なし（確認済み）' };
    }
    return { modifier: 'kdb-flag--pending', itemClass: 'is-pending', icon: '?', short: '要確認', detail: '要確認（公式要項でご確認ください）' };
  }

  function createExternalAnchor(url, label, className) {
    const safeUrl = safeExternalUrl(url);
    if (!safeUrl) {
      return createEl('span', className, '公式リンク準備中');
    }
    const a = createEl('a', className, label);
    a.href = safeUrl;
    a.target = '_blank';
    a.rel = 'noopener noreferrer';
    return a;
  }

  function createSilhouetteBadge(silhouetteUrl, sizeClass) {
    const frame = createEl('span', 'kdb-silhouette-frame' + (sizeClass ? ' kdb-silhouette-frame--' + sizeClass : ''));
    frame.setAttribute('aria-hidden', 'true');
    const shape = createEl('span', 'kdb-pref-silhouette' + (sizeClass ? ' kdb-pref-silhouette--' + sizeClass : ''));
    const safeUrl = safeAssetPath(silhouetteUrl);
    if (safeUrl) {
      shape.style.setProperty('--silhouette-url', 'url("' + safeUrl + '")');
    }
    frame.append(shape);
    return frame;
  }

  function createFlowerBadge(item, sizePx, sizeClass) {
    const frame = createEl('span', 'kdb-flower-frame' + (sizeClass ? ' kdb-flower-frame--' + sizeClass : ''));
    const safeUrl = safeAssetPath(item.flowerIconUrl);
    if (safeUrl) {
      const img = document.createElement('img');
      img.className = 'kdb-flower-img' + (sizeClass ? ' kdb-flower-img--' + sizeClass : '');
      img.src = safeUrl;
      img.alt = (item.prefectureName ? item.prefectureName + 'の花 ' : '') + (item.flowerName || '');
      img.width = sizePx;
      img.height = sizePx;
      img.loading = sizeClass === 'xs' ? 'eager' : 'lazy';
      frame.append(img);
    }
    return frame;
  }

  function municipalLogos(item) {
    return Object.prototype.hasOwnProperty.call(MUNICIPAL_LOGOS, item.id) ? MUNICIPAL_LOGOS[item.id] : [];
  }

  function logoCaption(item) {
    const logos = municipalLogos(item);
    if (!logos.length) return item.flowerLabel || '';
    return logos.map(function (logo) {
      return logos.length > 1 ? logo[1] + '：' + logo[2] : '花のモチーフ：' + logo[2];
    }).join(' ／ ');
  }

  function createLogoImage(logo, sizePx, sizeClass) {
    const img = document.createElement('img');
    img.className = 'kdb-municipal-logo kdb-municipal-logo--' + sizeClass;
    img.src = './assets/logos/' + logo[0] + '.png';
    img.alt = logo[1] + '（' + logo[2] + 'のモチーフ）';
    img.width = sizePx;
    img.height = sizePx;
    img.loading = sizeClass === 'card' ? 'lazy' : 'eager';
    img.decoding = 'async';
    return img;
  }

  function appendEmblems(container, item, sizePx, sizeClass) {
    const logos = municipalLogos(item);
    if (logos.length) {
      logos.forEach(function (logo) {
        container.append(createLogoImage(logo, sizePx, sizeClass));
      });
      return;
    }
    // 今後追加される自治体に専用ロゴがまだない場合は従来の表示を維持する。
    const legacySize = sizeClass === 'detail' ? 'lg' : sizeClass === 'compare' ? 'xs' : 'sm';
    container.append(createSilhouetteBadge(item.silhouetteUrl, legacySize), createFlowerBadge(item, legacySize === 'lg' ? 56 : legacySize === 'xs' ? 32 : 40, legacySize));
  }

  function createBulletList(items, className) {
    const ul = createEl('ul', className || 'kdb-bullet-list');
    if (Array.isArray(items)) {
      items.forEach(function (text) {
        if (!text) return;
        ul.append(createEl('li', '', text));
      });
    }
    return ul;
  }

  function findItemById(id) {
    return state.items.find(function (item) { return item.id === id; }) || null;
  }

  function isCompared(id) {
    return state.compareIds.indexOf(id) !== -1;
  }

  function buildSearchHaystack(item) {
    const details = item.examDetails || {};
    const first = details.firstExam || {};
    const second = details.secondExam || {};
    const parts = [
      item.id,
      item.name,
      item.kana,
      item.prefectureName,
      item.flowerName,
      item.flowerLabel,
      logoCaption(item),
      item.region,
      item.type,
      item.examWindow,
      item.nextFirst,
      item.fiscalYear,
      item.sourceStatus,
      item.specialTracks,
      item.scheduleMemo,
      item.fieldNote,
      details.basisFiscalYear,
      details.recruitmentCategories,
      details.applicationMethod,
      details.upcomingNotice,
      first.schedule,
      first.format,
      first.notes,
      second.schedule,
      second.focusLabel,
      second.practicalSubjects,
      second.notes
    ];
    [details.examSummaryTags, first.subjects, second.subjects, details.exemptionsAndBonus].forEach(function (arr) {
      if (Array.isArray(arr)) {
        arr.forEach(function (entry) { parts.push(entry); });
      }
    });
    FLAG_ORDER.forEach(function (key) {
      if (item.flags && item.flags[key] === true) {
        parts.push(state.flagLabels[key] || key);
      }
    });
    return normalizeText(parts.join(' '));
  }

  function renderSummary() {
    const items = state.items;
    const prefCount = items.filter(function (item) { return item.typeKey === 'prefecture'; }).length;
    const cityCount = items.filter(function (item) { return item.typeKey === 'designated_city' || item.jointCity; }).length;
    let confirmedSlots = 0;
    let pendingSlots = 0;
    items.forEach(function (item) {
      FLAG_ORDER.forEach(function (key) {
        const val = item.flags ? item.flags[key] : '要確認';
        if (val === true || val === false) confirmedSlots += 1;
        else pendingSlots += 1;
      });
    });
    const updatedAt = (state.data && state.data.updatedAt) || '2026-12-31';

    if (el.heroPhase && state.data && state.data.phase) {
      el.heroPhase.textContent = state.data.phase;
    }
    if (el.heroUpdatedAt) el.heroUpdatedAt.textContent = updatedAt;
    if (el.footerUpdatedAt) el.footerUpdatedAt.textContent = updatedAt;
    if (el.kpiTotal) el.kpiTotal.textContent = items.length + '件';
    if (el.kpiTypes) el.kpiTypes.textContent = '都道府県' + prefCount + ' ／ 政令市' + cityCount;
    if (el.kpiConfirmed) el.kpiConfirmed.textContent = '確認済み' + confirmedSlots + '項目 ／ 要確認' + pendingSlots + '項目';
    if (el.kpiUpdatedAt) el.kpiUpdatedAt.textContent = updatedAt;
    if (el.totalCount) el.totalCount.textContent = String(items.length);
  }

  function renderRegionTabs() {
    if (!el.regionTabs) return;
    el.regionTabs.textContent = '';

    const counts = { all: state.items.length };
    state.regions.forEach(function (r) { counts[r] = 0; });
    state.items.forEach(function (item) {
      counts[item.region] = (counts[item.region] || 0) + 1;
    });

    const tabs = [{ key: 'all', label: '全国', count: counts.all }];
    state.regions.forEach(function (r) {
      tabs.push({ key: r, label: r, count: counts[r] || 0 });
    });

    tabs.forEach(function (tab) {
      const btn = createEl('button', 'kdb-region-tab');
      btn.type = 'button';
      btn.dataset.region = tab.key;
      btn.setAttribute('aria-pressed', state.region === tab.key ? 'true' : 'false');
      if (tab.count === 0) btn.classList.add('is-empty');

      btn.append(
        createEl('span', '', tab.label),
        createEl('span', 'kdb-region-tab-count', String(tab.count))
      );

      btn.addEventListener('click', function () {
        state.region = tab.key;
        updateRegionTabStates();
        renderResults();
      });

      el.regionTabs.append(btn);
    });
  }

  function updateRegionTabStates() {
    if (!el.regionTabs) return;
    Array.from(el.regionTabs.querySelectorAll('.kdb-region-tab')).forEach(function (btn) {
      btn.setAttribute('aria-pressed', btn.dataset.region === state.region ? 'true' : 'false');
    });
  }

  function renderRegionGroups(container, results, buildItem, listClass) {
    const groups = new Map();
    results.forEach(function (item) {
      if (!groups.has(item.region)) groups.set(item.region, []);
      groups.get(item.region).push(item);
    });
    const filtered = state.region !== 'all' || state.query.trim() !== '' ||
      state.type !== 'all' || state.flags.size > 0;
    state.regions.forEach(function (region) {
      const items = groups.get(region);
      if (!items) return;
      const section = createEl('details', 'kdb-pick-region');
      section.open = filtered;
      const heading = createEl('summary', 'kdb-pick-heading', region);
      heading.append(createEl('span', 'kdb-region-count', items.length + '件'));
      const list = createEl('div', listClass);
      items.forEach(function (item) {
        list.append(buildItem(item));
      });
      section.append(heading, list);
      container.append(section);
    });
  }

  function buildQuickPick(item) {
    const btn = createEl('button', 'kdb-quick-pick');
    btn.type = 'button';
    btn.dataset.compareId = item.id;
    const active = isCompared(item.id);
    btn.setAttribute('aria-pressed', active ? 'true' : 'false');
    if (active) btn.classList.add('is-selected');

    const logos = municipalLogos(item);
    if (logos.length) {
      logos.forEach(function (logo) {
        const icon = createLogoImage(logo, 24, 'quick');
        icon.alt = '';
        icon.setAttribute('aria-hidden', 'true');
        btn.append(icon);
      });
    } else {
      const flowerUrl = safeAssetPath(item.flowerIconUrl);
      if (flowerUrl) {
        const icon = document.createElement('img');
        icon.className = 'kdb-quick-pick-flower';
        icon.src = flowerUrl;
        icon.alt = '';
        icon.width = 20;
        icon.height = 20;
        icon.setAttribute('aria-hidden', 'true');
        btn.append(icon);
      }
    }

    const labelText = !item.jointCity && item.prefectureName && item.prefectureName !== item.name
      ? item.name + '（' + item.prefectureName + '）'
      : item.name;
    btn.append(createEl('span', '', labelText));

    const mark = createEl('span', 'kdb-quick-pick-mark', active ? '✓' : '＋');
    mark.setAttribute('aria-hidden', 'true');
    btn.append(mark);

    btn.addEventListener('click', function () {
      toggleCompare(item.id);
    });

    return btn;
  }

  function toggleCompare(id) {
    if (!findItemById(id)) return;
    const idx = state.compareIds.indexOf(id);
    if (idx !== -1) {
      state.compareIds.splice(idx, 1);
    } else if (state.compareIds.length < MAX_COMPARE_COUNT) {
      state.compareIds.push(id);
    }
    syncCompareUI();
  }

  function clearCompare() {
    state.compareIds = [];
    syncCompareUI();
    if (el.compareDialog && el.compareDialog.open) {
      closeCompareDialog();
    }
  }

  function syncCompareUI() {
    const count = state.compareIds.length;
    const canCompare = count >= 2;

    if (el.compareQuickPicks) {
      Array.from(el.compareQuickPicks.querySelectorAll('.kdb-quick-pick')).forEach(function (btn) {
        const active = isCompared(btn.dataset.compareId);
        btn.setAttribute('aria-pressed', active ? 'true' : 'false');
        btn.classList.toggle('is-selected', active);
        const mark = btn.querySelector('.kdb-quick-pick-mark');
        if (mark) mark.textContent = active ? '✓' : '＋';
      });
    }

    Array.from(document.querySelectorAll('.kdb-card[data-item-id]')).forEach(function (card) {
      const active = isCompared(card.dataset.itemId);
      card.classList.toggle('is-compared', active);
      const btn = card.querySelector('.kdb-compare-btn');
      if (btn) {
        btn.setAttribute('aria-pressed', active ? 'true' : 'false');
        btn.textContent = active ? '✓ 比較中' : '＋ 比較';
      }
    });

    if (el.openCompareTopBtn) {
      el.openCompareTopBtn.disabled = !canCompare;
      el.openCompareTopBtn.textContent = '比較表を開く（' + count + '件）';
    }
    if (el.clearCompareTopBtn) {
      el.clearCompareTopBtn.hidden = count === 0;
    }
    if (el.compareHelperText) {
      if (count === 0) {
        el.compareHelperText.textContent = 'あと2自治体選ぶと横並び比較できます';
      } else if (count === 1) {
        el.compareHelperText.textContent = 'あと1自治体選ぶと比較表を開けます';
      } else {
        el.compareHelperText.textContent = count + '自治体を横並びで比較できます（最大6自治体）';
      }
    }

    if (el.dialogCompareToggleBtn && state.currentDetailItem) {
      const detailActive = isCompared(state.currentDetailItem.id);
      el.dialogCompareToggleBtn.setAttribute('aria-pressed', detailActive ? 'true' : 'false');
      el.dialogCompareToggleBtn.classList.toggle('is-selected', detailActive);
      el.dialogCompareToggleBtn.textContent = detailActive ? '✓ 比較中（外す）' : '＋ 比較に追加';
    }

    if (el.compareTray) {
      el.compareTray.hidden = count === 0;
      document.body.classList.toggle('has-kdb-compare-tray', count > 0);
    }
    if (el.compareTrayCount) el.compareTrayCount.textContent = String(count);
    if (el.openCompareTrayBtn) {
      el.openCompareTrayBtn.disabled = !canCompare;
      el.openCompareTrayBtn.textContent = canCompare ? '比較表を開く（' + count + '件）' : 'あと1件で比較可';
    }
    if (el.compareTrayChips) {
      el.compareTrayChips.textContent = '';
      state.compareIds.forEach(function (id) {
        const item = findItemById(id);
        if (!item) return;
        const chip = createEl('button', 'kdb-tray-chip');
        chip.type = 'button';
        chip.setAttribute('aria-label', item.name + 'を比較から外す');
        chip.append(createEl('span', '', item.name), createEl('span', 'kdb-tray-chip-x', '×'));
        chip.addEventListener('click', function () {
          toggleCompare(item.id);
        });
        el.compareTrayChips.append(chip);
      });
    }

    if (el.compareDialog && el.compareDialog.open) {
      if (count === 0) {
        closeCompareDialog();
      } else {
        renderCompareTable();
      }
    }
  }

  function filterAndSortItems() {
    const tokens = normalizeText(state.query.trim())
      .split(/\s+/)
      .filter(Boolean);

    const filtered = state.items.filter(function (item) {
      if (state.region !== 'all' && item.region !== state.region) return false;
      if (state.type !== 'all' && item.typeKey !== state.type && !(item.jointCity && state.type === 'designated_city')) return false;
      if (tokens.length > 0) {
        const hay = item._haystack;
        if (!tokens.every(function (token) { return hay.includes(token); })) return false;
      }
      for (const flagKey of state.flags) {
        const val = item.flags ? item.flags[flagKey] : '要確認';
        const allowed = val === true || (state.includePending && val === '要確認');
        if (!allowed) return false;
      }
      return true;
    });

    filtered.sort(function (a, b) {
      if (state.sort === 'kana') {
        return String(a.kana || '').localeCompare(String(b.kana || ''), 'ja') || a._order - b._order;
      }
      if (state.sort === 'updatedAt') {
        return String(b.updatedAt || '').localeCompare(String(a.updatedAt || '')) || a._order - b._order;
      }
      return a._order - b._order;
    });

    return filtered;
  }

  function renderActiveChips() {
    if (!el.activeChips) return;
    el.activeChips.textContent = '';

    const chips = [];
    if (state.region !== 'all') {
      chips.push({
        label: '地域：' + state.region,
        onRemove: function () {
          state.region = 'all';
          updateRegionTabStates();
          renderResults();
        }
      });
    }
    if (state.query.trim()) {
      chips.push({
        label: '語句：' + state.query.trim(),
        onRemove: function () {
          state.query = '';
          if (el.searchInput) el.searchInput.value = '';
          if (el.clearSearchBtn) el.clearSearchBtn.hidden = true;
          renderResults();
        }
      });
    }
    if (state.type !== 'all') {
      chips.push({
        label: '区分：' + (state.type === 'prefecture' ? '都道府県' : '政令指定都市'),
        onRemove: function () {
          state.type = 'all';
          if (el.typeSelect) el.typeSelect.value = 'all';
          renderResults();
        }
      });
    }
    state.flags.forEach(function (flagKey) {
      chips.push({
        label: '制度：' + (state.flagLabels[flagKey] || flagKey),
        onRemove: function () {
          state.flags.delete(flagKey);
          el.flagCheckboxes.forEach(function (cb) {
            if (cb.value === flagKey) cb.checked = false;
          });
          renderResults();
        }
      });
    });
    if (state.includePending && state.flags.size > 0) {
      chips.push({
        label: '「要確認」を含む',
        onRemove: function () {
          state.includePending = false;
          if (el.includePendingFlags) el.includePendingFlags.checked = false;
          renderResults();
        }
      });
    }

    if (chips.length === 0) {
      el.activeChips.hidden = true;
      return;
    }

    el.activeChips.hidden = false;
    chips.forEach(function (chip) {
      const btn = createEl('button', 'kdb-active-chip', chip.label + ' ×');
      btn.type = 'button';
      btn.setAttribute('aria-label', chip.label + ' の条件を外す');
      btn.addEventListener('click', chip.onRemove);
      el.activeChips.append(btn);
    });
  }

  function summarizeFirstExam(details) {
    const first = (details && details.firstExam) || {};
    if (first.format) return first.format;
    if (Array.isArray(first.subjects) && first.subjects.length > 0) return first.subjects[0];
    return '公式要項で確認';
  }

  function summarizeSecondExam(details) {
    const second = (details && details.secondExam) || {};
    if (second.focusLabel) return second.focusLabel;
    if (Array.isArray(second.subjects) && second.subjects.length > 0) return second.subjects[0];
    return '公式要項で確認';
  }

  function buildCard(item) {
    // assets/site.js のカード全体クリック対象にならないよう div.kdb-card を使用
    const active = isCompared(item.id);
    const cardClass = 'kdb-card'
      + (item.typeKey === 'prefecture' ? ' kdb-card--prefecture' : '')
      + (active ? ' is-compared' : '');
    const card = createEl('div', cardClass);
    card.dataset.itemId = item.id;

    // 自治体タイトルバナー（自治体別ロゴ＋自治体名＋比較トグル）
    const titlebar = createEl('div', 'kdb-card-titlebar');
    const emblems = createEl('div', 'kdb-card-emblems');
    appendEmblems(emblems, item, 72, 'card');

    const headingBlock = createEl('div', 'kdb-card-heading-block');
    const prefLine = createEl('div', 'kdb-card-pref-line');
    prefLine.append(createEl('span', 'kdb-card-pref-name', item.prefectureName || item.region));
    const caption = logoCaption(item);
    if (caption) {
      prefLine.append(createEl('span', 'kdb-card-flower-caption', caption));
    }

    const headRow = createEl('div', 'kdb-card-head');
    headRow.append(
      createEl('h3', 'kdb-card-title', item.name),
      createEl('span', 'kdb-card-kana', item.kana)
    );
    headingBlock.append(prefLine, headRow);

    const compareBtn = createEl('button', 'kdb-compare-btn', active ? '✓ 比較中' : '＋ 比較');
    compareBtn.type = 'button';
    compareBtn.setAttribute('aria-pressed', active ? 'true' : 'false');
    compareBtn.setAttribute('aria-label', item.name + 'を比較対象に切り替える');
    compareBtn.addEventListener('click', function () {
      toggleCompare(item.id);
    });

    titlebar.append(emblems, headingBlock, compareBtn);

    const meta = createEl('div', 'kdb-card-meta');
    meta.append(
      createEl('span', 'kdb-pill-region', item.region),
      createEl('span', 'kdb-pill-type', item.type),
      createEl('span', 'kdb-pill-status', item.sourceStatus || '確認中')
    );

    const details = item.examDetails || {};
    const summaryTags = Array.isArray(details.examSummaryTags) ? details.examSummaryTags : [];
    if (summaryTags.length > 0) {
      const tagsWrap = createEl('div', 'kdb-card-tags');
      summaryTags.forEach(function (tag) {
        tagsWrap.append(createEl('span', 'kdb-exam-tag', tag));
      });
      meta.append(tagsWrap);
    }

    // 1次・2次試験の概要ボックス
    const examBox = createEl('dl', 'kdb-card-exam-box');
    [
      ['対象年度', item.fiscalYear || '最新要項参照'],
      ...(item.nextFirst ? [['次回1次', item.nextFirst]] : []),
      ['日程目安', item.examWindow || '確認中（要項参照）'],
      ['1次試験', summarizeFirstExam(details)],
      ['2次試験', summarizeSecondExam(details)]
    ].forEach(function (pair) {
      const row = createEl('div', 'kdb-card-info-row');
      row.append(createEl('dt', '', pair[0]), createEl('dd', '', pair[1]));
      examBox.append(row);
    });

    const flagsWrap = createEl('div', 'kdb-card-flags');
    FLAG_ORDER.forEach(function (key) {
      const value = item.flags ? item.flags[key] : '要確認';
      const info = flagMeta(value);
      const pill = createEl('span', 'kdb-flag ' + info.modifier);
      const iconSpan = createEl('span', '', info.icon);
      iconSpan.setAttribute('aria-hidden', 'true');
      pill.append(iconSpan, document.createTextNode(' ' + (state.flagLabels[key] || key) + '：' + info.short));
      flagsWrap.append(pill);
    });

    const note = createEl('p', 'kdb-card-note', item.fieldNote || '');

    const foot = createEl('div', 'kdb-card-foot');
    foot.append(createEl('span', 'kdb-card-updated', '最終確認日：' + (item.updatedAt || '-')));

    const actions = createEl('div', 'kdb-card-actions');
    const detailBtn = createEl('button', 'kdb-detail-btn', '試験詳細を見る');
    detailBtn.type = 'button';
    detailBtn.addEventListener('click', function () {
      openDetailDialog(item, detailBtn);
    });
    const officialLink = createExternalAnchor(item.officialUrl, '公式ページ ↗', 'kdb-official-btn');
    officialLink.setAttribute('aria-label', item.name + 'の公式ページを新しいタブで開く');

    actions.append(detailBtn, officialLink);
    foot.append(actions);

    card.append(titlebar, meta, examBox, flagsWrap, note, foot);
    return card;
  }

  function renderResults() {
    if (!el.cardsGrid) return;
    const results = filterAndSortItems();
    renderActiveChips();
    if (el.compareQuickPicks) {
      el.compareQuickPicks.replaceChildren();
      renderRegionGroups(el.compareQuickPicks, results, buildQuickPick, 'kdb-pick-list');
    }
    el.samplePresetBtns.forEach(function (button) {
      button.hidden = !button.dataset.sampleIds.split(',').every(function (id) {
        return results.some(function (item) { return item.id === id; });
      });
    });
    const jump = document.getElementById('jumpResults');
    if (jump) {
      jump.textContent = results.length ? '検索結果' + results.length + '件へ ↓' : '該当なし';
      jump.href = results.length ? '#cardsGrid' : '#emptyState';
      if (results.length && results.length !== state.items.length) el.cardsGrid.setAttribute('aria-label', '検索結果' + results.length + '件');
      else el.cardsGrid.setAttribute('aria-label', '検索結果の自治体一覧');
    }

    if (el.matchedCount) el.matchedCount.textContent = String(results.length);
    el.cardsGrid.textContent = '';

    if (results.length === 0) {
      el.emptyState.hidden = false;
      const regionCount = state.region === 'all'
        ? state.items.length
        : state.items.filter(function (item) { return item.region === state.region; }).length;

      if (state.region !== 'all' && regionCount === 0) {
        el.emptyTitle.textContent = state.region + 'の自治体はまだ掲載されていません。';
        el.emptyDesc.textContent = state.region + 'の自治体は、今後の拡大フェーズ（第2段階以降）で順次掲載予定です。「全国」で掲載済みの自治体をご覧ください。';
      } else if (state.flags.size > 0 && !state.includePending) {
        el.emptyTitle.textContent = '確認済みで条件を満たす自治体が見つかりませんでした。';
        el.emptyDesc.textContent = '一部の制度フラグは公式要項で未確認のため「要確認」としています。『「要確認」の自治体も候補に含める』をオンにするか、条件を緩めてお試しください。';
      } else {
        el.emptyTitle.textContent = '条件に合う自治体が見つかりませんでした。';
        el.emptyDesc.textContent = 'キーワードや絞り込み条件を変更して再度お試しください。';
      }
      return;
    }

    el.emptyState.hidden = true;
    // Preserve global ordering when the reader chooses kana or update date.
    if (state.sort === 'code') {
      renderRegionGroups(el.cardsGrid, results, buildCard, 'kdb-cards-grid');
    } else {
      results.forEach(function (item) {
        el.cardsGrid.append(buildCard(item));
      });
    }
  }

  function buildStageCard(stageTitle, badgeText, scheduleText, formatLabel, formatText, subjects, practicalText, notesText, stageModifier) {
    const card = createEl('div', 'kdb-exam-stage-card' + (stageModifier ? ' ' + stageModifier : ''));
    const head = createEl('div', 'kdb-exam-stage-head');
    head.append(createEl('h4', 'kdb-exam-stage-title', stageTitle));
    if (badgeText) head.append(createEl('span', 'kdb-exam-stage-badge', badgeText));
    card.append(head);

    const dl = createEl('dl', 'kdb-stage-dl');
    if (scheduleText) {
      const row = createEl('div', 'kdb-stage-dl-row');
      row.append(createEl('dt', '', '実施日程'), createEl('dd', '', scheduleText));
      dl.append(row);
    }
    if (formatText) {
      const row = createEl('div', 'kdb-stage-dl-row');
      row.append(createEl('dt', '', formatLabel), createEl('dd', '', formatText));
      dl.append(row);
    }
    if (practicalText) {
      const row = createEl('div', 'kdb-stage-dl-row');
      row.append(createEl('dt', '', '実技対象教科'), createEl('dd', '', practicalText));
      dl.append(row);
    }
    card.append(dl);

    if (Array.isArray(subjects) && subjects.length > 0) {
      card.append(createEl('p', 'kdb-stage-subtitle', '主な試験科目・内容'));
      card.append(createBulletList(subjects, 'kdb-bullet-list'));
    }
    if (notesText) {
      card.append(createEl('p', 'kdb-stage-note', notesText));
    }
    return card;
  }

  function openDetailDialog(item, triggerEl) {
    if (!el.dialog || !item) return;
    state.currentDetailItem = item;
    state.lastTrigger = triggerEl || document.activeElement;

    // 各自治体のロゴを表示する。共同選考は2自治体分。
    if (el.dialogEmblems) {
      el.dialogEmblems.textContent = '';
      appendEmblems(el.dialogEmblems, item, 88, 'detail');
    }

    el.dialogBadges.textContent = '';
    el.dialogBadges.append(
      createEl('span', 'kdb-pill-region', item.region),
      createEl('span', 'kdb-pill-type', item.type),
      createEl('span', 'kdb-pill-status', item.sourceStatus || '確認中')
    );

    if (el.dialogPrefecture) {
      el.dialogPrefecture.textContent = (item.prefectureName || '') + (item.prefectureCode ? '（都道府県コード ' + item.prefectureCode + '）' : '');
    }
    el.dialogTitle.textContent = item.name;
    el.dialogKana.textContent = item.kana + '（自治体ID：' + item.id + '）';

    if (el.dialogFlowerMeta) {
      el.dialogFlowerMeta.textContent = '';
      const caption = logoCaption(item);
      if (caption) {
        el.dialogFlowerMeta.append(createEl('span', 'kdb-dialog-flower-label', caption));
      }
      const symUrl = safeExternalUrl(item.flowerOfficialUrl);
      if (symUrl) {
        const a = createEl('a', 'kdb-dialog-flower-link', (item.prefectureName || '都道府県') + 'の公式シンボル案内 ↗');
        a.href = symUrl;
        a.target = '_blank';
        a.rel = 'noopener noreferrer';
        el.dialogFlowerMeta.append(a);
      }
    }

    el.dialogBody.textContent = '';
    const details = item.examDetails || {};
    const first = details.firstExam || {};
    const second = details.secondExam || {};

    if (details.upcomingNotice) {
      const notice = createEl('div', 'kdb-upcoming-callout');
      notice.append(
        createEl('strong', '', '次年度以降の公表済み予定・制度変更'),
        createEl('p', '', details.upcomingNotice)
      );
      el.dialogBody.append(notice);
    }

    // 1. 受験の基本情報
    const basicSec = createEl('section', 'kdb-modal-section');
    basicSec.append(createEl('h3', '', '受験の基本情報・出願方法'));
    const dl = createEl('dl', 'kdb-modal-dl');
    [
      ['対象年度・根拠要項', details.basisFiscalYear || item.fiscalYear || '-'],
      ['主な募集校種・教科', details.recruitmentCategories || '公式要項でご確認ください。'],
      ['出願方法', details.applicationMethod || '公式要項でご確認ください。'],
      ['試験日程', item.examWindow || '確認中（要項参照）'],
      ['最終発表目安', details.finalResultWindow || '公式要項でご確認ください。'],
      ['確認メモ', (item.verifiedByNote || '-') + '（最終確認日：' + (item.updatedAt || '-') + '）']
    ].forEach(function (pair) {
      const row = createEl('div', 'kdb-modal-dl-row');
      row.append(createEl('dt', '', pair[0]), createEl('dd', '', pair[1]));
      dl.append(row);
    });
    basicSec.append(dl);
    el.dialogBody.append(basicSec);

    // 2. 第1次試験・第2次試験の詳細
    const examSec = createEl('section', 'kdb-modal-section');
    examSec.append(createEl('h3', '', '試験科目・第1次試験・第2次試験の内容'));
    const stageGrid = createEl('div', 'kdb-exam-stage-grid');
    stageGrid.append(
      buildStageCard(
        '第1次試験',
        first.format ? '筆記等' : '',
        first.schedule,
        '試験形式',
        first.format,
        first.subjects,
        '',
        first.notes,
        'kdb-exam-stage-card--first'
      ),
      buildStageCard(
        '第2次試験',
        second.focusLabel || '',
        second.schedule,
        '特徴・形式',
        second.focusLabel,
        second.subjects,
        second.practicalSubjects,
        second.notes,
        'kdb-exam-stage-card--second'
      )
    );
    examSec.append(stageGrid);
    el.dialogBody.append(examSec);

    // 3. 主な特別選考・免除・加点
    const exSec = createEl('section', 'kdb-modal-section');
    exSec.append(createEl('h3', '', '主な特別選考・免除・加点制度'));
    if (Array.isArray(details.exemptionsAndBonus) && details.exemptionsAndBonus.length > 0) {
      exSec.append(createBulletList(details.exemptionsAndBonus, 'kdb-bullet-list'));
    }
    if (item.specialTracks) {
      exSec.append(createEl('p', 'kdb-modal-subnote', item.specialTracks));
    }
    el.dialogBody.append(exSec);

    // 4. 制度フラグ
    const flagSec = createEl('section', 'kdb-modal-section');
    flagSec.append(createEl('h3', '', '制度フラグ（確認済み／要確認の区別表示）'));
    const flagGrid = createEl('div', 'kdb-modal-flag-list');
    FLAG_ORDER.forEach(function (key) {
      const value = item.flags ? item.flags[key] : '要確認';
      const info = flagMeta(value);
      const box = createEl('div', 'kdb-modal-flag-item ' + info.itemClass);
      box.append(
        createEl('span', 'kdb-modal-flag-name', state.flagLabels[key] || key),
        createEl('span', 'kdb-modal-flag-state', info.icon + ' ' + info.detail)
      );
      flagGrid.append(box);
    });
    flagSec.append(flagGrid);
    el.dialogBody.append(flagSec);

    // 5. 現場目線コメント
    const fieldSec = createEl('section', 'kdb-modal-section');
    fieldSec.append(
      createEl('h3', '', '現場目線コメント'),
      createEl('p', 'kdb-modal-field-note', item.fieldNote || '')
    );
    el.dialogBody.append(fieldSec);

    // 6. 公式実施要項・出典リンク
    if (Array.isArray(details.sources) && details.sources.length > 0) {
      const srcSec = createEl('section', 'kdb-modal-section');
      srcSec.append(createEl('h3', '', '公式実施要項・出典リンク'));
      const srcList = createEl('ul', 'kdb-source-list');
      details.sources.forEach(function (src) {
        const href = safeExternalUrl(src.url);
        if (!href) return;
        const li = createEl('li', '');
        const a = createEl('a', 'kdb-source-link', (src.label || href) + ' ↗');
        a.href = href;
        a.target = '_blank';
        a.rel = 'noopener noreferrer';
        li.append(a);
        srcList.append(li);
      });
      if (srcList.children.length > 0) {
        srcSec.append(srcList);
        el.dialogBody.append(srcSec);
      }
    }

    // 7. 関連ツール・書籍
    if (Array.isArray(item.relatedTools) && item.relatedTools.length > 0) {
      const toolSec = createEl('section', 'kdb-modal-section');
      toolSec.append(createEl('h3', '', '関連する書籍・ツール'));
      const toolsWrap = createEl('div', 'kdb-modal-tools');
      item.relatedTools.forEach(function (tool) {
        const href = safeInternalUrl(tool.url);
        if (!href) return;
        const a = createEl('a', '', tool.label || href);
        a.href = href;
        if (href.startsWith('http://') || href.startsWith('https://')) {
          a.target = '_blank';
          a.rel = 'noopener noreferrer';
        }
        toolsWrap.append(a);
      });
      if (toolsWrap.children.length > 0) {
        toolSec.append(toolsWrap);
        el.dialogBody.append(toolSec);
      }
    }

    const safeUrl = safeExternalUrl(item.officialUrl);
    if (safeUrl) {
      el.dialogOfficialLink.href = safeUrl;
      el.dialogOfficialLink.target = '_blank';
      el.dialogOfficialLink.rel = 'noopener noreferrer';
      el.dialogOfficialLink.textContent = item.name + 'の公式ページを開く ↗';
      el.dialogOfficialLink.hidden = false;
    } else {
      el.dialogOfficialLink.hidden = true;
    }

    syncCompareUI();

    if (typeof el.dialog.showModal === 'function') {
      if (!el.dialog.open) el.dialog.showModal();
    } else {
      el.dialog.setAttribute('open', '');
    }
  }

  function closeDetailDialog() {
    if (!el.dialog) return;
    if (typeof el.dialog.close === 'function') {
      if (el.dialog.open) el.dialog.close();
    } else {
      el.dialog.removeAttribute('open');
      if (state.lastTrigger && typeof state.lastTrigger.focus === 'function') {
        state.lastTrigger.focus();
      }
    }
  }

  function renderCompareTable() {
    if (!el.compareTableWrap) return;
    el.compareTableWrap.textContent = '';

    const selected = state.compareIds.map(findItemById).filter(Boolean);
    if (el.compareDialogSub) {
      el.compareDialogSub.textContent = selected.length + '件を選択中：' + selected.map(function (i) { return i.name; }).join('・');
    }

    if (selected.length === 0) {
      el.compareTableWrap.append(createEl('p', 'kdb-modal-paragraph', '比較する自治体を選択してください。'));
      return;
    }

    const dates = new Map();
    selected.forEach(function (item) {
      const day = (item.nextFirst || '').split('（')[0];
      if (!day) return;
      if (!dates.has(day)) dates.set(day, []);
      dates.get(day).push(item.name);
    });
    dates.forEach(function (names, day) {
      if (names.length > 1) {
        el.compareTableWrap.append(createEl('p', 'kdb-date-alert',
          '1次試験の予定日が重なります。' + day + '：' + names.join('・') + '。受験区分ごとの日程を公式要項で確認してください。'));
      }
    });

    const table = createEl('table', 'kdb-compare-table');
    const thead = document.createElement('thead');
    const headRow = document.createElement('tr');

    const corner = createEl('th', 'kdb-compare-corner', '比較項目');
    corner.scope = 'col';
    headRow.append(corner);

    selected.forEach(function (item) {
      const th = createEl('th', 'kdb-compare-col-head');
      th.scope = 'col';

      const headInner = createEl('div', 'kdb-compare-col-inner');
      const emblems = createEl('div', 'kdb-compare-emblems');
      appendEmblems(emblems, item, 56, 'compare');

      const copy = createEl('div', 'kdb-compare-col-copy');
      copy.append(
        createEl('span', 'kdb-compare-col-pref', item.prefectureName || item.region),
        createEl('strong', 'kdb-compare-col-name', item.name),
        createEl('span', 'kdb-compare-col-flower', logoCaption(item))
      );

      const removeBtn = createEl('button', 'kdb-compare-remove', '外す ×');
      removeBtn.type = 'button';
      removeBtn.setAttribute('aria-label', item.name + 'を比較表から外す');
      removeBtn.addEventListener('click', function () {
        toggleCompare(item.id);
      });

      headInner.append(emblems, copy, removeBtn);
      th.append(headInner);
      headRow.append(th);
    });
    thead.append(headRow);
    table.append(thead);

    const tbody = document.createElement('tbody');
    const rows = [
      {
        label: '区分・地域',
        render: function (item) {
          return document.createTextNode(item.type + '（' + item.region + '）');
        }
      },
      {
        label: '根拠要項・対象年度',
        render: function (item) {
          const d = item.examDetails || {};
          return document.createTextNode(d.basisFiscalYear || item.fiscalYear || '-');
        }
      },
      {
        label: '出願方法',
        render: function (item) {
          const d = item.examDetails || {};
          return document.createTextNode(d.applicationMethod || '公式要項で確認');
        }
      },
      {
        label: '主な募集校種・教科',
        render: function (item) {
          const d = item.examDetails || {};
          return document.createTextNode(d.recruitmentCategories || '公式要項で確認');
        }
      },
      {
        label: '2027年実施・1次予定日',
        render: function (item) {
          return document.createTextNode(item.nextFirst || '要確認（公式発表を参照）');
        }
      },
      {
        label: '第1次試験（日程・形式）',
        render: function (item) {
          const f = (item.examDetails && item.examDetails.firstExam) || {};
          const box = createEl('div', 'kdb-cmp-stack');
          if (f.schedule) box.append(createEl('strong', 'kdb-cmp-date', f.schedule));
          if (f.format) box.append(createEl('span', '', f.format));
          return box;
        }
      },
      {
        label: '第1次試験の科目',
        render: function (item) {
          const f = (item.examDetails && item.examDetails.firstExam) || {};
          return createBulletList(f.subjects || ['公式要項で確認'], 'kdb-cmp-list');
        }
      },
      {
        label: '第2次試験（日程・特徴）',
        render: function (item) {
          const s = (item.examDetails && item.examDetails.secondExam) || {};
          const box = createEl('div', 'kdb-cmp-stack');
          if (s.schedule) box.append(createEl('strong', 'kdb-cmp-date', s.schedule));
          if (s.focusLabel) box.append(createEl('span', '', s.focusLabel));
          return box;
        }
      },
      {
        label: '第2次試験の内容',
        render: function (item) {
          const s = (item.examDetails && item.examDetails.secondExam) || {};
          return createBulletList(s.subjects || ['公式要項で確認'], 'kdb-cmp-list');
        }
      },
      {
        label: '実技試験の対象教科',
        render: function (item) {
          const s = (item.examDetails && item.examDetails.secondExam) || {};
          return document.createTextNode(s.practicalSubjects || '公式要項で確認');
        }
      },
      {
        label: '特別選考・免除・加点',
        render: function (item) {
          const d = item.examDetails || {};
          return createBulletList(d.exemptionsAndBonus?.length ? d.exemptionsAndBonus : [item.specialTracks || '公式要項で確認'], 'kdb-cmp-list');
        }
      },
      {
        label: '制度フラグ（5項目）',
        render: function (item) {
          const wrap = createEl('div', 'kdb-cmp-flags');
          FLAG_ORDER.forEach(function (key) {
            const info = flagMeta(item.flags ? item.flags[key] : '要確認');
            const pill = createEl('span', 'kdb-flag ' + info.modifier);
            pill.append(document.createTextNode(info.icon + ' ' + (state.flagLabels[key] || key) + '：' + info.short));
            wrap.append(pill);
          });
          return wrap;
        }
      },
      {
        label: '現場目線コメント',
        render: function (item) {
          return document.createTextNode(item.fieldNote || '-');
        }
      },
      {
        label: '詳細・公式ページ',
        render: function (item) {
          const actions = createEl('div', 'kdb-cmp-actions');
          const detailBtn = createEl('button', 'kdb-detail-btn kdb-detail-btn--sm', '試験詳細を見る');
          detailBtn.type = 'button';
          detailBtn.addEventListener('click', function () {
            closeCompareDialog();
            openDetailDialog(item, detailBtn);
          });
          const official = createExternalAnchor(item.officialUrl, '公式ページ ↗', 'kdb-official-btn kdb-official-btn--sm');
          actions.append(detailBtn, official);
          return actions;
        }
      }
    ];

    rows.forEach(function (rowDef) {
      const tr = document.createElement('tr');
      const th = createEl('th', 'kdb-compare-row-head', rowDef.label);
      th.scope = 'row';
      tr.append(th);

      selected.forEach(function (item) {
        const td = createEl('td', 'kdb-compare-cell');
        td.append(rowDef.render(item));
        tr.append(td);
      });
      tbody.append(tr);
    });

    table.append(tbody);
    el.compareTableWrap.append(table);
  }

  function openCompareDialog(triggerEl) {
    if (!el.compareDialog || state.compareIds.length < 2) return;
    state.lastCompareTrigger = triggerEl || document.activeElement;
    renderCompareTable();

    if (typeof el.compareDialog.showModal === 'function') {
      if (!el.compareDialog.open) el.compareDialog.showModal();
    } else {
      el.compareDialog.setAttribute('open', '');
    }
  }

  function closeCompareDialog() {
    if (!el.compareDialog) return;
    if (typeof el.compareDialog.close === 'function') {
      if (el.compareDialog.open) el.compareDialog.close();
    } else {
      el.compareDialog.removeAttribute('open');
      if (state.lastCompareTrigger && typeof state.lastCompareTrigger.focus === 'function') {
        state.lastCompareTrigger.focus();
      }
    }
  }

  function resetAllFilters() {
    state.region = 'all';
    state.query = '';
    state.type = 'all';
    state.sort = 'code';
    state.flags.clear();
    state.includePending = false;

    if (el.searchInput) el.searchInput.value = '';
    if (el.clearSearchBtn) el.clearSearchBtn.hidden = true;
    if (el.typeSelect) el.typeSelect.value = 'all';
    if (el.sortSelect) el.sortSelect.value = 'code';
    if (el.includePendingFlags) el.includePendingFlags.checked = false;
    el.flagCheckboxes.forEach(function (cb) { cb.checked = false; });

    updateRegionTabStates();
    renderResults();
  }

  function bindEvents() {
    if (el.searchInput) {
      el.searchInput.addEventListener('input', function () {
        state.query = el.searchInput.value;
        if (el.clearSearchBtn) el.clearSearchBtn.hidden = !state.query;
        renderResults();
      });
    }
    if (el.clearSearchBtn) {
      el.clearSearchBtn.addEventListener('click', function () {
        state.query = '';
        el.searchInput.value = '';
        el.clearSearchBtn.hidden = true;
        renderResults();
        el.searchInput.focus();
      });
    }
    if (el.typeSelect) {
      el.typeSelect.addEventListener('change', function () {
        state.type = el.typeSelect.value;
        renderResults();
      });
    }
    if (el.sortSelect) {
      el.sortSelect.addEventListener('change', function () {
        state.sort = el.sortSelect.value;
        renderResults();
      });
    }
    el.flagCheckboxes.forEach(function (cb) {
      cb.addEventListener('change', function () {
        if (cb.checked) state.flags.add(cb.value);
        else state.flags.delete(cb.value);
        renderResults();
      });
    });
    if (el.includePendingFlags) {
      el.includePendingFlags.addEventListener('change', function () {
        state.includePending = el.includePendingFlags.checked;
        renderResults();
      });
    }
    if (el.resetAllBtn) el.resetAllBtn.addEventListener('click', resetAllFilters);
    if (el.emptyResetBtn) el.emptyResetBtn.addEventListener('click', resetAllFilters);

    if (el.openCompareTopBtn) {
      el.openCompareTopBtn.addEventListener('click', function () {
        openCompareDialog(el.openCompareTopBtn);
      });
    }
    if (el.openCompareTrayBtn) {
      el.openCompareTrayBtn.addEventListener('click', function () {
        openCompareDialog(el.openCompareTrayBtn);
      });
    }
    if (el.samplePresetBtns.length > 0) {
      el.samplePresetBtns.forEach(function (btn) {
        btn.addEventListener('click', function () {
          const raw = btn.dataset.sampleIds || '';
          const parsed = raw
            .split(',')
            .map(function (s) { return s.trim(); })
            .filter(function (id, index, arr) {
              return Boolean(findItemById(id)) && arr.indexOf(id) === index;
            })
            .slice(0, MAX_COMPARE_COUNT);
          state.compareIds = parsed.length >= 2
            ? parsed
            : SAMPLE_COMPARE_IDS.filter(function (id) { return Boolean(findItemById(id)); });
          syncCompareUI();
          openCompareDialog(btn);
        });
      });
    } else if (el.sampleCompareBtn) {
      el.sampleCompareBtn.addEventListener('click', function () {
        state.compareIds = SAMPLE_COMPARE_IDS.filter(function (id) { return Boolean(findItemById(id)); });
        syncCompareUI();
        openCompareDialog(el.sampleCompareBtn);
      });
    }
    if (el.clearCompareTopBtn) el.clearCompareTopBtn.addEventListener('click', clearCompare);
    if (el.clearCompareTrayBtn) el.clearCompareTrayBtn.addEventListener('click', clearCompare);
    if (el.compareClearModalBtn) el.compareClearModalBtn.addEventListener('click', clearCompare);

    if (el.dialogCompareToggleBtn) {
      el.dialogCompareToggleBtn.addEventListener('click', function () {
        if (state.currentDetailItem) {
          toggleCompare(state.currentDetailItem.id);
        }
      });
    }
    if (el.dialogCloseBtn) el.dialogCloseBtn.addEventListener('click', closeDetailDialog);
    if (el.dialogCloseFooterBtn) el.dialogCloseFooterBtn.addEventListener('click', closeDetailDialog);
    if (el.dialog) {
      el.dialog.addEventListener('click', function (event) {
        if (event.target === el.dialog) closeDetailDialog();
      });
      el.dialog.addEventListener('close', function () {
        if (state.lastTrigger && typeof state.lastTrigger.focus === 'function') {
          state.lastTrigger.focus();
        }
      });
    }

    if (el.compareCloseBtn) el.compareCloseBtn.addEventListener('click', closeCompareDialog);
    if (el.compareCloseFooterBtn) el.compareCloseFooterBtn.addEventListener('click', closeCompareDialog);
    if (el.compareDialog) {
      el.compareDialog.addEventListener('click', function (event) {
        if (event.target === el.compareDialog) closeCompareDialog();
      });
      el.compareDialog.addEventListener('close', function () {
        if (state.lastCompareTrigger && typeof state.lastCompareTrigger.focus === 'function') {
          state.lastCompareTrigger.focus();
        }
      });
    }
  }

  function openDeepLinkIfPresent() {
    try {
      const params = new URLSearchParams(window.location.search);
      const compareParam = params.get('compare');
      if (compareParam) {
        const requested = compareParam
          .split(',')
          .map(function (s) { return s.trim(); })
          .filter(function (id, index, arr) {
            return Boolean(findItemById(id)) && arr.indexOf(id) === index;
          })
          .slice(0, MAX_COMPARE_COUNT);
        if (requested.length >= 2) {
          state.compareIds = requested;
          syncCompareUI();
          openCompareDialog(null);
          return;
        }
      }
      const id = params.get('id');
      if (!id) return;
      const target = findItemById(id);
      if (target) openDetailDialog(target, null);
    } catch (e) {
      // クエリ解釈エラーは無視する
    }
  }

  function loadData() {
    fetch('./data/index.json', { cache: 'no-cache' })
      .then(function (response) {
        if (!response.ok) throw new Error('HTTP ' + response.status);
        return response.json();
      })
      .then(function (json) {
        state.data = json;
        if (json.flagLabels && typeof json.flagLabels === 'object') {
          state.flagLabels = Object.assign({}, DEFAULT_FLAG_LABELS, json.flagLabels);
        }
        state.regions = Array.isArray(json.regions) && json.regions.length > 0
          ? json.regions.slice()
          : ['北海道・東北', '関東', '中部', '近畿', '中国・四国', '九州・沖縄'];
        state.items = (Array.isArray(json.items) ? json.items : []).map(function (item, index) {
          const enriched = Object.assign({}, item, { _order: index });
          enriched._haystack = buildSearchHaystack(enriched);
          return enriched;
        });

        el.errorState.hidden = true;
        const requestedRegion = new URLSearchParams(location.search).get('region');
        if (requestedRegion === 'kanto') state.region = '関東';
        if (requestedRegion === 'chubu') state.region = '中部';
        if (requestedRegion === 'kinki') state.region = '近畿';
        if (requestedRegion === 'chugoku-shikoku') state.region = '中国・四国';
        if (requestedRegion === 'kyushu-okinawa') state.region = '九州・沖縄';
        if (requestedRegion === 'hokkaido-tohoku') state.region = '北海道・東北';
        renderSummary();
        renderRegionTabs();
        renderResults();
        syncCompareUI();
        openDeepLinkIfPresent();
      })
      .catch(function () {
        el.cardsGrid.textContent = '';
        el.emptyState.hidden = true;
        el.errorState.hidden = false;
      });
  }

  bindEvents();
  loadData();
})();
