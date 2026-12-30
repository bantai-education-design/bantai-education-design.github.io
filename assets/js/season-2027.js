// Use Japan time. Never assume availability or a race result.
(() => {
  const now = Date.now();
  if (now < Date.parse('2027-01-01T00:00:00+09:00')) {
    document.querySelectorAll('[data-before-release]').forEach(el => {
      el.textContent = '2027年1月1日発売予定';
    });
  }
  if (now >= Date.parse('2027-01-04T00:00:00+09:00')) {
    const guide = document.querySelector('[data-race-label] strong');
    if (guide) guide.textContent = '大会を振り返る｜全10区とタイム差';
    document.querySelectorAll('[data-race-recap]').forEach(el => { el.hidden = false; });
  }
})();
