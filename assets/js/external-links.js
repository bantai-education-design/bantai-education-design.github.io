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
  document.addEventListener('click', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
    if (a) mark(a);
  }, true);
  document.addEventListener('auxclick', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
    if (a) mark(a);
  }, true);
})();
