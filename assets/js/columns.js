/**
 * Ban.Tai Education Design - Columns & Interactive Utilities
 *
 * [コラムGA4計測仕様]
 * - column_view: モーダル表示開始時に送信
 * - column_engagement: 閲覧終了時に送信（二重送信防止）
 *   - 5秒未満: 誤操作として送信しない
 *   - 5秒以上15秒未満: is_engaged: false
 *   - 15秒以上: is_engaged: true (一定時間閲覧)
 * - column_next_action: 記事内リンククリック時に送信
 */
(function() {
  'use strict';

  let allColumns = [];
  let currentCategory = 'all';
  let currentPage = 1;
  const ITEMS_PER_PAGE = 15;

  // --- GA4 Column Measurement State ---
  let activeColumn = null;
  let columnStartTime = null;
  let columnEngagementSent = false;
  let returnFocus = null;

  function isTrackingDisabled() {
    if (typeof window === 'undefined') return true;
    if (window['ga-disable-G-KPGJ0R2KXR']) return true;
    const isLocal = window.location.hostname === 'localhost' ||
                    window.location.hostname === '127.0.0.1' ||
                    window.location.protocol === 'file:';
    let isExcluded = false;
    try {
      isExcluded = localStorage.getItem('bantai_admin') === 'true';
    } catch (e) {}
    return isLocal || isExcluded;
  }

  function sanitizeUrl(rawUrl) {
    if (!rawUrl) return '';
    const trimmed = rawUrl.trim();
    if (trimmed.startsWith('mailto:')) return 'mailto:[redacted]';
    if (trimmed.startsWith('tel:')) return 'tel:[redacted]';
    try {
      const parsed = new URL(trimmed, window.location.href);
      return parsed.origin + parsed.pathname;
    } catch (e) {
      return trimmed.split('?')[0].split('#')[0];
    }
  }

  function sendColumnGA4(eventName, params = {}) {
    if (isTrackingDisabled()) return;
    if (typeof window.gtag === 'function') {
      window.gtag('event', eventName, params);
    }
  }

  function endColumnEngagement() {
    if (!activeColumn || columnEngagementSent || !columnStartTime) return;
    const durationSeconds = Math.round((Date.now() - columnStartTime) / 1000);
    columnEngagementSent = true;

    // 5秒未満：誤操作としてcolumn_engagementを送信しない
    if (durationSeconds < 5) {
      return;
    }

    // 5秒以上15秒未満：is_engaged: false
    // 15秒以上：is_engaged: true (一定時間閲覧)
    const isEngaged = durationSeconds >= 15;
    sendColumnGA4('column_engagement', {
      column_id: activeColumn.id,
      column_title: activeColumn.title,
      column_category: activeColumn.category || '',
      read_time_sec: durationSeconds,
      duration_seconds: durationSeconds,
      is_engaged: isEngaged,
      engagement_type: isEngaged ? 'engaged_view' : 'short_view'
    });
  }

  // ページ離脱時の安全な計測終了
  window.addEventListener('beforeunload', endColumnEngagement);
  window.addEventListener('pagehide', endColumnEngagement);

  function getCategoryTagClass(slug) {
    switch (slug) {
      case 'ict': return 'badge-ict';
      case 'ai': return 'badge-ai';
      case 'trends': return 'badge-trends';
      case 'practice': return 'badge-practice';
      case 'history': return 'badge-history';
      case 'thoughts': return 'badge-thoughts';
      default: return 'badge-default';
    }
  }

  function escapeHtml(str) {
    if (!str) return '';
    return str
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#039;');
  }

  function renderInlineFormatting(text) {
    if (!text) return '';
    let escaped = escapeHtml(text);
    // Parse markdown links [label](url) -> <a href="url" target="_blank" rel="noopener noreferrer" class="column-inline-link">label</a>
    escaped = escaped.replace(/\[([^\]]+)\]\((https?:\/\/[^\s\)]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer" class="column-inline-link">$1</a>');
    return escaped;
  }

  // Load column data from /data/columns.json
  async function fetchColumns() {
    try {
      const response = await fetch('/data/columns.json?v=20270103-entry');
      if (!response.ok) throw new Error('Failed to fetch columns data');
      allColumns = await response.json();
      initTopNewsTicker();
      initHomeColumns();
      initHomeCarousel();
      initColumnsPage();
      checkUrlQuery();
    } catch (err) {
      console.warn('Columns data loading error:', err);
    }
  }

  // Dynamic Auto-Rotating Top News Ticker
  let topTickerTimer = null;
  let topTickerIndex = 0;

  function initTopNewsTicker() {
    const card = document.querySelector('.top-news-card');
    if (!card || !allColumns || allColumns.length === 0) return;

    const tickerArticles = allColumns.slice(0, 5);
    if (tickerArticles.length === 0) return;

    const linkEl = card.querySelector('.top-news-title-link');
    if (!linkEl) return;

    function renderTickerItem(index) {
      const article = tickerArticles[index];
      if (!article) return;

      linkEl.style.transition = 'opacity 0.3s ease, transform 0.3s ease';
      linkEl.style.opacity = '0';
      linkEl.style.transform = 'translateY(-4px)';

      setTimeout(() => {
        linkEl.href = article.url || `/columns/?article=${article.id}`;
        linkEl.setAttribute('onclick', `if(window.openColumnModal){event.preventDefault();window.openColumnModal('${article.id}');}`);

        const dateEl = linkEl.querySelector('.top-news-date');
        const titleEl = linkEl.querySelector('.top-news-title');

        if (dateEl) dateEl.textContent = article.date;
        if (titleEl) titleEl.textContent = article.title;

        linkEl.style.opacity = '1';
        linkEl.style.transform = 'translateY(0)';
      }, 300);
    }

    renderTickerItem(0);

    if (tickerArticles.length > 1) {
      if (topTickerTimer) clearInterval(topTickerTimer);

      function startTimer() {
        topTickerTimer = setInterval(() => {
          topTickerIndex = (topTickerIndex + 1) % tickerArticles.length;
          renderTickerItem(topTickerIndex);
        }, 5500);
      }

      startTimer();

      card.addEventListener('mouseenter', () => {
        if (topTickerTimer) clearInterval(topTickerTimer);
      });
      card.addEventListener('mouseleave', () => {
        startTimer();
      });
    }
  }

  // Render top 3 columns on Home Page
  function initHomeColumns() {
    const container = document.getElementById('home-columns-grid');
    if (!container) return;

    const topColumns = allColumns.slice(0, 3);
    if (container.classList.contains('front-stories')) {
      container.innerHTML = topColumns.map(item => {
        const url = item.url || '/columns/?article=' + encodeURIComponent(item.id);
        return `<a href="${escapeHtml(url)}">
          <img loading="lazy" decoding="async" src="${escapeHtml(item.thumbnail)}" alt="">
          <span><time datetime="${escapeHtml(item.date.replace(/\./g, '-'))}">${escapeHtml(item.date)}</time>
          <strong>${escapeHtml(item.title)}</strong></span></a>`;
      }).join('');
      return;
    }
    container.innerHTML = topColumns.map((column, idx) => renderColumnCard(column, idx)).join('');
  }

  // トップページ：全コラムのカードを3〜4枚ずつ並べ、数秒ごとに1枚ずつ横へ送る
  const CAROUSEL_INTERVAL_MS = 4000; // 1枚送るまでの時間
  const CAROUSEL_MAX_VISIBLE = 4;    // 1画面に並ぶ最大枚数（column-carousel.css の --cards と合わせる）

  function initHomeCarousel() {
    const root = document.getElementById('home-column-carousel');
    if (!root || allColumns.length === 0) return;

    const items = allColumns;
    const cardHtml = (item, i, isClone) => {
      const html = renderColumnCard(item, i);
      return isClone ? html.replace('<article ', '<article aria-hidden="true" data-clone="true" ') : html;
    };

    // 最後まで行ったら先頭へ自然につながるよう、1画面分の先頭カードの複製を末尾に置く
    root.innerHTML = `
      <button type="button" class="column-carousel-btn is-prev" aria-label="前のコラム">&#8249;</button>
      <div class="column-carousel-viewport">
        <div class="column-carousel-track">
          ${items.map((item, i) => cardHtml(item, i, false)).join('')}
          ${items.slice(0, CAROUSEL_MAX_VISIBLE).map((item, i) => cardHtml(item, i, true)).join('')}
        </div>
      </div>
      <button type="button" class="column-carousel-btn is-next" aria-label="次のコラム">&#8250;</button>
    `;
    root.querySelectorAll('[data-clone] , [data-clone] *').forEach(el => { if (el.tabIndex >= 0) el.tabIndex = -1; });

    const track = root.querySelector('.column-carousel-track');
    let index = 0;
    let timer = null;
    let paused = false;

    function step() {
      const card = track.querySelector('.column-card');
      if (!card) return 0;
      const gap = parseFloat(getComputedStyle(track).columnGap) || 0;
      return card.getBoundingClientRect().width + gap;
    }

    function moveTo(next, animate = true) {
      index = next;
      // 瞬時に戻すときは、CSS 側の !important 指定より優先させる
      if (animate) track.style.removeProperty('transition');
      else track.style.setProperty('transition', 'none', 'important');
      track.style.transform = `translateX(-${index * step()}px)`;
    }

    // 複製側（末尾）まで進んでいたら、次に動かす直前に見た目を変えず本物の位置へ戻す。
    // 移動完了の合図（transitionend）には頼らない。アニメーション効果オフの環境では合図が出ず、
    // 先頭に戻れないまま空白へ進み続けていたため。
    function next() {
      if (index >= items.length) {
        moveTo(index - items.length, false);
        void track.offsetWidth;
      }
      moveTo(index + 1);
    }
    function prev() {
      if (index === 0) {
        moveTo(items.length, false);
        void track.offsetWidth;
      }
      moveTo(index - 1);
    }

    function restart() {
      clearInterval(timer);
      timer = null;
      const modalOpen = document.querySelector('#column-modal.is-open');
      // 「アニメーションを減らす」設定でも自動送りは続け、動きだけを瞬時の切り替えにする（CSS 側で対応）
      if (paused || document.hidden || modalOpen || items.length < 2) return;
      timer = setInterval(next, CAROUSEL_INTERVAL_MS);
    }

    root.querySelector('.is-next').addEventListener('click', () => { next(); restart(); });
    root.querySelector('.is-prev').addEventListener('click', () => { prev(); restart(); });

    // キーボードで操作している間だけ止める。
    // マウスを乗せただけ、矢印をクリックしただけでは止めない（止まったままに見えるため）
    root.addEventListener('focusin', (e) => {
      if (e.target.matches(':focus-visible')) { paused = true; restart(); }
    });
    root.addEventListener('focusout', (e) => {
      if (!root.contains(e.relatedTarget)) { paused = false; restart(); }
    });
    document.addEventListener('visibilitychange', restart);
    window.addEventListener('resize', () => moveTo(index, false));

    // カードを開いている間は止め、閉じたら再開する
    root.addEventListener('click', (e) => { if (e.target.closest('.column-card')) { clearInterval(timer); timer = null; } });
    const originalClose = window.closeColumnModal;
    if (typeof originalClose === 'function') {
      window.closeColumnModal = function() {
        originalClose.apply(this, arguments);
        restart();
      };
    }

    // スマートフォンの左右スワイプ
    let touchX = null;
    root.addEventListener('touchstart', (e) => { touchX = e.touches[0].clientX; }, { passive: true });
    root.addEventListener('touchend', (e) => {
      if (touchX === null) return;
      const dx = e.changedTouches[0].clientX - touchX;
      touchX = null;
      if (Math.abs(dx) > 40) { dx < 0 ? next() : prev(); restart(); }
    });

    moveTo(0, false);
    restart();
  }

  // Render Column List Page
  const normalizeQuery = value => value.normalize('NFKC').toLowerCase().replace(/\s+/g, '');
  let bodyIndex;
  let indexPending = false;
  let searchWords = [];
  function setupColumnSearch() {
    const input = document.getElementById('column-query');
    if (!input) return;
    input.closest('.list-search').hidden = false;
    function search() {
      searchWords = input.value.trim().split(/\s+/).filter(Boolean).map(normalizeQuery);
      currentPage = 1;
      if (searchWords.length && !bodyIndex && !indexPending) {
        indexPending = true;
        fetch('/data/column-text.json')
          .then(response => {
            if (!response.ok) throw new Error('本文検索用データを取得できません');
            return response.json();
          })
          .then(data => { bodyIndex = data; })
          .catch(err => console.warn(err))
          .finally(() => {
            indexPending = false;
            if (searchWords.length) renderFilteredColumns();
          });
      }
      renderFilteredColumns();
    }
    input.addEventListener('input', search);
    document.getElementById('column-clear').addEventListener('click', () => {
      input.value = '';
      search();
      input.focus();
    });
  }

  function initColumnsPage() {
    const container = document.getElementById('columns-grid');
    if (!container) return;

    setupColumnSearch();
    renderFilteredColumns();
    setupCategoryTabs();
    renderColumnsArchive();
  }

  // すべての記事の一覧（検索エンジンと読者が全記事へたどれるように、ページ分けせずに出す）
  function renderColumnsArchive() {
    const list = document.getElementById('columns-archive-list');
    const count = document.getElementById('columns-archive-count');
    if (!list) return;
    if (count) count.textContent = String(allColumns.length);
    list.innerHTML = allColumns.map(item => {
      const href = item.url || ('/columns/?article=' + item.id);
      const click = item.url ? '' : ` onclick="event.preventDefault();window.openColumnModal('${item.id}');"`;
      return `<li><time datetime="${item.date.replace(/\./g, '-')}">${item.date}</time><a href="${href}"${click}>${escapeHtml(item.title)}</a></li>`;
    }).join('');
  }

  function renderFilteredColumns() {
    const container = document.getElementById('columns-grid');
    if (!container) return;

    const filtered = allColumns.filter(item => {
      if (currentCategory !== 'all' && item.categorySlug !== currentCategory) return false;
      if (!searchWords.length) return true;
      const text = normalizeQuery([item.title, item.excerpt, item.category, ...(item.tags || []),
        bodyIndex?.[item.id] || item.content || ''].join(' '));
      return searchWords.every(word => text.includes(word));
    });
    const status = document.getElementById('column-count');
    if (status) {
      const incomplete = searchWords.length && allColumns.some(item => item.url && !bodyIndex?.[item.id]);
      const note = !incomplete ? '' : indexPending ? '（本文を検索中）' : '（一部の本文を検索できませんでした）';
      status.textContent = allColumns.length + '本中 ' + filtered.length + '本' + note;
    }

    if (filtered.length === 0) {
      container.innerHTML = indexPending && searchWords.length ? '' : '<div class="column-empty"><p>該当するコラムが見つかりませんでした。</p></div>';
      renderPagination(0, 0);
      return;
    }

    const totalItems = filtered.length;
    const totalPages = Math.ceil(totalItems / ITEMS_PER_PAGE) || 1;

    if (currentPage > totalPages) currentPage = totalPages;
    if (currentPage < 1) currentPage = 1;

    const startIndex = (currentPage - 1) * ITEMS_PER_PAGE;
    const pageItems = filtered.slice(startIndex, startIndex + ITEMS_PER_PAGE);

    container.innerHTML = pageItems.map((column, idx) => {
      const isFirstItem = (currentCategory === 'all' && currentPage === 1 && idx === 0);
      return renderColumnCard(column, isFirstItem ? 0 : -1);
    }).join('');

    renderPagination(totalItems, totalPages);
  }

  function renderPagination(totalItems, totalPages) {
    let paginationEl = document.getElementById('columns-pagination');
    const container = document.getElementById('columns-grid');

    if (!paginationEl && container) {
      paginationEl = document.createElement('div');
      paginationEl.id = 'columns-pagination';
      paginationEl.className = 'columns-pagination';
      paginationEl.setAttribute('aria-label', 'ページネーション');
      container.parentNode.insertBefore(paginationEl, container.nextSibling);
    }

    if (!paginationEl) return;

    if (totalPages <= 1) {
      paginationEl.innerHTML = '';
      return;
    }

    let html = '';

    // Prev Button
    const prevDisabled = currentPage === 1 ? 'disabled' : '';
    html += `<button type="button" class="pagination-btn nav-btn" data-page="${currentPage - 1}" ${prevDisabled}>&laquo; 前へ</button>`;

    // Page Number Buttons
    for (let p = 1; p <= totalPages; p++) {
      const activeClass = p === currentPage ? 'active' : '';
      html += `<button type="button" class="pagination-btn ${activeClass}" data-page="${p}">${p}</button>`;
    }

    // Next Button
    const nextDisabled = currentPage === totalPages ? 'disabled' : '';
    html += `<button type="button" class="pagination-btn nav-btn" data-page="${currentPage + 1}" ${nextDisabled}>次へ &raquo;</button>`;

    // Total Count & Page Info
    const startNum = (currentPage - 1) * ITEMS_PER_PAGE + 1;
    const endNum = Math.min(currentPage * ITEMS_PER_PAGE, totalItems);
    html += `<div class="pagination-info">全 ${totalItems} 件中 ${startNum}〜${endNum} 件目を表示（${currentPage} / ${totalPages} ページ）</div>`;

    paginationEl.innerHTML = html;

    // Attach Click Handlers
    const btns = paginationEl.querySelectorAll('.pagination-btn[data-page]');
    btns.forEach(btn => {
      btn.addEventListener('click', (e) => {
        const targetPage = parseInt(e.currentTarget.getAttribute('data-page'), 10);
        if (targetPage && targetPage !== currentPage && targetPage >= 1 && targetPage <= totalPages) {
          currentPage = targetPage;
          renderFilteredColumns();

          const filterTabs = document.getElementById('category-filter-tabs') || container;
          filterTabs.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
      });
    });
  }

  function renderColumnCard(item, index) {
    const tagClass = getCategoryTagClass(item.categorySlug || '');
    const isNew = (index === 0);
    const newBadgeHtml = isNew ? '<span class="column-badge-new">NEW 新着</span>' : '';

    return `
      <article class="column-card ${isNew ? 'is-new-card' : ''}" tabindex="0" data-column-id="${item.id}" onclick="window.openColumnModal('${item.id}')">
        <div class="column-card-media">
          <img class="column-card-media-bg" src="${item.thumbnail}" alt="" aria-hidden="true" loading="lazy">
          <img class="column-card-media-main" src="${item.thumbnail}" alt="${escapeHtml(item.title)}" loading="lazy">
        </div>
        <div class="column-card-body">
          <div class="column-card-labels">
            <span class="column-badge ${tagClass}">${escapeHtml(item.category)}</span>
            ${newBadgeHtml}
          </div>
          <div class="column-meta">
            <time datetime="${item.date.replace(/\./g, '-')}">${item.date}</time>
            <span class="column-read-time">${item.readTime || ''}</span>
          </div>
          <h3 class="column-title"><a class="column-card-link" href="${item.url || ('/columns/?article=' + item.id)}" onclick="event.stopPropagation();${item.url ? '' : `event.preventDefault();window.openColumnModal('${item.id}');`}">${escapeHtml(item.title)}</a></h3>
          <p class="column-excerpt">${escapeHtml(item.excerpt)}</p>
          <div class="column-card-footer">
            <span class="column-read-more">続きを読む <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M5 12h14M12 5l7 7-7 7"/></svg></span>
          </div>
        </div>
      </article>
    `;
  }

  function setupCategoryTabs() {
    const tabs = document.querySelectorAll('.category-filter-tabs .filter-tab');
    if (!tabs || tabs.length === 0) return;

    tabs.forEach(tab => {
      tab.addEventListener('click', (e) => {
        tabs.forEach(t => t.classList.remove('active'));
        e.currentTarget.classList.add('active');
        currentCategory = e.currentTarget.getAttribute('data-category') || 'all';
        currentPage = 1;
        renderFilteredColumns();
      });
    });
  }

  function formatColumnBody(content) {
    if (!content) return '';

    // Remove ** asterisks
    let cleaned = content.replace(/\*\*/g, '');

    // Split into lines
    const lines = cleaned.split('\n');
    const resultHtml = [];
    let i = 0;

    while (i < lines.length) {
      let line = lines[i].trim();

      if (!line) {
        i++;
        continue;
      }

      // Horizontal Rule
      if (line === '---') {
        resultHtml.push('<hr class="column-content-hr">');
        i++;
        continue;
      }

      // Headings
      if (line.startsWith('#')) {
        const headingText = line.replace(/^#+\s*/, '');
        const match = line.match(/^#+/);
        const level = match ? match[0].length : 1;

        if (level <= 2) {
          const isYearHeading = /^(19\d{2}|20\d{2}|前史)/.test(headingText.trim());
          const eraPill = isYearHeading ? '<span class="h2-era-pill">時代</span>' : '';
          resultHtml.push(`<h2 class="column-content-h2">${eraPill}${escapeHtml(headingText)}</h2>`);
        } else {
          let headingClass = 'column-content-heading';
          let icon = '📌';
          if (headingText.includes('ポイント') || headingText.includes('主な進化') || headingText.includes('改良')) {
            headingClass = 'column-content-heading-point';
            icon = '✨';
          } else if (headingText.includes('歴史的意味') || headingText.includes('この年の意味')) {
            headingClass = 'column-content-heading-meaning';
            icon = '🏛️';
          } else if (headingText.includes('問題') || headingText.includes('決戦')) {
            headingClass = 'column-content-heading-warning';
            icon = '⚠️';
          }
          resultHtml.push(`<h3 class="${headingClass}"><span class="heading-icon">${icon}</span> ${escapeHtml(headingText)}</h3>`);
        }
        i++;
        continue;
      }

      // Bullet List Block (* or -)
      if (line.startsWith('* ') || line.startsWith('- ')) {
        const listItems = [];
        while (i < lines.length && (lines[i].trim().startsWith('* ') || lines[i].trim().startsWith('- '))) {
          const itemText = lines[i].trim().replace(/^[*-\s]+/, '');
          listItems.push(itemText);
          i++;
        }

        if (listItems.length > 0) {
          let listHtml = '<ul class="column-feature-list">';
          listItems.forEach(item => {
            listHtml += `<li class="column-feature-item">${renderInlineFormatting(item)}</li>`;
          });
          listHtml += '</ul>';
          resultHtml.push(listHtml);
        }
        continue;
      }

      // Markdown Table Start
      if (line.startsWith('|')) {
        const tableLines = [];
        while (i < lines.length && lines[i].trim().startsWith('|')) {
          tableLines.push(lines[i].trim());
          i++;
        }

        if (tableLines.length > 0) {
          let tableHtml = '<div class="column-table-responsive"><table class="column-table">';
          let isHeader = true;

          tableLines.forEach(tline => {
            if (tline.includes('---')) return;

            const rawCells = tline.split('|');
            const cells = rawCells.slice(1, rawCells.length - 1).map(c => c.trim());
            if (isHeader) {
              tableHtml += '<thead><tr>' + cells.map(c => `<th>${escapeHtml(c)}</th>`).join('') + '</tr></thead><tbody>';
              isHeader = false;
            } else {
              tableHtml += '<tr>' + cells.map(c => `<td>${renderInlineFormatting(c)}</td>`).join('') + '</tr>';
            }
          });

          tableHtml += '</tbody></table></div>';
          resultHtml.push(tableHtml);
        }
        continue;
      }

      // Image HTML
      if (line.startsWith('<img') || line.startsWith('<figure')) {
        resultHtml.push(`<div class="column-content-image">${line}</div>`);
        i++;
        continue;
      }

      // Regular Paragraph: Ensure leading full-width space 　
      let text = line;
      if (!text.startsWith('　')) {
        text = '　' + text;
      }
      resultHtml.push(`<p class="column-paragraph">${renderInlineFormatting(text)}</p>`);
      i++;
    }

    return resultHtml.join('\n');
  }

  // Modal logic
  window.openColumnModal = function(id) {
    const item = allColumns.find(c => c.id === id);
    if (!item) return;

    // Prefer the canonical article, including for legacy entries with modal text.
    if (item.url) {
      window.location.href = item.url;
      return;
    }

    // 前の記事が閲覧中であれば、その閲覧エンゲージメントを記録
    if (activeColumn && activeColumn.id !== item.id) {
      endColumnEngagement();
    }

    // 新規記事閲覧セッションの開始
    activeColumn = item;
    columnStartTime = Date.now();
    columnEngagementSent = false;

    // column_view 送信
    sendColumnGA4('column_view', {
      column_id: item.id,
      column_title: item.title,
      column_category: item.category || ''
    });

    let modal = document.getElementById('column-modal');
    if (!modal) {
      modal = document.createElement('div');
      modal.id = 'column-modal';
      modal.className = 'column-modal-backdrop';
      document.body.appendChild(modal);
    }

    const tagClass = getCategoryTagClass(item.categorySlug || '');
    const tagsHtml = (item.tags || []).map(t => `<span class="column-modal-tag">#${escapeHtml(t)}</span>`).join(' ');

    modal.innerHTML = `
      <div class="column-modal-dialog" role="dialog" aria-modal="true" aria-labelledby="modal-title">
        <div class="bt-modal-tools">
          <button type="button" data-column-top>↑ 記事先頭</button>
          <button type="button" data-column-close onclick="window.closeColumnModal()">× 閉じる</button>
        </div>
        <div class="column-modal-content">
          <div class="column-modal-header">
            <div class="column-meta" style="margin-bottom:8px;">
              <span class="column-badge ${tagClass}">${escapeHtml(item.category)}</span>
              <time datetime="${item.date.replace(/\./g, '-')}">${item.date}</time>
              <span class="column-read-time">${item.readTime || ''}</span>
            </div>
            <h2 id="modal-title" class="column-modal-title">${escapeHtml(item.title)}</h2>
            <div class="column-modal-tags">${tagsHtml}</div>
          </div>
          <div class="column-modal-media">
            ${item.thumbnailZoom ? `<a href="${item.thumbnail}" target="_blank" rel="noopener noreferrer" aria-label="画像を拡大して確認（新しいタブ）">` : ''}
            <img src="${item.thumbnail}" alt="${escapeHtml(item.title)}">
            ${item.thumbnailZoom ? '</a>' : ''}
          </div>
          ${item.thumbnailZoom ? `<p><a href="${item.thumbnail}" target="_blank" rel="noopener noreferrer">画像を拡大して確認（新しいタブ）</a></p>` : ''}
          <div class="column-modal-body">
            <p class="column-modal-lead">${escapeHtml(item.excerpt)}</p>
            <hr class="column-modal-divider">
            <div class="column-modal-text">${formatColumnBody(item.content)}</div>
          </div>
          <div class="column-modal-footer">
            <button class="btn btn-secondary" onclick="window.closeColumnModal()">閉じる</button>
          </div>
        </div>
      </div>
    `;

    // 記事内リンクのクリックで column_next_action を計測
    const inlineLinks = modal.querySelectorAll('.column-modal-text a');
    inlineLinks.forEach(link => {
      link.addEventListener('click', () => {
        // 先にエンゲージメントを安全に記録
        endColumnEngagement();
        sendColumnGA4('column_next_action', {
          column_id: item.id,
          column_title: item.title,
          link_url: sanitizeUrl(link.getAttribute('href') || ''),
          action_type: 'inline_link_click'
        });
      });
    });

    returnFocus = document.activeElement;
    modal.classList.add('is-open');
    document.body.style.overflow = 'hidden';
    const dialog = modal.querySelector('.column-modal-dialog');
    dialog.scrollTop = 0;
    modal.querySelector('[data-column-top]').addEventListener('click', () => {
      dialog.scrollTo({top:0, behavior:matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth'});
    });
    modal.querySelector('[data-column-close]').focus({preventScroll:true});

    modal.onclick = function(e) {
      if (e.target === modal) {
        window.closeColumnModal();
      }
    };
  };

  window.closeColumnModal = function() {
    endColumnEngagement();
    activeColumn = null;
    columnStartTime = null;

    const modal = document.getElementById('column-modal');
    if (modal) {
      modal.classList.remove('is-open');
    }
    document.body.style.overflow = '';
    if (returnFocus?.isConnected) returnFocus.focus({preventScroll:true});
    returnFocus = null;
  };

  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && document.querySelector('#column-modal.is-open')) window.closeColumnModal();
  });

  function checkUrlQuery() {
    const params = new URLSearchParams(window.location.search);
    const articleId = params.get('article');
    if (articleId && allColumns.length > 0) {
      window.openColumnModal(articleId);
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', fetchColumns);
  } else {
    fetchColumns();
  }
})();
