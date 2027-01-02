/* Ban.Tai SPORTS 公式記録アーカイブ共通操作スクリプト */
(function () {
  'use strict';

  const root = document.querySelector('[data-records-app]');
  if (!root) return;

  const groupBtns = [...root.querySelectorAll('[data-filter-group]')];
  const discBtns = [...root.querySelectorAll('[data-filter-discipline]')];
  const searchInput = root.querySelector('[data-records-search]');
  const jpnCheckbox = root.querySelector('[data-filter-jpn]');
  const expandBtn = root.querySelector('[data-records-expand]');
  const collapseBtn = root.querySelector('[data-records-collapse]');
  const resetBtn = root.querySelector('[data-records-reset]');
  const statusEl = root.querySelector('[data-records-status]');
  const emptyEl = root.querySelector('[data-records-empty]');

  const groupBlocks = [...root.querySelectorAll('[data-group-block]')];
  const eventCards = [...root.querySelectorAll('[data-event-card]')];
  const divisions = [...root.querySelectorAll('[data-division]')];

  let activeGroup = 'all';
  let activeDisc = 'all';

  function normalize(str) {
    return (str || '')
      .normalize('NFKC')
      .toLowerCase()
      .replace(/[\u30a1-\u30f6]/g, ch => String.fromCharCode(ch.charCodeAt(0) - 0x60));
  }

  // Precompute normalized search strings once on load for instant filtering
  const cardMeta = eventCards.map(card => ({
    el: card,
    group: card.dataset.eventGroup || '',
    text: normalize(card.dataset.eventSearch || ''),
    podiums: [...card.querySelectorAll('[data-podium-disc]')],
    divs: [...card.querySelectorAll('[data-division]')].map(d => ({
      el: d,
      disc: d.dataset.discipline || '',
      rows: [...d.querySelectorAll('tbody tr')].map(tr => ({
        el: tr,
        jpn: tr.dataset.jpn === '1',
        text: normalize((tr.textContent || '') + ' ' + (tr.dataset.cc || '')),
      })),
      countBadge: d.querySelector('[data-div-match-count]'),
    })),
  }));

  function setPressed(buttons, keyAttr, value) {
    buttons.forEach(btn => {
      btn.setAttribute('aria-pressed', btn.getAttribute(keyAttr) === value ? 'true' : 'false');
    });
  }

  function applyFilters() {
    const query = normalize(searchInput ? searchInput.value : '').trim();
    const terms = query ? query.split(/\s+/).filter(Boolean) : [];
    const jpnOnly = Boolean(jpnCheckbox && jpnCheckbox.checked);
    const hasNarrowFilter = Boolean(terms.length || jpnOnly);

    let visibleEvents = 0;
    let visibleDivisions = 0;
    let visibleRows = 0;

    cardMeta.forEach(card => {
      const groupOk = activeGroup === 'all' || card.group === activeGroup;
      if (!groupOk) {
        card.el.hidden = true;
        return;
      }

      const eventTermsMatch = terms.length > 0 && terms.every(t => card.text.includes(t));
      let cardHasMatch = false;

      card.podiums.forEach(p => {
        const dOk = activeDisc === 'all' || p.dataset.podiumDisc === activeDisc;
        p.hidden = !dOk;
      });

      card.divs.forEach(div => {
        const discOk = activeDisc === 'all' || div.disc === activeDisc;
        if (!discOk) {
          div.el.hidden = true;
          return;
        }

        let divVisibleRows = 0;
        div.rows.forEach(row => {
          const jpnOk = !jpnOnly || row.jpn;
          const textOk = !terms.length || eventTermsMatch || terms.every(t => row.text.includes(t) || card.text.includes(t));
          const show = jpnOk && textOk;
          row.el.hidden = !show;
          if (show) divVisibleRows++;
        });

        const showDiv = divVisibleRows > 0;
        div.el.hidden = !showDiv;
        if (showDiv) {
          cardHasMatch = true;
          visibleDivisions++;
          visibleRows += divVisibleRows;
          if (div.countBadge) {
            div.countBadge.textContent = divVisibleRows === div.rows.length
              ? div.rows.length + '件'
              : divVisibleRows + ' / ' + div.rows.length + '件';
          }
          if (hasNarrowFilter && divVisibleRows <= 35) {
            div.el.open = true;
          }
        }
      });

      card.el.hidden = !cardHasMatch;
      if (cardHasMatch) visibleEvents++;
    });

    groupBlocks.forEach(block => {
      const anyVisible = block.querySelector('[data-event-card]:not([hidden])');
      block.hidden = !anyVisible;
    });

    if (emptyEl) emptyEl.hidden = visibleEvents > 0;
    if (statusEl) {
      statusEl.textContent = visibleEvents > 0
        ? `表示中：${visibleEvents}大会・${visibleDivisions}種目区分・${visibleRows.toLocaleString('ja-JP')}件の公式記録`
        : '条件に一致する公式記録はありません。絞り込み条件を変更してください。';
    }
  }

  groupBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      activeGroup = btn.getAttribute('data-filter-group') || 'all';
      setPressed(groupBtns, 'data-filter-group', activeGroup);
      applyFilters();
    });
  });

  discBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      activeDisc = btn.getAttribute('data-filter-discipline') || 'all';
      setPressed(discBtns, 'data-filter-discipline', activeDisc);
      applyFilters();
    });
  });

  if (searchInput) {
    let timer = null;
    searchInput.addEventListener('input', () => {
      clearTimeout(timer);
      timer = setTimeout(applyFilters, 120);
    });
  }

  if (jpnCheckbox) {
    jpnCheckbox.addEventListener('change', applyFilters);
  }

  if (expandBtn) {
    expandBtn.addEventListener('click', () => {
      divisions.forEach(d => { if (!d.hidden) d.open = true; });
    });
  }

  if (collapseBtn) {
    collapseBtn.addEventListener('click', () => {
      divisions.forEach(d => { d.open = false; });
    });
  }

  if (resetBtn) {
    resetBtn.addEventListener('click', () => {
      activeGroup = 'all';
      activeDisc = 'all';
      setPressed(groupBtns, 'data-filter-group', 'all');
      setPressed(discBtns, 'data-filter-discipline', 'all');
      if (searchInput) searchInput.value = '';
      if (jpnCheckbox) jpnCheckbox.checked = false;
      divisions.forEach(d => { d.open = d.dataset.defaultOpen === '1'; });
      applyFilters();
    });
  }

  function highlightHashTarget() {
    eventCards.forEach(c => c.classList.remove('is-target'));
    const id = (window.location.hash || '').slice(1);
    if (!id) return;
    const target = document.getElementById(id);
    if (target && target.hasAttribute('data-event-card')) {
      if (target.hidden) {
        activeGroup = 'all';
        activeDisc = 'all';
        setPressed(groupBtns, 'data-filter-group', 'all');
        setPressed(discBtns, 'data-filter-discipline', 'all');
        applyFilters();
      }
      target.classList.add('is-target');
    }
  }

  window.addEventListener('hashchange', highlightHashTarget);
  highlightHashTarget();
  applyFilters();
})();
