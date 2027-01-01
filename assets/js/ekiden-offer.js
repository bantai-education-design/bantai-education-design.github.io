// Promotion date supplied by the publisher. No claim about the live Amazon price.
(() => {
  const start = Date.parse('2027-01-01T00:00:00+09:00');
  const end = Date.parse('2027-01-04T00:00:00+09:00');
  const label = '1月3日まで99円キャンペーン｜終了時刻・最新価格はAmazonでご確認ください';
  const prices = [...document.querySelectorAll('[data-ekiden-price]')].map(el => [el, el.textContent]);
  const seasonal = document.querySelectorAll('[data-ekiden-seasonal]');
  function refresh() {
    const now = Date.now();
    const active = now >= start && now < end;
    prices.forEach(([el, fallback]) => { el.textContent = active ? label : fallback; });
    seasonal.forEach(el => { el.hidden = !active; });
    if (now < start) setTimeout(refresh, Math.min(start-now, 2147483647));
    else if (now < end) setTimeout(refresh, Math.min(end-now, 2147483647));
  }
  refresh();
})();
