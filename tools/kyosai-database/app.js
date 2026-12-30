/* 全国教員採用試験データベース（主要6都市先行版）UIロジック */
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
    lastTrigger: null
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
    dialog: document.getElementById('detailDialog'),
    dialogBadges: document.getElementById('dialogBadges'),
    dialogTitle: document.getElementById('dialogTitle'),
    dialogKana: document.getElementById('dialogKana'),
    dialogBody: document.getElementById('dialogBody'),
    dialogOfficialLink: document.getElementById('dialogOfficialLink'),
    dialogCloseBtn: document.getElementById('dialogCloseBtn'),
    dialogCloseFooterBtn: document.getElementById('dialogCloseFooterBtn')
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

  function buildSearchHaystack(item) {
    const parts = [
      item.id,
      item.name,
      item.kana,
      item.region,
      item.type,
      item.examWindow,
      item.fiscalYear,
      item.sourceStatus,
      item.specialTracks,
      item.scheduleMemo,
      item.fieldNote
    ];
    FLAG_ORDER.forEach(function (key) {
      if (item.flags && item.flags[key] === true) {
        parts.push(state.flagLabels[key] || key);
      }
    });
    return normalizeText(parts.join(' '));
  }

  function createExternalAnchor(url, label, className) {
    const safeUrl = safeExternalUrl(url);
    if (!safeUrl) {
      const span = createEl('span', className, '公式リンク準備中');
      return span;
    }
    const a = createEl('a', className, label);
    a.href = safeUrl;
    a.target = '_blank';
    a.rel = 'noopener noreferrer';
    return a;
  }

  function renderSummary() {
    const items = state.items;
    const prefCount = items.filter(function (item) { return item.typeKey === 'prefecture'; }).length;
    const cityCount = items.filter(function (item) { return item.typeKey === 'designated_city'; }).length;
    const confirmedItems = items.filter(function (item) {
      return FLAG_ORDER.some(function (key) {
        return item.flags && item.flags[key] === true;
      });
    }).length;
    const updatedAt = (state.data && state.data.updatedAt) || '2026-12-30';

    if (el.heroPhase && state.data && state.data.phase) {
      el.heroPhase.textContent = state.data.phase;
    }
    if (el.heroUpdatedAt) el.heroUpdatedAt.textContent = updatedAt;
    if (el.footerUpdatedAt) el.footerUpdatedAt.textContent = updatedAt;
    if (el.kpiTotal) el.kpiTotal.textContent = items.length + '自治体';
    if (el.kpiTypes) el.kpiTypes.textContent = '都' + prefCount + ' ／ 政令市' + cityCount;
    if (el.kpiConfirmed) el.kpiConfirmed.textContent = '確認済み' + confirmedItems + ' ／ 要確認中心' + (items.length - confirmedItems);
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

      const labelSpan = createEl('span', '', tab.label);
      const countSpan = createEl('span', 'kdb-region-tab-count', String(tab.count));
      btn.append(labelSpan, countSpan);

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

  function filterAndSortItems() {
    const tokens = normalizeText(state.query.trim())
      .split(/\s+/)
      .filter(Boolean);

    const filtered = state.items.filter(function (item) {
      if (state.region !== 'all' && item.region !== state.region) {
        return false;
      }
      if (state.type !== 'all' && item.typeKey !== state.type) {
        return false;
      }
      if (tokens.length > 0) {
        const hay = item._haystack;
        if (!tokens.every(function (token) { return hay.includes(token); })) {
          return false;
        }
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

  function buildCard(item) {
    // assets/site.js のカード全体クリック対象にならないよう div.kdb-card を使用
    const card = createEl('div', 'kdb-card' + (item.typeKey === 'prefecture' ? ' kdb-card--prefecture' : ''));

    const meta = createEl('div', 'kdb-card-meta');
    meta.append(
      createEl('span', 'kdb-pill-region', item.region),
      createEl('span', 'kdb-pill-type', item.type),
      createEl('span', 'kdb-pill-status', item.sourceStatus || '確認中')
    );

    const head = createEl('div', 'kdb-card-head');
    head.append(
      createEl('h3', 'kdb-card-title', item.name),
      createEl('span', 'kdb-card-kana', item.kana)
    );

    const dl = createEl('dl', 'kdb-card-info');
    [
      ['対象年度', item.fiscalYear || '最新要項参照'],
      ['1次試験目安', item.examWindow || '確認中（要項参照）']
    ].forEach(function (pair) {
      const row = createEl('div', 'kdb-card-info-row');
      row.append(createEl('dt', '', pair[0]), createEl('dd', '', pair[1]));
      dl.append(row);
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
    const detailBtn = createEl('button', 'kdb-detail-btn', '詳細を見る');
    detailBtn.type = 'button';
    detailBtn.addEventListener('click', function () {
      openDetailDialog(item, detailBtn);
    });
    const officialLink = createExternalAnchor(item.officialUrl, '公式ページ ↗', 'kdb-official-btn');
    officialLink.setAttribute('aria-label', item.name + 'の公式ページを新しいタブで開く');

    actions.append(detailBtn, officialLink);
    foot.append(actions);

    card.append(meta, head, dl, flagsWrap, note, foot);
    return card;
  }

  function renderResults() {
    if (!el.cardsGrid) return;
    const results = filterAndSortItems();
    renderActiveChips();

    if (el.matchedCount) el.matchedCount.textContent = String(results.length);
    el.cardsGrid.textContent = '';

    if (results.length === 0) {
      el.emptyState.hidden = false;
      const regionCount = state.region === 'all'
        ? state.items.length
        : state.items.filter(function (item) { return item.region === state.region; }).length;

      if (state.region !== 'all' && regionCount === 0) {
        el.emptyTitle.textContent = state.region + 'の自治体はまだ掲載されていません。';
        el.emptyDesc.textContent = state.region + 'の自治体は、今後の拡大フェーズ（第2段階以降）で順次掲載予定です。現在は主要6都市先行版をご覧いただけます。';
      } else if (state.flags.size > 0 && !state.includePending) {
        el.emptyTitle.textContent = '確認済みで条件を満たす自治体が見つかりませんでした。';
        el.emptyDesc.textContent = '主要6都市先行版では多くの制度フラグが「要確認」となっています。『「要確認」の自治体も候補に含める』をオンにするか、条件を緩めてお試しください。';
      } else {
        el.emptyTitle.textContent = '条件に合う自治体が見つかりませんでした。';
        el.emptyDesc.textContent = 'キーワードや絞り込み条件を変更して再度お試しください。';
      }
      return;
    }

    el.emptyState.hidden = true;
    results.forEach(function (item) {
      el.cardsGrid.append(buildCard(item));
    });
  }

  function openDetailDialog(item, triggerEl) {
    if (!el.dialog) return;
    state.lastTrigger = triggerEl || document.activeElement;

    el.dialogBadges.textContent = '';
    el.dialogBadges.append(
      createEl('span', 'kdb-pill-region', item.region),
      createEl('span', 'kdb-pill-type', item.type),
      createEl('span', 'kdb-pill-status', item.sourceStatus || '確認中')
    );

    el.dialogTitle.textContent = item.name;
    el.dialogKana.textContent = item.kana + '（自治体ID：' + item.id + '）';
    el.dialogBody.textContent = '';

    // 基本情報
    const basicSec = createEl('section', 'kdb-modal-section');
    basicSec.append(createEl('h3', '', '基本情報・確認状況'));
    const dl = createEl('dl', 'kdb-modal-dl');
    [
      ['対象年度', item.fiscalYear || '-'],
      ['1次試験目安', item.examWindow || '確認中（要項参照）'],
      ['確認ステータス', item.sourceStatus || '-'],
      ['確認メモ', item.verifiedByNote || '-'],
      ['最終確認日', item.updatedAt || '-']
    ].forEach(function (pair) {
      const row = createEl('div', 'kdb-modal-dl-row');
      row.append(createEl('dt', '', pair[0]), createEl('dd', '', pair[1]));
      dl.append(row);
    });
    basicSec.append(dl);
    el.dialogBody.append(basicSec);

    // 制度フラグ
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

    // 特別選考・特徴
    const trackSec = createEl('section', 'kdb-modal-section');
    trackSec.append(
      createEl('h3', '', '特別選考・試験の特徴'),
      createEl('p', 'kdb-modal-paragraph', item.specialTracks || '公式要項でご確認ください。')
    );
    el.dialogBody.append(trackSec);

    // 日程・公表情報メモ
    const schedSec = createEl('section', 'kdb-modal-section');
    schedSec.append(
      createEl('h3', '', '日程・公表情報メモ'),
      createEl('p', 'kdb-modal-paragraph', item.scheduleMemo || '最新情報は公式ページでご確認ください。')
    );
    el.dialogBody.append(schedSec);

    // 現場目線コメント
    const fieldSec = createEl('section', 'kdb-modal-section');
    fieldSec.append(
      createEl('h3', '', '現場目線コメント'),
      createEl('p', 'kdb-modal-field-note', item.fieldNote || '')
    );
    el.dialogBody.append(fieldSec);

    // 関連ツール・書籍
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

    if (typeof el.dialog.showModal === 'function') {
      el.dialog.showModal();
    } else {
      el.dialog.setAttribute('open', '');
    }
  }

  function closeDetailDialog() {
    if (!el.dialog) return;
    if (typeof el.dialog.close === 'function') {
      el.dialog.close();
    } else {
      el.dialog.removeAttribute('open');
      if (state.lastTrigger && typeof state.lastTrigger.focus === 'function') {
        state.lastTrigger.focus();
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

    if (el.dialogCloseBtn) el.dialogCloseBtn.addEventListener('click', closeDetailDialog);
    if (el.dialogCloseFooterBtn) el.dialogCloseFooterBtn.addEventListener('click', closeDetailDialog);
    if (el.dialog) {
      el.dialog.addEventListener('click', function (event) {
        if (event.target === el.dialog) {
          closeDetailDialog();
        }
      });
      el.dialog.addEventListener('close', function () {
        if (state.lastTrigger && typeof state.lastTrigger.focus === 'function') {
          state.lastTrigger.focus();
        }
      });
    }
  }

  function openDeepLinkIfPresent() {
    try {
      const id = new URLSearchParams(window.location.search).get('id');
      if (!id) return;
      const target = state.items.find(function (item) { return item.id === id; });
      if (target) openDetailDialog(target, null);
    } catch (e) {
      // クエリ解釈エラーは無視する
    }
  }

  function loadData() {
    fetch('./data/index.json', { cache: 'no-cache' })
      .then(function (response) {
        if (!response.ok) {
          throw new Error('HTTP ' + response.status);
        }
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
        renderSummary();
        renderRegionTabs();
        renderResults();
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
