(() => {
  const end = Date.parse('2027-01-03T18:00:00+09:00');
  const labels = document.querySelectorAll('[data-ekiden-campaign]');
  const update = () => {
    const text = Date.now() < end
      ? '99円キャンペーン（1月3日18時まで予定・実売価格はAmazonで確認）'
      : '価格はAmazonで確認';
    labels.forEach(el => { el.textContent = text; });
  };
  update();
  if (Date.now() < end) setTimeout(update, Math.min(2147483647, Math.max(1, end - Date.now())));
  document.addEventListener('visibilitychange', () => { if (!document.hidden) update(); });
})();
