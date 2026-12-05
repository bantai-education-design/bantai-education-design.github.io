// トップの数字（40年・272大学・3冊）を0から数え上げる。動きを減らす設定では何もしない。
(function(){
  if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var els = document.querySelectorAll('.hero-desk [data-count]');
  els.forEach(function(el){
    var n = parseInt(el.getAttribute('data-count'), 10); if (!n) return;
    var t0 = null;
    function step(t){ if (t0 === null) t0 = t; var p = Math.min(1, (t - t0) / 1400);
      el.textContent = Math.round(n * (1 - Math.pow(1 - p, 3))); if (p < 1) requestAnimationFrame(step); }
    requestAnimationFrame(step);
  });
})();
