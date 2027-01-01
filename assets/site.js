(function () {
  const toggle = document.querySelector(".menu-toggle");
  const menu = document.getElementById("global-menu");

  if (!toggle || !menu) return;

  const closeMenu = () => {
    toggle.setAttribute("aria-expanded", "false");
    toggle.setAttribute("aria-label", "メニューを開く");
    document.body.classList.remove("menu-open");
  };

  const openMenu = () => {
    toggle.setAttribute("aria-expanded", "true");
    toggle.setAttribute("aria-label", "メニューを閉じる");
    document.body.classList.add("menu-open");
  };

  toggle.addEventListener("click", () => {
    const isOpen = toggle.getAttribute("aria-expanded") === "true";
    if (isOpen) {
      closeMenu();
    } else {
      openMenu();
    }
  });

  menu.addEventListener("click", (event) => {
    if (event.target.closest("a")) closeMenu();
  });

  document.addEventListener("click", (event) => {
    if (!document.body.classList.contains("menu-open")) return;
    if (event.target.closest(".site-header")) return;
    closeMenu();
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") closeMenu();
  });
})();

(function () {
  if (document.currentScript?.hasAttribute("data-menu-only")) return;
  const excludeSelector = "button, input, select, textarea, label, summary, [role='button'], a.image-source-link, a[download], a[target='_blank']";

  const navigateCard = href => {
    let url;
    try { url = new URL(href, location.href); } catch (_) { return; }
    if (/^https?:$/.test(url.protocol) && url.origin !== location.origin && url.hostname !== 'bantai-education-design.github.io') {
      window.open(url.href, '_blank', 'noopener');
    } else {
      window.location.href = href;
    }
  };

  const getTargetHref = (container) => {
    if (!container) return null;
    if (container.dataset && container.dataset.href) return container.dataset.href;
    if (container.dataset && container.dataset.detailUrl) return container.dataset.detailUrl;

    const primaryLink = container.querySelector(
      "a.catalog-card-hit-area, a.btn-secondary, a.scene-link, a.card-detail-open, a.persona-product-card, a.product-showcase-card, a.column-read-more, a"
    );
    if (primaryLink) {
      const href = primaryLink.getAttribute("href");
      if (href && !href.startsWith("#") && !href.startsWith("javascript:")) {
        return href;
      }
    }
    return null;
  };

  const findCardContainer = (target) => {
    return target.closest(
      "[data-href], [data-detail-url], .product-card-v2, .scene-card, .catalog-card, .persona-product-card, .product-showcase-card, .column-card, .tokyo-card, .university-card, .school-card, .textbook-publisher-card, .textbook-grade-guide-card, .textbook-audience-card, article, .card"
    );
  };

  document.addEventListener("click", (event) => {
    if (event.target.closest(excludeSelector)) return;

    const card = findCardContainer(event.target);
    if (!card) return;

    const href = getTargetHref(card);
    if (!href || href.startsWith("#") || href.startsWith("javascript:")) return;

    const enclosingAnchor = event.target.closest("a");
    if (enclosingAnchor) {
      const anchorHref = enclosingAnchor.getAttribute("href");
      if (anchorHref === href || (anchorHref && !anchorHref.startsWith("#") && !anchorHref.startsWith("javascript:"))) {
        return;
      }
    }

    event.preventDefault();
    navigateCard(href);
  });

  document.addEventListener("keydown", (event) => {
    if (event.key !== "Enter" && event.key !== " ") return;
    if (event.target.closest(excludeSelector)) return;

    const card = findCardContainer(event.target);
    if (!card) return;

    if (document.activeElement === card || card.contains(document.activeElement)) {
      const href = getTargetHref(card);
      if (href && !href.startsWith("#") && !href.startsWith("javascript:")) {
        event.preventDefault();
        navigateCard(href);
      }
    }
  });
})();

