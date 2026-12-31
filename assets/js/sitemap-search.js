(() => {
  const input = document.getElementById('map-query');
  const status = document.getElementById('map-count');
  const normalize = text => text.normalize('NFKC').toLowerCase();
  const sections = [...document.querySelectorAll('.sitemap-block')].map(section => {
    const link = document.querySelector('.sitemap-toc a[href="#' + section.id + '"]');
    const heading = section.querySelector('h2');
    const title = heading.firstChild.textContent;
    const badge = heading.querySelector('span');
    const details = document.createElement('details');
    const summary = document.createElement('summary');
    summary.append(heading);
    details.append(summary, ...section.childNodes);
    section.append(details);
    const lists = [...details.querySelectorAll('ul')].map(list => {
      const sub = list.previousElementSibling?.matches('h3') ? list.previousElementSibling : null;
      const prefix = title + ' ' + (sub?.textContent || '');
      const rows = [...list.children].map(row => [row, normalize(prefix + ' ' + row.textContent)]);
      return {list, sub, rows};
    });
    link.addEventListener('click', () => { details.open = true; });
    return {section, link, badge, details, lists, wasOpen: false};
  });

  let searching = false;
  function filter() {
    const words = normalize(input.value).split(/\s+/).filter(Boolean);
    let total = 0;
    for (const group of sections) {
      const {section, link, badge, details, lists} = group;
      if (!searching) group.wasOpen = details.open;
      let count = 0;
      for (const {list, sub, rows} of lists) {
        const before = count;
        for (const [row, text] of rows) {
          row.hidden = !words.every(word => text.includes(word));
          if (!row.hidden) count++;
        }
        list.hidden = count === before;
        if (sub) sub.hidden = list.hidden;
      }
      section.hidden = link.hidden = count === 0;
      badge.textContent = count + 'ページ';
      link.textContent = link.textContent.replace(/（[0-9]+）$/, '（' + count + '）');
      details.open = words.length ? count > 0 : group.wasOpen;
      total += count;
    }
    searching = words.length > 0;
    status.textContent = !total ? '該当するページがありません。別の言葉でお試しください。'
      : searching ? total + 'ページが見つかりました' : '全' + total + 'ページ。分野を選んで開けます。';
  }
  function reveal() {
    const target = sections.find(g => '#' + g.section.id === location.hash);
    if (target) {
      target.details.open = true;
      target.section.scrollIntoView();
    }
  }
  input.addEventListener('input', filter);
  document.getElementById('map-clear').addEventListener('click', () => {
    input.value = '';
    filter();
    input.focus();
  });
  window.addEventListener('hashchange', reveal);
  input.closest('.list-search').hidden = false;
  filter();
  reveal();
})();
