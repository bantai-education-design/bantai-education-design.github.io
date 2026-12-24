(() => {
  "use strict";

  const CATEGORY_META = {
    "博物館・歴史・民俗": { color: "#8b5a2b", icon: "🏛️", short: "博物館・歴史" },
    "美術館・工芸・書道・写真": { color: "#7c2d57", icon: "🎨", short: "美術館・書道・写真" },
    "科学館・プラネタリウム": { color: "#0e6ba8", icon: "🔭", short: "科学館・天文" },
    "動物園・水族館": { color: "#1e7a56", icon: "🐧", short: "動物園・水族館" },
    "庭園・植物園・自然観察園": { color: "#4a7c2c", icon: "🌿", short: "庭園・植物園" },
    "工場見学・企業ミュージアム": { color: "#3d5a80", icon: "🏭", short: "工場見学・企業館" }
  };

  const CATEGORY_ORDER = Object.keys(CATEGORY_META);
  const COMMON_FEE_NOTE = "対象は主に常設展・通常入園です。特別展や最新条件は公式サイトをご確認ください。";

  const state = {
    allItems: [],
    updatedAt: "-",
    verificationSummary: null,
    keyword: "",
    category: "all",
    areaGroup: "all",
    municipality: "",
    checks: {
      reservation: new Set(),
      fee_badge: new Set(),
      fee_band: new Set(),
      style: new Set(),
      companion: new Set(),
      scale: new Set(),
      operator: new Set(),
      subject: new Set()
    },
    sortBy: "no",
    detailCache: new Map(),
    currentDetailId: null,
    lastTriggerEl: null,
    bundleLoadPromise: null
  };

  const els = {
    headerTotalCount: document.getElementById("headerTotalCount"),
    headerVerifiedBadge: document.getElementById("headerVerifiedBadge"),
    totalCount: document.getElementById("totalCount"),
    matchedCount: document.getElementById("matchedCount"),
    updatedAt: document.getElementById("updatedAt"),
    searchInput: document.getElementById("searchInput"),
    clearSearchBtn: document.getElementById("clearSearchBtn"),
    categoryButtons: document.getElementById("categoryButtons"),
    areaGroupButtons: document.getElementById("areaGroupButtons"),
    municipalitySelect: document.getElementById("municipalitySelect"),
    sortSelect: document.getElementById("sortSelect"),
    resetAllBtn: document.getElementById("resetAllBtn"),
    emptyResetBtn: document.getElementById("emptyResetBtn"),
    activeChips: document.getElementById("activeChips"),
    cardsGrid: document.getElementById("cardsGrid"),
    emptyState: document.getElementById("emptyState"),
    detailModal: document.getElementById("detailModal"),
    modalTopBadges: document.getElementById("modalTopBadges"),
    modalTitle: document.getElementById("modalTitle"),
    modalKana: document.getElementById("modalKana"),
    modalBody: document.getElementById("modalBody"),
    closeModalBtn: document.getElementById("closeModalBtn"),
    closeModalFooterBtn: document.getElementById("closeModalFooterBtn"),
    copyLinkBtn: document.getElementById("copyLinkBtn")
  };

  function normalizeForSearch(text) {
    if (!text) return "";
    const nfkc = String(text).normalize("NFKC").toLowerCase();
    let out = "";
    for (let i = 0; i < nfkc.length; i += 1) {
      const code = nfkc.charCodeAt(i);
      if (code >= 0x30a1 && code <= 0x30f6) {
        out += String.fromCharCode(code - 0x60);
      } else {
        out += nfkc[i];
      }
    }
    return out.replace(/\s+/g, " ").trim();
  }

  function isSafeHttpUrl(url) {
    if (typeof url !== "string") return false;
    return /^https?:\/\/[^\s<>"{}|\\^`]+$/i.test(url.trim());
  }

  function isSafePhotoPath(path) {
    if (typeof path !== "string") return false;
    return /^assets\/images\/[a-z0-9/_-]+\.(?:webp|png|jpe?g)$/i.test(path.trim());
  }

  function statusClass(status) {
    if (status === "公開中") return "is-open";
    if (status === "休館・リニューアル中") return "is-renovation";
    return "is-pending";
  }

  function ensureBundleLoaded() {
    if (window.BANTAI_MUSEUM_DB_BUNDLE) {
      return Promise.resolve(window.BANTAI_MUSEUM_DB_BUNDLE);
    }
    if (state.bundleLoadPromise) {
      return state.bundleLoadPromise;
    }
    state.bundleLoadPromise = new Promise((resolve, reject) => {
      const s = document.createElement("script");
      s.src = "data/areas/tokyo/bundle.js";
      s.onload = () => {
        if (window.BANTAI_MUSEUM_DB_BUNDLE) resolve(window.BANTAI_MUSEUM_DB_BUNDLE);
        else reject(new Error("データの読み込みに失敗しました。"));
      };
      s.onerror = () => reject(new Error("データの読み込みに失敗しました。"));
      document.head.appendChild(s);
    });
    return state.bundleLoadPromise;
  }

  async function loadListData() {
    if (window.location.protocol === "file:") {
      const bundle = await ensureBundleLoaded();
      return bundle.list;
    }
    try {
      const res = await fetch("data/areas/tokyo/list.json", { cache: "no-cache" });
      if (!res.ok) throw new Error("HTTP " + res.status);
      return await res.json();
    } catch (_err) {
      const bundle = await ensureBundleLoaded();
      return bundle.list;
    }
  }

  async function loadDetailData(id) {
    if (state.detailCache.has(id)) {
      return state.detailCache.get(id);
    }
    if (window.location.protocol !== "file:") {
      try {
        const res = await fetch(`data/areas/tokyo/items/${encodeURIComponent(id)}.json`, { cache: "no-cache" });
        if (!res.ok) throw new Error("HTTP " + res.status);
        const data = await res.json();
        state.detailCache.set(id, data);
        return data;
      } catch (_err) {
        // Fallback to bundle.js below
      }
    }
    try {
      const bundle = await ensureBundleLoaded();
      if (bundle.details && bundle.details[id]) {
        const data = bundle.details[id];
        state.detailCache.set(id, data);
        return data;
      }
    } catch (_err) {
      return null;
    }
    return null;
  }

  function renderCategoryButtons() {
    const counts = {};
    for (const item of state.allItems) {
      counts[item.category] = (counts[item.category] || 0) + 1;
    }

    const buttons = [
      {
        key: "all",
        label: "すべて表示",
        color: "#c9a66a",
        count: state.allItems.length
      },
      ...CATEGORY_ORDER.map((cat) => ({
        key: cat,
        label: CATEGORY_META[cat].short,
        color: CATEGORY_META[cat].color,
        count: counts[cat] || 0
      }))
    ];

    els.categoryButtons.textContent = "";
    const frag = document.createDocumentFragment();
    for (const b of buttons) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "mdb-cat-btn" + (state.category === b.key ? " active" : "");
      btn.dataset.category = b.key;
      btn.setAttribute("aria-pressed", state.category === b.key ? "true" : "false");

      const wrap = document.createElement("span");
      wrap.className = "mdb-cat-label-wrap";
      const dot = document.createElement("span");
      dot.className = "mdb-cat-dot";
      dot.style.backgroundColor = b.color;
      const lbl = document.createElement("span");
      lbl.textContent = b.label;
      wrap.append(dot, lbl);

      const cnt = document.createElement("span");
      cnt.className = "mdb-cat-count";
      cnt.textContent = String(b.count);

      btn.append(wrap, cnt);
      frag.appendChild(btn);
    }
    els.categoryButtons.appendChild(frag);
  }

  function populateMunicipalities() {
    const set = new Set();
    for (const item of state.allItems) {
      if (state.areaGroup === "all" || item.area_group === state.areaGroup) {
        if (item.municipality) set.add(item.municipality);
      }
    }
    const sorted = Array.from(set).sort((a, b) => a.localeCompare(b, "ja"));
    const prev = state.municipality;
    els.municipalitySelect.textContent = "";

    const defaultOpt = document.createElement("option");
    defaultOpt.value = "";
    defaultOpt.textContent = "すべての市区町村";
    els.municipalitySelect.appendChild(defaultOpt);

    for (const m of sorted) {
      const opt = document.createElement("option");
      opt.value = m;
      opt.textContent = m;
      els.municipalitySelect.appendChild(opt);
    }

    if (sorted.includes(prev)) {
      els.municipalitySelect.value = prev;
    } else {
      state.municipality = "";
      els.municipalitySelect.value = "";
    }
  }

  function matchesFeeBand(selectedBands, itemFeeBand) {
    if (selectedBands.has(itemFeeBand)) return true;
    // 「500円以下」には「無料」も含める
    if (selectedBands.has("500円以下") && itemFeeBand === "無料") return true;
    return false;
  }

  function matchesFilters(item) {
    if (state.category !== "all" && item.category !== state.category) return false;
    if (state.areaGroup !== "all" && item.area_group !== state.areaGroup) return false;
    if (state.municipality && item.municipality !== state.municipality) return false;

    if (state.keyword) {
      const tokens = normalizeForSearch(state.keyword).split(" ").filter(Boolean);
      const hay = item.search_text || normalizeForSearch(
        [item.name, item.kana, item.municipality, item.station_access, item.short_summary].join(" ")
      );
      for (const token of tokens) {
        if (!hay.includes(token)) return false;
      }
    }

    const hasFeeResChecks =
      state.checks.reservation.size > 0 ||
      state.checks.fee_badge.size > 0 ||
      state.checks.fee_band.size > 0;
    if (hasFeeResChecks) {
      const okRes = state.checks.reservation.has(item.reservation_type);
      const okBand = matchesFeeBand(state.checks.fee_band, item.fee_band);
      const okBadge = (item.fee_badges || []).some((b) => state.checks.fee_badge.has(b));
      if (!okRes && !okBand && !okBadge) return false;
    }

    if (state.checks.style.size > 0) {
      if (!(item.style_tags || []).some((t) => state.checks.style.has(t))) return false;
    }

    if (state.checks.companion.size > 0) {
      if (!(item.companion_tags || []).some((t) => state.checks.companion.has(t))) return false;
    }

    if (state.checks.scale.size > 0) {
      if (!state.checks.scale.has(item.scale_level)) return false;
    }

    if (state.checks.operator.size > 0) {
      if (!state.checks.operator.has(item.operator_group)) return false;
    }

    if (state.checks.subject.size > 0) {
      if (!(item.subjects || []).some((s) => state.checks.subject.has(s))) return false;
    }

    return true;
  }

  function sortItems(items) {
    const arr = [...items];
    if (state.sortBy === "kana") {
      arr.sort((a, b) => (a.kana || a.name).localeCompare(b.kana || b.name, "ja"));
    } else if (state.sortBy === "category") {
      arr.sort((a, b) => {
        const diff = CATEGORY_ORDER.indexOf(a.category) - CATEGORY_ORDER.indexOf(b.category);
        return diff !== 0 ? diff : a.no - b.no;
      });
    } else if (state.sortBy === "municipality") {
      arr.sort((a, b) => (a.municipality || "").localeCompare(b.municipality || "", "ja") || a.no - b.no);
    } else {
      arr.sort((a, b) => a.no - b.no);
    }
    return arr;
  }

  function renderActiveChips() {
    const chips = [];
    if (state.keyword) {
      chips.push({ label: `キーワード：${state.keyword}`, action: "keyword" });
    }
    if (state.category !== "all") {
      chips.push({ label: `カテゴリー：${state.category}`, action: "category" });
    }
    if (state.areaGroup !== "all") {
      chips.push({ label: `エリア：${state.areaGroup}`, action: "areaGroup" });
    }
    if (state.municipality) {
      chips.push({ label: `市区町村：${state.municipality}`, action: "municipality" });
    }
    for (const [type, set] of Object.entries(state.checks)) {
      for (const val of set) {
        chips.push({ label: val, action: `check:${type}:${val}` });
      }
    }

    els.activeChips.textContent = "";
    if (chips.length === 0) {
      els.activeChips.hidden = true;
      return;
    }

    els.activeChips.hidden = false;
    const frag = document.createDocumentFragment();
    for (const c of chips) {
      const span = document.createElement("span");
      span.className = "mdb-active-chip";
      const txt = document.createElement("span");
      txt.textContent = c.label;
      const btn = document.createElement("button");
      btn.type = "button";
      btn.dataset.remove = c.action;
      btn.setAttribute("aria-label", `${c.label}を解除`);
      btn.textContent = "×";
      span.append(txt, btn);
      frag.appendChild(span);
    }
    els.activeChips.appendChild(frag);
  }

  function createTagSpan(text, extraClass) {
    const span = document.createElement("span");
    span.className = "mdb-tag" + (extraClass ? " " + extraClass : "");
    span.textContent = text;
    return span;
  }

  function buildCard(item) {
    const meta = CATEGORY_META[item.category] || { color: "#172b4d", icon: "📍", short: item.category };
    const hasPhoto = Boolean(item.thumbnail && isSafePhotoPath(item.thumbnail));

    const article = document.createElement("article");
    article.className = "mdb-card";

    const visual = document.createElement("div");
    visual.className = "mdb-card-visual" + (hasPhoto ? " has-photo" : "");
    if (hasPhoto) {
      visual.style.backgroundImage = `url("${item.thumbnail}")`;
    } else {
      visual.style.background = `linear-gradient(135deg, ${meta.color} 0%, #0f1e36 100%)`;
    }

    const top = document.createElement("div");
    top.className = "mdb-visual-top";
    const catPill = document.createElement("span");
    catPill.className = "mdb-cat-pill";
    catPill.textContent = meta.short;
    const areaPill = document.createElement("span");
    areaPill.className = "mdb-area-pill";
    areaPill.textContent = item.municipality || "";
    top.append(catPill, areaPill);
    visual.appendChild(top);

    if (!hasPhoto) {
      const iconEl = document.createElement("div");
      iconEl.className = "mdb-visual-icon";
      iconEl.setAttribute("aria-hidden", "true");
      iconEl.textContent = meta.icon;
      visual.appendChild(iconEl);
    }

    const bottom = document.createElement("div");
    bottom.className = "mdb-visual-bottom";
    const opPill = document.createElement("span");
    opPill.className = "mdb-op-pill";
    opPill.textContent = item.operator_type || "";
    const groupPill = document.createElement("span");
    groupPill.className = "mdb-op-pill";
    groupPill.textContent = item.area_group || "";
    bottom.append(opPill, groupPill);
    visual.appendChild(bottom);

    const body = document.createElement("div");
    body.className = "mdb-card-body";

    const title = document.createElement("h2");
    title.className = "mdb-card-title";
    title.textContent = item.name;
    const kana = document.createElement("p");
    kana.className = "mdb-card-kana";
    kana.textContent = item.kana || "";

    const metaRow = document.createElement("div");
    metaRow.className = "mdb-card-meta-row";
    const scalePill = document.createElement("span");
    scalePill.className = "mdb-meta-pill";
    scalePill.textContent = `${item.scale_level || "-"}・${item.stay_duration || "-"}`;
    const feePill = document.createElement("span");
    feePill.className = "mdb-meta-pill fee";
    feePill.textContent = `料金目安：${item.fee_band || "確認中"}`;
    const resPill = document.createElement("span");
    const isReserveReq = Boolean(item.reservation_type && item.reservation_type !== "通常予約不要");
    resPill.className = "mdb-meta-pill" + (isReserveReq ? " reserve-req" : "");
    resPill.textContent = item.reservation_type || "確認中";
    metaRow.append(scalePill, feePill, resPill);

    const summary = document.createElement("p");
    summary.className = "mdb-card-summary";
    summary.textContent = item.short_summary || "";

    const station = document.createElement("p");
    station.className = "mdb-card-station";
    station.textContent = `最寄り：${item.station_access || "確認中"}`;

    const tags = document.createElement("div");
    tags.className = "mdb-card-tags";
    for (const b of (item.fee_badges || []).slice(0, 2)) tags.appendChild(createTagSpan(b, "benefit"));
    for (const t of (item.style_tags || []).slice(0, 2)) tags.appendChild(createTagSpan(t, ""));
    for (const s of (item.subjects || []).slice(0, 2)) tags.appendChild(createTagSpan(s, "subject"));

    const footer = document.createElement("div");
    footer.className = "mdb-card-footer";
    const statusBadge = document.createElement("span");
    statusBadge.className = `mdb-status-badge ${statusClass(item.status)}`;
    statusBadge.textContent = item.status || "一次確認待ち";
    const detailBtn = document.createElement("button");
    detailBtn.type = "button";
    detailBtn.className = "mdb-detail-btn";
    detailBtn.dataset.openId = item.id;
    detailBtn.textContent = "詳しく見る";
    footer.append(statusBadge, detailBtn);

    body.append(title, kana, metaRow, summary, station, tags, footer);
    article.append(visual, body);
    return article;
  }

  function renderCards() {
    const filtered = sortItems(state.allItems.filter(matchesFilters));
    els.matchedCount.textContent = String(filtered.length);
    renderActiveChips();

    els.cardsGrid.textContent = "";
    if (filtered.length === 0) {
      els.emptyState.hidden = false;
      return;
    }

    els.emptyState.hidden = true;
    const frag = document.createDocumentFragment();
    for (const item of filtered) {
      frag.appendChild(buildCard(item));
    }
    els.cardsGrid.appendChild(frag);
  }

  function appendDlRow(dl, label, valueNodeOrText) {
    const dt = document.createElement("dt");
    dt.textContent = label;
    const dd = document.createElement("dd");
    if (typeof valueNodeOrText === "string") {
      dd.textContent = valueNodeOrText;
    } else if (valueNodeOrText instanceof Node) {
      dd.appendChild(valueNodeOrText);
    }
    dl.append(dt, dd);
  }

  function createModalSection(headingText) {
    const sec = document.createElement("div");
    sec.className = "mdb-modal-section";
    const h3 = document.createElement("h3");
    h3.textContent = headingText;
    sec.appendChild(h3);
    return sec;
  }

  async function openDetailModal(id, pushHash = true, triggerEl = null) {
    const detail = await loadDetailData(id);
    if (!detail) return;
    state.currentDetailId = id;
    if (triggerEl) state.lastTriggerEl = triggerEl;
    if (pushHash) {
      history.replaceState(null, "", `#item/${encodeURIComponent(id)}`);
    }

    const meta = CATEGORY_META[detail.basic.category] || { color: "#172b4d", icon: "📍", short: detail.basic.category };

    els.modalTopBadges.textContent = "";
    const bCat = document.createElement("span");
    bCat.className = "mdb-cat-pill";
    bCat.style.backgroundColor = meta.color;
    bCat.textContent = detail.basic.category;
    const bArea = document.createElement("span");
    bArea.className = "mdb-area-pill";
    bArea.textContent = `${detail.basic.area.municipality}（${detail.basic.area.area_group}）`;
    const bOp = document.createElement("span");
    bOp.className = "mdb-op-pill";
    bOp.textContent = detail.basic.operator_type;
    els.modalTopBadges.append(bCat, bArea, bOp);

    els.modalTitle.textContent = detail.basic.name;
    els.modalKana.textContent = detail.basic.kana || "";
    els.copyLinkBtn.textContent = "この施設のリンクをコピー";

    els.modalBody.textContent = "";

    // Photo section (only if valid self-taken/permitted WebP exists)
    if (detail.photos && detail.photos.main && detail.photos.main.src && isSafePhotoPath(detail.photos.main.src)) {
      const photoSec = createModalSection("施設写真");
      photoSec.classList.add("mdb-modal-photo-box");
      const img = document.createElement("img");
      img.src = detail.photos.main.src;
      img.alt = detail.photos.main.alt || detail.basic.name;
      photoSec.appendChild(img);
      if (detail.photos.main.caption) {
        const cap = document.createElement("p");
        cap.style.margin = "8px 0 0";
        cap.style.fontSize = "0.86rem";
        cap.style.color = "#4c596d";
        cap.textContent = detail.photos.main.caption;
        photoSec.appendChild(cap);
      }
      els.modalBody.appendChild(photoSec);
    }

    // Features section
    const featSec = createModalSection("特色・見どころ");
    const featP = document.createElement("p");
    featP.style.margin = "0 0 8px";
    featP.textContent = detail.features.highlights_summary || "";
    featSec.appendChild(featP);
    if (detail.features.category_memo) {
      const memoP = document.createElement("p");
      memoP.style.margin = "0";
      memoP.style.fontSize = "0.9rem";
      memoP.style.color = "#334155";
      memoP.textContent = `補足メモ：${detail.features.category_memo}`;
      featSec.appendChild(memoP);
    }
    els.modalBody.appendChild(featSec);

    // Scale / Access / Reservation
    const accessSec = createModalSection("規模・アクセス・予約");
    const accessDl = document.createElement("dl");
    accessDl.className = "mdb-info-dl";
    appendDlRow(
      accessDl,
      "エリア・運営区分",
      `${detail.basic.area.prefecture} ${detail.basic.area.municipality}（${detail.basic.area.area_group}）／ ${detail.basic.operator_type}`
    );
    appendDlRow(
      accessDl,
      "規模・見学目安",
      `${detail.scale.scale_level || "-"} ／ ${detail.scale.stay_duration || "-"}`
    );
    appendDlRow(accessDl, "予約区分", detail.access.reservation_type || "確認中");
    appendDlRow(accessDl, "最寄り駅・交通", detail.access.station_access || "確認中");
    accessSec.appendChild(accessDl);

    const linksDiv = document.createElement("div");
    linksDiv.className = "mdb-modal-action-links";
    if (detail.access.official_url && isSafeHttpUrl(detail.access.official_url)) {
      const officialA = document.createElement("a");
      officialA.className = "mdb-primary-btn";
      officialA.href = detail.access.official_url;
      officialA.target = "_blank";
      officialA.rel = "noopener noreferrer";
      officialA.textContent = "公式サイトを開く ↗";
      linksDiv.appendChild(officialA);
    } else {
      const searchA = document.createElement("a");
      searchA.className = "mdb-secondary-btn";
      searchA.href = `https://www.google.com/search?q=${encodeURIComponent(detail.basic.name + " 公式")}`;
      searchA.target = "_blank";
      searchA.rel = "noopener noreferrer";
      searchA.textContent = "公式サイトを検索する ↗";
      linksDiv.appendChild(searchA);
    }

    if (
      detail.fees &&
      detail.fees.url &&
      isSafeHttpUrl(detail.fees.url) &&
      detail.fees.url !== detail.access.official_url
    ) {
      const feeA = document.createElement("a");
      feeA.className = "mdb-secondary-btn";
      feeA.href = detail.fees.url;
      feeA.target = "_blank";
      feeA.rel = "noopener noreferrer";
      feeA.textContent = "料金・利用案内ページ ↗";
      linksDiv.appendChild(feeA);
    }

    if (detail.access.map_search_url && isSafeHttpUrl(detail.access.map_search_url)) {
      const mapA = document.createElement("a");
      mapA.className = "mdb-secondary-btn";
      mapA.href = detail.access.map_search_url;
      mapA.target = "_blank";
      mapA.rel = "noopener noreferrer";
      mapA.textContent = "Googleマップで場所を見る ↗";
      linksDiv.appendChild(mapA);
    }
    accessSec.appendChild(linksDiv);
    els.modalBody.appendChild(accessSec);

    // Fees section
    const feeSec = createModalSection("入館料・世代別料金・各種割引");
    const feeDl = document.createElement("dl");
    feeDl.className = "mdb-info-dl";
    appendDlRow(feeDl, "料金帯タグ", detail.fees.fee_band || "確認中");
    appendDlRow(feeDl, "一般（常設展）", detail.fees.generation.adult || "公式サイトにて確認中");
    appendDlRow(feeDl, "子ども・学生", detail.fees.generation.child_student || "公式サイトにて確認中");
    appendDlRow(feeDl, "シニア料金", detail.fees.generation.senior || "公式サイトにて確認中");
    appendDlRow(feeDl, "無料デー・割引", detail.fees.discounts_memo || "公式サイトにて確認中");
    feeSec.appendChild(feeDl);

    if ((detail.fees.badges || []).length > 0) {
      const badgeWrap = document.createElement("div");
      badgeWrap.className = "mdb-card-tags";
      badgeWrap.style.marginTop = "10px";
      badgeWrap.style.marginBottom = "0";
      for (const b of detail.fees.badges) {
        badgeWrap.appendChild(createTagSpan(b, "benefit"));
      }
      feeSec.appendChild(badgeWrap);
    }

    const noteBox = document.createElement("div");
    noteBox.className = "mdb-notice-box";
    noteBox.textContent = detail.fees.common_note || COMMON_FEE_NOTE;
    feeSec.appendChild(noteBox);
    els.modalBody.appendChild(feeSec);

    // Education / Scenes / Photo rules / Status section
    const eduSec = createModalSection("学びの視点・利用シーン・撮影ルール・確認状況");
    const eduDl = document.createElement("dl");
    eduDl.className = "mdb-info-dl";

    const subjWrap = document.createElement("div");
    subjWrap.className = "mdb-card-tags";
    subjWrap.style.margin = "0";
    if ((detail.education.subjects || []).length > 0) {
      for (const s of detail.education.subjects) subjWrap.appendChild(createTagSpan(s, "subject"));
    } else {
      subjWrap.appendChild(createTagSpan("登録準備中", ""));
    }
    appendDlRow(eduDl, "関連教科・学び", subjWrap);

    const sceneWrap = document.createElement("div");
    sceneWrap.className = "mdb-card-tags";
    sceneWrap.style.margin = "0";
    const allScenes = [...(detail.general_tags.companion || []), ...(detail.general_tags.style || [])];
    if (allScenes.length > 0) {
      for (const t of allScenes) sceneWrap.appendChild(createTagSpan(t, ""));
    } else {
      sceneWrap.appendChild(createTagSpan("登録準備中", ""));
    }
    appendDlRow(eduDl, "利用シーン", sceneWrap);

    appendDlRow(
      eduDl,
      "撮影ルール",
      `${detail.photo_rules.policy || "確認中"} ／ ${detail.photo_rules.memo || "公式サイトをご確認ください。"}`
    );

    const statusWrap = document.createElement("span");
    const stBadge = document.createElement("span");
    stBadge.className = `mdb-status-badge ${statusClass(detail.management.status)}`;
    stBadge.textContent = detail.management.status || "一次確認待ち";
    statusWrap.appendChild(stBadge);
    if (detail.management.last_verified) {
      const dtTxt = document.createTextNode(`（最終確認日：${detail.management.last_verified}）`);
      statusWrap.appendChild(dtTxt);
    }
    appendDlRow(eduDl, "情報ステータス", statusWrap);

    const validSources = (detail.management.source_urls || []).filter(isSafeHttpUrl);
    if (validSources.length > 0) {
      const ul = document.createElement("ul");
      ul.className = "mdb-source-list";
      for (const srcUrl of validSources) {
        const li = document.createElement("li");
        const a = document.createElement("a");
        a.href = srcUrl;
        a.target = "_blank";
        a.rel = "noopener noreferrer";
        a.textContent = srcUrl;
        li.appendChild(a);
        ul.appendChild(li);
      }
      appendDlRow(eduDl, "一次出典URL", ul);
    }

    eduSec.appendChild(eduDl);
    els.modalBody.appendChild(eduSec);

    els.detailModal.hidden = false;
    document.body.style.overflow = "hidden";
    els.closeModalBtn.focus();
  }

  function closeDetailModal() {
    els.detailModal.hidden = true;
    document.body.style.overflow = "";
    state.currentDetailId = null;
    if (window.location.hash.startsWith("#item/")) {
      history.replaceState(null, "", window.location.pathname + window.location.search);
    }
    if (state.lastTriggerEl && typeof state.lastTriggerEl.focus === "function") {
      state.lastTriggerEl.focus();
      state.lastTriggerEl = null;
    }
  }

  function resetAllFilters() {
    state.keyword = "";
    state.category = "all";
    state.areaGroup = "all";
    state.municipality = "";
    state.sortBy = "no";
    els.searchInput.value = "";
    els.clearSearchBtn.hidden = true;
    els.sortSelect.value = "no";
    for (const set of Object.values(state.checks)) {
      set.clear();
    }
    document.querySelectorAll('.mdb-search-panel input[type="checkbox"]').forEach((cb) => {
      cb.checked = false;
    });
    els.areaGroupButtons.querySelectorAll(".mdb-seg-btn").forEach((btn) => {
      const active = btn.dataset.area === "all";
      btn.classList.toggle("active", active);
      btn.setAttribute("aria-pressed", active ? "true" : "false");
    });
    renderCategoryButtons();
    populateMunicipalities();
    renderCards();
  }

  function bindEvents() {
    els.searchInput.addEventListener("input", () => {
      state.keyword = els.searchInput.value.trim();
      els.clearSearchBtn.hidden = !state.keyword;
      renderCards();
    });

    els.clearSearchBtn.addEventListener("click", () => {
      els.searchInput.value = "";
      state.keyword = "";
      els.clearSearchBtn.hidden = true;
      renderCards();
      els.searchInput.focus();
    });

    document.querySelectorAll(".mdb-quick-chip").forEach((btn) => {
      btn.addEventListener("click", () => {
        const kw = btn.dataset.keyword || "";
        els.searchInput.value = kw;
        state.keyword = kw;
        els.clearSearchBtn.hidden = !kw;
        renderCards();
      });
    });

    els.categoryButtons.addEventListener("click", (e) => {
      const btn = e.target.closest(".mdb-cat-btn");
      if (!btn) return;
      state.category = btn.dataset.category || "all";
      renderCategoryButtons();
      renderCards();
    });

    els.areaGroupButtons.addEventListener("click", (e) => {
      const btn = e.target.closest(".mdb-seg-btn");
      if (!btn) return;
      state.areaGroup = btn.dataset.area || "all";
      els.areaGroupButtons.querySelectorAll(".mdb-seg-btn").forEach((b) => {
        const active = b === btn;
        b.classList.toggle("active", active);
        b.setAttribute("aria-pressed", active ? "true" : "false");
      });
      populateMunicipalities();
      renderCards();
    });

    els.municipalitySelect.addEventListener("change", () => {
      state.municipality = els.municipalitySelect.value;
      renderCards();
    });

    document.querySelectorAll('.mdb-search-panel input[type="checkbox"]').forEach((cb) => {
      cb.addEventListener("change", () => {
        const type = cb.dataset.type;
        const val = cb.value;
        if (!state.checks[type]) return;
        if (cb.checked) state.checks[type].add(val);
        else state.checks[type].delete(val);
        renderCards();
      });
    });

    els.sortSelect.addEventListener("change", () => {
      state.sortBy = els.sortSelect.value;
      renderCards();
    });

    els.resetAllBtn.addEventListener("click", resetAllFilters);
    els.emptyResetBtn.addEventListener("click", resetAllFilters);

    els.activeChips.addEventListener("click", (e) => {
      const btn = e.target.closest("button[data-remove]");
      if (!btn) return;
      const action = btn.dataset.remove;
      if (action === "keyword") {
        state.keyword = "";
        els.searchInput.value = "";
        els.clearSearchBtn.hidden = true;
      } else if (action === "category") {
        state.category = "all";
        renderCategoryButtons();
      } else if (action === "areaGroup") {
        state.areaGroup = "all";
        els.areaGroupButtons.querySelectorAll(".mdb-seg-btn").forEach((b) => {
          const active = b.dataset.area === "all";
          b.classList.toggle("active", active);
          b.setAttribute("aria-pressed", active ? "true" : "false");
        });
        populateMunicipalities();
      } else if (action === "municipality") {
        state.municipality = "";
        els.municipalitySelect.value = "";
      } else if (action.startsWith("check:")) {
        const [, type, ...rest] = action.split(":");
        const val = rest.join(":");
        if (state.checks[type]) {
          state.checks[type].delete(val);
          document
            .querySelectorAll(`.mdb-search-panel input[type="checkbox"][data-type="${type}"]`)
            .forEach((cb) => {
              if (cb.value === val) cb.checked = false;
            });
        }
      }
      renderCards();
    });

    els.cardsGrid.addEventListener("click", (e) => {
      const btn = e.target.closest("button[data-open-id]");
      if (!btn) return;
      openDetailModal(btn.dataset.openId, true, btn);
    });

    els.closeModalBtn.addEventListener("click", closeDetailModal);
    els.closeModalFooterBtn.addEventListener("click", closeDetailModal);
    els.detailModal.addEventListener("click", (e) => {
      if (e.target === els.detailModal) closeDetailModal();
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && !els.detailModal.hidden) {
        closeDetailModal();
      }
    });

    window.addEventListener("hashchange", () => {
      if (window.location.hash.startsWith("#item/")) {
        const id = decodeURIComponent(window.location.hash.slice("#item/".length));
        if (state.allItems.some((it) => it.id === id)) {
          openDetailModal(id, false, null);
        }
      } else if (!els.detailModal.hidden) {
        closeDetailModal();
      }
    });

    els.copyLinkBtn.addEventListener("click", async () => {
      const url = window.location.href;
      try {
        await navigator.clipboard.writeText(url);
        els.copyLinkBtn.textContent = "リンクをコピーしました";
        setTimeout(() => {
          els.copyLinkBtn.textContent = "この施設のリンクをコピー";
        }, 1800);
      } catch (_err) {
        window.prompt("以下のURLをコピーしてください：", url);
      }
    });
  }

  function updateHeaderSummary(listData) {
    const summary = listData.verification_summary;
    if (!els.headerVerifiedBadge) return;
    if (!summary) {
      els.headerVerifiedBadge.textContent = "東京都100施設収録";
      return;
    }
    const verified = (summary.open_count || 0) + (summary.renovation_count || 0);
    els.headerVerifiedBadge.textContent =
      `一次確認済 ${verified}件（公開中 ${summary.open_count || 0}・休館/改修 ${summary.renovation_count || 0}・確認待ち ${summary.pending_count || 0}）`;
  }

  async function init() {
    bindEvents();
    try {
      const listData = await loadListData();
      state.allItems = listData.items || [];
      state.updatedAt = listData.updated_at || "-";
      state.verificationSummary = listData.verification_summary || null;
      els.headerTotalCount.textContent = String(state.allItems.length);
      els.totalCount.textContent = String(state.allItems.length);
      els.updatedAt.textContent = state.updatedAt;
      updateHeaderSummary(listData);
      renderCategoryButtons();
      populateMunicipalities();
      renderCards();

      if (window.location.hash.startsWith("#item/")) {
        const id = decodeURIComponent(window.location.hash.slice("#item/".length));
        if (state.allItems.some((it) => it.id === id)) {
          openDetailModal(id, false, null);
        }
      }
    } catch (err) {
      els.cardsGrid.textContent = "";
      const box = document.createElement("div");
      box.className = "mdb-empty-state";
      const p = document.createElement("p");
      p.className = "mdb-empty-title";
      p.textContent = (err && err.message) ? err.message : "データの読み込みに失敗しました。";
      box.appendChild(p);
      els.cardsGrid.appendChild(box);
    }
  }

  init();
})();
