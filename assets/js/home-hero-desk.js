// トップの最初の画面の動き。動きを減らす設定の人には、数え上げと自動切り替えをしない。
(function(){
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // 1. 数字（40年・272大学・3冊）の数え上げ（初回描画・主要画像の読込完了後に開始）
  function startCountUp() {
    if (reduce) return;
    document.querySelectorAll('.hero-desk [data-count]').forEach(function(el){
      var n = parseInt(el.getAttribute('data-count'), 10); if (!n) return;
      var t0 = null;
      function step(t){ if (t0 === null) t0 = t; var p = Math.min(1, (t - t0) / 1400);
        el.textContent = Math.round(n * (1 - Math.pow(1 - p, 3))); if (p < 1) requestAnimationFrame(step); }
      requestAnimationFrame(step);
    });
  }
  var desk = document.querySelector('.hero-desk');
  if (desk && 'IntersectionObserver' in window) {
    var countObserver = new IntersectionObserver(function(entries){
      if (entries[0].isIntersecting && !document.hidden) { countObserver.disconnect(); startCountUp(); }
    });
    countObserver.observe(desk);
  } else if (document.readyState === 'complete') startCountUp();
  else window.addEventListener('load', startCountUp, { once: true });

  // 2. パソコン画面の製品を順に切り替える（マウスを乗せている間は止める）
  var box = document.querySelector('[data-desk-slides]'); if (!box) return;
  var slides = box.querySelectorAll('.hero-desk__slide');
  var dots = box.querySelectorAll('.hero-desk__dots button');
  var tag = box.querySelector('.hero-desk__tag');
  var cur = 0, timer = null, hold = false, visible = !('IntersectionObserver' in window);
  function show(i){
    cur = (i + slides.length) % slides.length;
    slides.forEach(function(s, k){ var on = k === cur; s.classList.toggle('is-active', on);
      s.setAttribute('aria-hidden', on ? 'false' : 'true'); s.tabIndex = on ? 0 : -1; });
    dots.forEach(function(d, k){ d.setAttribute('aria-pressed', k === cur ? 'true' : 'false'); });
    if (tag) tag.textContent = slides[cur].getAttribute('data-tag') || '';
  }
  function start(){ if (reduce || hold || !visible || document.hidden) return; stop(); timer = setInterval(function(){ show(cur + 1); }, 4800); }
  function stop(){ if (timer) clearInterval(timer); timer = null; }
  dots.forEach(function(d, k){ d.addEventListener('click', function(){ show(k); start(); }); });
  box.addEventListener('mouseenter', function(){ hold = true; stop(); });
  box.addEventListener('mouseleave', function(){ hold = false; start(); });
  box.addEventListener('focusin', function(){ hold = true; stop(); });
  box.addEventListener('focusout', function(){ hold = false; start(); });
  document.addEventListener('visibilitychange', function(){ document.hidden ? stop() : start(); });
  if ('IntersectionObserver' in window) {
    var slideObserver = new IntersectionObserver(function(entries){ visible = entries[0].isIntersecting; visible ? start() : stop(); });
    slideObserver.observe(box);
  }
  if (document.readyState === 'complete') start();
  else window.addEventListener('load', start, { once: true });
})();

// 3. 下の段の「ふわっと現れる」動き
// 隠すのは「読み込み時に画面より下にあるもの」だけ。動きを減らす設定・自動操作のブラウザ・古いブラウザでは何もしない
(function(){
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduce || navigator.webdriver || !('IntersectionObserver' in window)) return;
  var groups = [
    '.ed-featured-section .container > *',
    '.column-carousel-section .container > *',
    '#school-address-db .container > *',
    '.products-section-v2 .product-card-v2',
    '#books .container',
    '.about-us-section .container > *',
    '.faq-section .faq-item'
  ];
  var els = [];
  groups.forEach(function(sel){
    document.querySelectorAll(sel).forEach(function(el, i){
      el.style.setProperty('--reveal-delay', (i % 3) * 0.09 + 's');
      els.push(el);
    });
  });
  var vh = window.innerHeight || 800;
  var io = new IntersectionObserver(function(entries){
    entries.forEach(function(en){
      if (!en.isIntersecting) return;
      en.target.classList.remove('is-pending'); en.target.classList.add('is-shown');
      io.unobserve(en.target);
    });
  }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
  els.forEach(function(el){
    if (el.getBoundingClientRect().top < vh) return; // 最初から見えているものは隠さない
    el.classList.add('home-reveal', 'is-pending');
    io.observe(el);
  });
  // 印刷やページ内検索のときに隠れたままにならないよう、全部を表示に戻す
  function showAll(){ els.forEach(function(el){ el.classList.remove('is-pending'); }); io.disconnect(); }
  window.addEventListener('beforeprint', showAll);
  window.addEventListener('hashchange', showAll);
})();

/* 目次タブ：ヘッダーの高さに合わせて止め、いま読んでいる章のタブを色づける */
(function () {
  var nav = document.querySelector('.home-index');
  if (!nav) return;
  var header = document.querySelector('.site-header');
  function setHeaderH() {
    var h = header ? header.getBoundingClientRect().height : 0;
    document.documentElement.style.setProperty('--home-header-h', Math.round(h) + 'px');
  }
  requestAnimationFrame(function () { setHeaderH(); update(); });
  window.addEventListener('resize', setHeaderH);

  var links = Array.prototype.slice.call(nav.querySelectorAll('a[href^="#"]'));
  var targets = links.map(function (a) { return document.querySelector(a.getAttribute('href')); });
  function update() {
    var line = (header ? header.getBoundingClientRect().height : 0) + nav.offsetHeight + 40;
    var current = -1;
    targets.forEach(function (t, i) {
      if (t && t.getBoundingClientRect().top <= line) current = i;
    });
    links.forEach(function (a, i) {
      var on = i === current;
      a.classList.toggle('is-current', on);
      if (on) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current');
    });
    if (current >= 0) {
      var a = links[current];
      var box = nav.querySelector('.home-index__inner');
      if (box && box.scrollWidth > box.clientWidth) {
        var left = a.offsetLeft - (box.clientWidth - a.offsetWidth) / 2;
        box.scrollLeft = Math.max(0, left);
      }
    }
  }
  var ticking = false;
  window.addEventListener('scroll', function () {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(function () { ticking = false; update(); });
  }, { passive: true });
})();
