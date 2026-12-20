/* サイト内検索への入口を、各ページのメニューに1つだけ追加する。
   ページごとにメニューの作りが違うため、見つかった場所に合わせて入れる。
   読み込み元: 各ページ、または /assets/js/external-links.js（自動で読み込む） */
(function () {
  if (window.__btSiteSearchEntry) return;
  window.__btSiteSearchEntry = true;

  var HREF = '/search/';
  var LABEL = '🔍 検索';

  function make(extraClass) {
    var a = document.createElement('a');
    a.href = HREF;
    a.textContent = LABEL;
    a.className = 'site-search-link' + (extraClass ? ' ' + extraClass : '');
    a.setAttribute('data-site-search-entry', '');
    a.setAttribute('aria-label', 'サイト内検索');
    a.title = 'サイト内検索';
    if (location.pathname.indexOf(HREF) === 0) a.setAttribute('aria-current', 'page');
    return a;
  }

  function afterFirstLink(container, extraClass) {
    var first = container.querySelector(':scope > a');
    var a = make(extraClass);
    if (first && first.nextSibling) container.insertBefore(a, first.nextSibling);
    else container.appendChild(a);
  }

  function addStyle() {
    if (document.getElementById('bt-ss-style')) return;
    var s = document.createElement('style');
    s.id = 'bt-ss-style';
    s.textContent =
      '.bt-ss-bar{display:flex;justify-content:flex-end;max-width:1180px;margin:0 auto;padding:8px 16px 0}' +
      '.bt-ss-bar a{display:inline-flex;align-items:center;min-height:36px;padding:0 14px;border:1px solid rgba(197,160,89,.5);border-radius:999px;background:#fffaf0;color:#0c1b33;font:700 .88rem/1 system-ui,sans-serif;text-decoration:none}' +
      '.bt-ss-bar a:focus-visible{outline:3px solid #c5a059;outline-offset:2px}' +
      'a.site-search-link{white-space:nowrap}@media print{.bt-ss-bar{display:none}}' +
      '@media(min-width:1180px){.bt-bar #global-menu a.site-search-link .bt-ss-t{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}}';
    document.head.appendChild(s);
  }

  function run() {
    if (document.querySelector('[data-site-search-entry], a.site-search-link, nav a[href="/search/"]')) return;
    var gm = document.getElementById('global-menu');
    if (gm && gm.closest('.bt-bar')) {
      // Pill-style menu built by /assets/site.js: match its look and sit before "その他".
      var pill = make('bt-link');
      pill.textContent = '';
      pill.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5 21 21" stroke="var(--bt-accent,#ac7828)"/></svg>';
      var t = document.createElement('span');
      t.className = 'bt-ss-t';
      t.textContent = '検索';
      pill.appendChild(t);
      addStyle();
      var more = gm.querySelector(':scope > .bt-more');
      if (more) gm.insertBefore(pill, more); else gm.appendChild(pill);
      return;
    }
    if (gm) return afterFirstLink(gm);
    var db = document.querySelector('.dbnav-inner');
    if (db) return afterFirstLink(db);
    var quick = document.querySelector('.sports-header .quick-nav');
    if (quick) {
      quick.appendChild(make());
      var panel = document.querySelector('.sports-header .menu-panel .menu-home');
      if (panel) panel.appendChild(make());
      return;
    }
    var topNav = document.querySelector('body > nav');
    if (topNav && topNav.querySelector('a')) {
      addStyle();
      return topNav.appendChild(make());
    }
    addStyle();
    var bar = document.createElement('div');
    bar.className = 'bt-ss-bar';
    bar.appendChild(make());
    document.body.insertBefore(bar, document.body.firstChild);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run);
  else run();
})();