(function () {
  const page = document.querySelector(".textbook-resources-page");
  if (!page) return;

  const input = document.getElementById("textbook-search-input");
  const subject = document.getElementById("textbook-subject-filter");
  const type = document.getElementById("textbook-type-filter");
  const reset = document.getElementById("textbook-search-reset");
  const count = document.getElementById("textbook-result-count");
  const empty = document.getElementById("textbook-no-results");
  const form = document.querySelector(".textbook-search-panel");
  const cards = Array.from(document.querySelectorAll(".textbook-publisher-card"));

  if (!input || !subject || !type || !reset || !count || !empty || !form || cards.length === 0) return;

  const normalize = (value) => value.toLocaleLowerCase("ja-JP").normalize("NFKC");

  const applyFilters = () => {
    const keyword = normalize(input.value.trim());
    const subjectValue = normalize(subject.value);
    const typeValue = normalize(type.value);
    let visibleCount = 0;

    cards.forEach((card) => {
      const text = normalize(card.textContent || "");
      const matchesKeyword = !keyword || text.includes(keyword);
      const matchesSubject = !subjectValue || text.includes(subjectValue);
      const matchesType = !typeValue || text.includes(typeValue);
      const isVisible = matchesKeyword && matchesSubject && matchesType;

      card.hidden = !isVisible;
      if (isVisible) visibleCount += 1;
    });

    count.textContent = String(visibleCount);
    empty.hidden = visibleCount !== 0;
  };

  [input, subject, type].forEach((control) => {
    control.addEventListener("input", applyFilters);
    control.addEventListener("change", applyFilters);
  });

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    applyFilters();
  });

  reset.addEventListener("click", () => {
    input.value = "";
    subject.value = "";
    type.value = "";
    applyFilters();
    input.focus();
  });

  applyFilters();
})();

(function () {
  const schoolDbLink = document.querySelector('#global-menu a[href="/tools/school-database/"]');
  if (schoolDbLink && schoolDbLink.textContent.trim() === "学校宛先DB") {
    schoolDbLink.textContent = "全国学校DB";
  }

  const teacherEntry = document.querySelector('.textbook-home-entry-actions a[href="/resources/textbook-plans/#for-teachers"]');
  if (teacherEntry) {
    teacherEntry.style.background = "#17345a";
    teacherEntry.style.border = "1px solid var(--gold)";
    teacherEntry.style.color = "#fff";
    teacherEntry.style.boxShadow = "0 4px 12px rgba(0,0,0,.22)";
  }
})();

