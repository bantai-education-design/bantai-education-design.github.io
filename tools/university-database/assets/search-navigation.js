// Keep every destination accessible without JS or on wide screens.
(() => {
  const nav = document.querySelector('.dbnav-inner');
  const toggle = document.createElement('button');
  toggle.type = 'button';
  toggle.className = 'db-toggle';
  function expand(open) {
    toggle.setAttribute('aria-expanded', String(open));
    toggle.textContent = open ? 'メニューを閉じる −' : '地域・メニュー ＋';
  }
  expand(false);
  toggle.addEventListener('click', () => expand(toggle.getAttribute('aria-expanded') !== 'true'));
  nav.querySelector('.db-skip').after(toggle);
  const input = document.querySelector('input[type="search"]#xs-q, #tokyo-search-input');
  function edit() {
    expand(false);
    input.focus({preventScroll:true});
    input.scrollIntoView({block:'center',behavior:'instant'});
  }
  document.querySelector('.db-skip').addEventListener('click', e => { e.preventDefault(); edit(); });
  document.querySelector('.db-return').addEventListener('click', edit);
})();
