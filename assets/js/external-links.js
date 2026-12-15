/* 外部サイトへのリンクを新しいタブで開く（あとから画面に作られるリンクも対象） */
(function () {
  function isExternal(a) {
    if (!a || !a.href) return false;
    if (a.hasAttribute('download')) return false;
    var u;
    try { u = new URL(a.href, location.href); } catch (e) { return false; }
    if (u.protocol !== 'http:' && u.protocol !== 'https:') return false;
    return u.origin !== location.origin;
  }
  function mark(a) {
    if (!isExternal(a)) return;
    if (!a.getAttribute('target')) a.setAttribute('target', '_blank');
    var rel = (a.getAttribute('rel') || '').split(/\s+/).filter(Boolean);
    if (rel.indexOf('noopener') < 0) rel.push('noopener');
    a.setAttribute('rel', rel.join(' '));
  }
  // Separate book interest from the automatic GA4 outbound click event.
  function trackBookLink(a) {
    if (typeof window.gtag !== 'function') return;
    var u;
    try { u = new URL(a.href, location.href); } catch (e) { return; }
    var amazon = /^(www\.)?amazon\.co\.jp$/i.test(u.hostname) && /\/dp\/[A-Z0-9]{10}(?:\/|$)/i.test(u.pathname);
    var internal = u.origin === location.origin && (/^\/books\//.test(u.pathname) || /^\/sports\/[^/]+\/$/.test(u.pathname) && u.hash === '#books');
    if (!amazon && !internal) return;
    // No query string, user identifiers, or link text are collected.
    window.gtag('event', amazon ? 'book_amazon_click' : 'book_detail_click', {
      book_destination: u.origin + u.pathname + (internal ? u.hash : ''),
      book_source_path: location.pathname,
      transport_type: 'beacon'
    });
  }
  document.addEventListener('click', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
    if (a) {
      mark(a);
      trackBookLink(a);
    }
  }, true);
  document.addEventListener('auxclick', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
    if (a) mark(a);
  }, true);
})();