/* Global navigation: breadcrumbs on subpages */
(function () {
  if (document.currentScript?.hasAttribute("data-menu-only")) return;
  const path = window.location.pathname.replace(/\/+/g, "/");
  if (path === "/" || path === "/index.html" || path === "/index-new.html") return;

  const main = document.querySelector("main");
  if (!main || document.querySelector(".inline-breadcrumb")) return;

  const h1 = document.querySelector("main h1");
  const pageTitle = (h1 ? h1.textContent : document.title.split("|")[0]).replace(/\s+/g, " ").trim();

  const breadcrumb = document.createElement("nav");
  breadcrumb.className = "inline-breadcrumb";
  breadcrumb.setAttribute("aria-label", "現在地");
  breadcrumb.style.cssText = "width:min(1140px,90vw,100%); box-sizing:border-box; margin:12px auto 0; padding:8px 0; font-size:0.8rem; color:#64748b; display:flex; align-items:center; gap:6px; flex-wrap:wrap;";

  const addCrumb = (text, href) => {
    if (breadcrumb.children.length) {
      const sep = document.createElement("span");
      sep.textContent = "›";
      sep.style.color = "#94a3b8";
      breadcrumb.appendChild(sep);
    }
    if (href) {
      const a = document.createElement("a");
      a.href = href;
      a.textContent = text;
      a.style.cssText = "color:#1e3a8a; text-decoration:none; font-weight:600;";
      breadcrumb.appendChild(a);
    } else {
      const span = document.createElement("span");
      span.textContent = text;
      span.style.cssText = "color:#475569; font-weight:700;";
      breadcrumb.appendChild(span);
    }
  };

  addCrumb("ホーム", "/");

  if (path.startsWith("/for-teachers/")) {
    addCrumb("先生向け", null);
  } else if (path.startsWith("/for-parents/")) {
    addCrumb("保護者・ご家庭", null);
  } else if (path === "/databases/" || path === "/databases") {
    addCrumb("全国・地域データベース", null);
  } else if (path.startsWith("/tools/school-database/")) {
    addCrumb("全国・地域DB", "/databases/");
    addCrumb(path === "/tools/school-database/" ? "全国学校DB" : pageTitle || "全国学校DB", null);
  } else if (path.startsWith("/tools/university-database/")) {
    addCrumb("全国・地域DB", "/databases/");
    addCrumb(path === "/tools/university-database/" ? "全国大学DB" : pageTitle || "全国大学DB", null);
  } else if (path.startsWith("/tools/museum-database/")) {
    addCrumb("全国・地域DB", "/databases/");
    addCrumb(path === "/tools/museum-database/" ? "博物館・美術館DB" : pageTitle || "博物館・美術館DB", null);
  } else if (path.startsWith("/tools/kyosai-database/")) {
    addCrumb("全国・地域DB", "/databases/");
    addCrumb(path === "/tools/kyosai-database/" ? "全国教員採用試験DB" : pageTitle || "全国教員採用試験DB", null);
  } else if (path.startsWith("/resources/textbook-plans/")) {
    addCrumb("全国・地域DB", "/databases/");
    addCrumb(pageTitle || "教科書会社DB", null);
  } else if (path === "/products/" || path === "/products") {
    addCrumb("全商品", null);
  } else if (path.startsWith("/products/categories/")) {
    addCrumb("商品カテゴリー", null);
  } else if (path.startsWith("/products/")) {
    addCrumb("商品カテゴリー", "/products/categories/");
    addCrumb(pageTitle || "商品詳細", null);
  } else {
    addCrumb(pageTitle || "現在のページ", null);
  }

  main.insertBefore(breadcrumb, main.firstChild);
})();

// Enhance only the shared Ban.Tai header. Keep every local destination in the overflow menu.
(function () {
  const menu = document.querySelector('.site-header .nav #global-menu.menu');
  if (!menu) return;
  const bar = menu.parentElement;
  const toggle = bar.querySelector('.menu-toggle');
  const brand = bar.querySelector('.brand span');
  if (!toggle || !brand || !bar.querySelector('.brand[href="/"]') || menu.querySelector(':scope > :not(a)')) return;
  const items = [
  [
    "/",
    "ホーム",
    "M3 11 12 3l9 8M5 10v10h5v-6h4v6h5V10",
    "M10 10h4"
  ],
  [
    "/products/",
    "校務アプリ・教材",
    "M3 17V5h18v12H3ZM1.5 20h21",
    "M7 13V9m5 4V8m5 5v-2"
  ],
  [
    "/books/",
    "書籍",
    "M12 7Q8 4 2 5v14q6-1 10 2 4-3 10-2V5q-6-1-10 2v14",
    "M6 10l3 1m-3 3 3 1m6-4 3-1m-3 5 3-1"
  ],
  [
    "/databases/",
    "全国データベース",
    "M2 9 12 3l10 6H2ZM3 19h18M1 22h22",
    "M5 12v4m4.7-4v4m4.6-4v4m4.7-4v4"
  ],
  [
    "/sports/",
    "スポーツ",
    "M7 4h10v4q0 7-5 7T7 8ZM7 6H2q0 6 6 6m9-6h5q0 6-6 6M12 15v4m-5 2h10",
    "M12 7v4m-2-2h4"
  ],
  [
    "/columns/",
    "コラム",
    "M3 21Q8 14 14 9M6 17Q4 5 21 3L18 10l-5 2h4q-2 6-11 5Z",
    "M11 21h10"
  ],
  [
    "/about/",
    "Ban.Taiについて",
    "M12 2Q13 11 22 12Q13 13 12 22Q11 13 2 12Q11 11 12 2Z",
    "M19 2v5m-2.5-2.5h5M4 16v4m-2-2h4"
  ]
];
  const dbItems = [
    ["/tools/museum-database/", "🏛️ 博物館・美術館DB", "関東1都6県・284施設を条件検索"],
    ["/tools/school-database/", "🏫 全国学校DB", "全国47都道府県・41,886件"],
    ["/tools/university-database/", "🎓 全国大学DB", "全国781校・エリア横断検索"],
    ["/tools/kyosai-database/", "📝 教員採用試験DB", "全国47都道府県・20政令市の選考を比較"],
    ["/resources/textbook-plans/", "📚 教科書・年間指導計画", "全国16社の年間指導計画"],
    ["/tools/school-database/analytics/", "📊 教育・地域統計DB", "47都道府県の公式統計比較"]
  ];
  const extraItems = [
    ["/kisetsu-card/", "🎁 季節のイベントカード"],
    ["/contact/", "サポート・お問い合わせ"]
  ];
  const path = location.pathname.replace(/index\.html$/, '');
  const section = /^\/(tools|resources)\//.test(path) ? '/databases/' :
    items.find(([url]) => url !== '/' && path.startsWith(url))?.[0] || path;
  const normLocalPath = (el) => {
    const raw = el.getAttribute('href') || '';
    if (!raw || raw.startsWith('#')) return null;
    try {
      const u = new URL(raw, location.origin);
      if (u.origin !== location.origin || u.hash) return null;
      return u.pathname.replace(/index\.html$/, '');
    } catch (e) {
      return null;
    }
  };
  const dedupePaths = new Set([
    ...items.map(([href]) => href),
    ...dbItems.map(([href]) => href),
    ...extraItems.map(([href]) => href)
  ]);
  function makeHeading(text, isSub) {
    const p = document.createElement('p');
    p.className = 'bt-menu-heading' + (isSub ? ' bt-menu-heading--sub' : '');
    p.textContent = text;
    return p;
  }
  function mount() {
    if (bar.classList.contains('bt-bar')) return;
    const existing = Array.from(menu.children);
    const takeExisting = (href) => {
      const match = existing.find(a => normLocalPath(a) === href && !a.classList.contains('mini'));
      if (match) existing.splice(existing.indexOf(match), 1);
      return match;
    };
    const dbGroup = document.createElement('div');
    dbGroup.className = 'bt-nav-group bt-db-group';
    const dbToggle = document.createElement('button');
    dbToggle.type = 'button';
    dbToggle.className = 'bt-sub-toggle';
    dbToggle.setAttribute('aria-expanded', 'false');
    dbToggle.setAttribute('aria-controls', 'bt-db-submenu');
    dbToggle.setAttribute('aria-label', 'データベース一覧を開く');
    dbToggle.innerHTML = '<span aria-hidden="true"></span>';
    const dbPanel = document.createElement('div');
    dbPanel.id = 'bt-db-submenu';
    dbPanel.className = 'bt-sub-panel';
    dbPanel.append(makeHeading('6つの主要データベース', false));
    const dbList = document.createElement('div');
    dbList.className = 'bt-sub-list';
    for (const [href, label, desc] of dbItems) {
      const a = takeExisting(href) || document.createElement('a');
      a.href = href;
      a.className = 'bt-sub-link';
      a.removeAttribute('aria-current');
      const isCurrentDb = href === '/tools/school-database/'
        ? (path.startsWith('/tools/school-database/') && !path.startsWith('/tools/school-database/analytics/'))
        : path.startsWith(href);
      if (isCurrentDb) a.classList.add('is-current');
      a.textContent = '';
      const titleSpan = document.createElement('span');
      titleSpan.className = 'bt-sub-title';
      titleSpan.textContent = label;
      const descSpan = document.createElement('span');
      descSpan.className = 'bt-sub-desc';
      descSpan.textContent = desc;
      a.append(titleSpan, descSpan);
      dbList.append(a);
    }
    const dbAll = document.createElement('a');
    dbAll.className = 'bt-sub-all';
    dbAll.href = '/databases/';
    dbAll.textContent = 'すべてのDB・部活動・伝統文化一覧 →';
    dbPanel.append(dbList, dbAll);

    const more = document.createElement('details');
    more.className = 'bt-more';
    more.innerHTML = '<summary>その他</summary><div class="bt-more-panel"></div>';
    const panel = more.lastElementChild;
    for (const [href, label, outer, inner] of items) {
      const a = takeExisting(href) || document.createElement('a');
      a.href = href;
      a.className = 'bt-link';
      if (section === href) a.setAttribute('aria-current', path === href ? 'page' : 'location');
      else a.removeAttribute('aria-current');
      a.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="' + outer +
        '"/><path d="' + inner + '" stroke="var(--bt-accent,#ac7828)"/></svg>';
      a.append(label);
      if (href === '/databases/') {
        a.classList.add('bt-db-main');
        dbGroup.append(a, dbToggle, dbPanel);
        menu.append(dbGroup);
      } else {
        menu.append(a);
      }
    }
    panel.append(makeHeading('ツール・サポート', false));
    for (const [href, label] of extraItems) {
      const a = takeExisting(href) || document.createElement('a');
      a.href = href;
      a.className = '';
      a.removeAttribute('aria-current');
      a.textContent = label;
      panel.append(a);
    }
    const remaining = [];
    for (const a of existing) {
      const p = normLocalPath(a);
      if ((a.classList.contains('mini') && p === '/products/') || (p && dedupePaths.has(p))) {
        a.remove();
      } else {
        remaining.push(a);
      }
    }
    if (remaining.length > 0) {
      panel.append(makeHeading('このセクションのページ', true));
      for (const a of remaining) panel.append(a);
    }
    menu.append(more);
    if (brand.textContent.trim() === 'Ban.Tai Education Design') {
      brand.innerHTML = 'Ban.Tai<small>Education Design</small>';
    }
    bar.classList.add('bt-bar');
    bar.parentElement.classList.add('bt-header');
    dbToggle.title = 'データベース一覧を開閉';
    let hoverCloseTimer = null;
    const isDesktopNav = () => !matchMedia('(max-width: 1179px)').matches;
    function clearHoverTimer() {
      if (hoverCloseTimer !== null) {
        clearTimeout(hoverCloseTimer);
        hoverCloseTimer = null;
      }
    }
    function setDbOpen(open) {
      clearHoverTimer();
      dbGroup.classList.toggle('is-open', open);
      if (!open) dbGroup.classList.remove('is-hover');
      dbToggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      dbToggle.setAttribute('aria-label', open ? 'データベース一覧を閉じる' : 'データベース一覧を開く');
      if (open) {
        dbGroup.classList.remove('is-dismissed');
        more.open = false;
      }
    }
    dbToggle.addEventListener('click', () => {
      setDbOpen(!dbGroup.classList.contains('is-open'));
    });
    dbGroup.addEventListener('mouseenter', () => {
      if (!isDesktopNav() || dbGroup.classList.contains('is-dismissed')) return;
      clearHoverTimer();
      dbGroup.classList.add('is-hover');
    });
    dbGroup.addEventListener('mouseleave', () => {
      dbGroup.classList.remove('is-dismissed');
      if (!isDesktopNav() || dbGroup.classList.contains('is-open')) return;
      clearHoverTimer();
      hoverCloseTimer = setTimeout(() => {
        dbGroup.classList.remove('is-hover');
        hoverCloseTimer = null;
      }, 320);
    });
    more.addEventListener('toggle', () => {
      if (more.open) setDbOpen(false);
    });
    function close() {
      clearHoverTimer();
      more.open = false;
      setDbOpen(false);
      if (toggle.getAttribute('aria-expanded') === 'true') toggle.click();
    }
    document.addEventListener('click', e => {
      if (!more.contains(e.target) || e.target.closest('a')) more.open = false;
      if (!dbGroup.contains(e.target) || e.target.closest('#bt-db-submenu a')) setDbOpen(false);
    });
    document.addEventListener('focusin', e => {
      if (!bar.contains(e.target)) close();
      else {
        if (!more.contains(e.target)) more.open = false;
        if (!dbGroup.contains(e.target)) setDbOpen(false);
      }
    });
    document.addEventListener('keydown', e => {
      if (e.key !== 'Escape') return;
      if (dbGroup.classList.contains('is-open') || dbGroup.classList.contains('is-hover')) {
        setDbOpen(false);
        dbGroup.classList.add('is-dismissed');
        if (getComputedStyle(dbToggle).display !== 'none' && dbGroup.contains(document.activeElement)) dbToggle.focus();
        return;
      }
      if (more.open) {
        more.open = false;
        more.firstElementChild.focus();
        return;
      }
      if (getComputedStyle(toggle).display !== 'none' && menu.contains(document.activeElement)) toggle.focus();
    });
    matchMedia('(max-width: 1179px)').addEventListener('change', close);
  }
  const url = '/assets/css/astra-nav.css?v=20261230-dbnav2';
  const css = document.querySelector('link[href="' + url + '"]');
  if (css && css.sheet) mount();
  else if (css) css.addEventListener('load', mount, {once:true});
  else {
    const link = document.createElement('link');
    link.rel = 'stylesheet';
    link.href = url;
    link.onload = mount;
    document.head.append(link);
  }
})();

// Long pages: use a native link, independent of the global menu enhancement.
(function () {
  if (!document.querySelector('.site-header') || document.querySelector('.bt-reading-nav')) return;
  const css = document.createElement('link');
  css.rel = 'stylesheet';
  css.href = '/assets/css/reading-nav.css?v=20261221';
  document.head.append(css);
  const nav = document.createElement('nav');
  nav.className = 'bt-reading-nav bt-reading-nav--page';
  nav.setAttribute('aria-label', 'ページ移動');
  nav.hidden = true;
  const link = document.createElement('a');
  link.href = '#';
  link.textContent = '↑ ページ先頭へ';
  nav.append(link);
  document.body.append(nav);
  function update() { nav.hidden = window.scrollY < 320 && !nav.contains(document.activeElement); }
  window.addEventListener('scroll', update, { passive: true });
  nav.addEventListener('focusout', () => requestAnimationFrame(update));
  link.addEventListener('click', e => {
    e.preventDefault();
    document.querySelector('.site-header .brand')?.focus({preventScroll:true});
    window.scrollTo({top:0, behavior:matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth'});
  });
  css.addEventListener('load', update, {once:true});
})();

// Open the email composer when arriving from the support page.
if (location.hash === '#contact') {
  const composer = document.querySelector('#contact .contact-details');
  if (composer) composer.open = true;
}

// Only the two directories need the totals. Keep the static values when offline.
(() => {
  const totals = document.querySelectorAll('[data-exam-total]');
  if (!totals.length) return;
  fetch('/tools/kyosai-database/data/index.json')
    .then(response => {
      if (!response.ok) throw new Error('教採DBを取得できません');
      return response.json();
    })
    .then(({items}) => {
      if (!Array.isArray(items) || !items.length) return;
      // 千葉県・千葉市と広島県・広島市は共同選考。選考件数と自治体数を分ける。
      const names = new Set(items.flatMap(item => item.name.split('・')));
      totals.forEach(el => { el.textContent = String(names.size); });
      document.querySelectorAll('[data-exam-records]').forEach(el => {
        el.textContent = String(items.length);
      });
    })
    .catch(error => console.warn('教採DBの掲載件数は初期表示を使用します', error));
})();
