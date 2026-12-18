(() => {
'use strict';

const esc = (v = '') => String(v ?? '').replace(/[&<>'"]/g, c => ({
  '&': '&amp;',
  '<': '&lt;',
  '>': '&gt;',
  "'": '&#39;',
  '"': '&quot;'
}[c]));

const cacheByBase = new Map();

function commonsDisplayUrl(url, width = 960) {
  const s = String(url || '');
  const m = s.match(/^https:\/\/upload\.wikimedia\.org\/wikipedia\/commons\/[0-9a-f]\/[0-9a-f]{2}\/([^/?#]+)/i);
  return m ? `https://commons.wikimedia.org/wiki/Special:FilePath/${m[1]}?width=${width}` : s;
}

function resolveImageUrl(url, tokyoBase = '../tokyo/', width = 960) {
  const s = String(url || '');
  if (!s) return '';
  if (/^(?:https?:|data:|blob:|\/)/i.test(s)) return commonsDisplayUrl(s, width);
  const base = tokyoBase.endsWith('/') ? tokyoBase : `${tokyoBase}/`;
  return `${base}${s.replace(/^\.\//, '')}`;
}

function isValidVerifiedRecord(rec) {
  return Boolean(
    rec &&
    rec.rights_status === 'verified' &&
    rec.image_url &&
    rec.source_url &&
    rec.rights_note
  );
}

function loadRegistry(tokyoBase = '../tokyo/') {
  const base = tokyoBase.endsWith('/') ? tokyoBase : `${tokyoBase}/`;
  if (cacheByBase.has(base)) return cacheByBase.get(base);
  const readOpt = url => fetch(url).then(r => (r.ok ? r.json() : null)).catch(() => null);
  const promise = Promise.all([
    readOpt(`${base}data/university-images.json`),
    readOpt(`${base}data/user-photo-overrides.json`)
  ]).then(([baseReg, ownerReg]) => {
    const map = new Map();
    for (const [id, rec] of Object.entries(baseReg?.images || {})) {
      if (isValidVerifiedRecord(rec)) map.set(id, { ...rec, _sourceKind: 'registry' });
    }
    for (const [id, rec] of Object.entries(ownerReg?.records || {})) {
      if (isValidVerifiedRecord(rec)) map.set(id, { ...rec, _sourceKind: 'owner' });
    }
    return map;
  }).catch(() => new Map());
  cacheByBase.set(base, promise);
  return promise;
}

function renderCardVisual(row, theme, favBtnHtml = '', typeLabel = '', themeName = '総合', imageRecord = null, tokyoBase = '../tokyo/') {
  const label = esc(typeLabel);
  if (isValidVerifiedRecord(imageRecord)) {
    const src = esc(resolveImageUrl(imageRecord.image_url, tokyoBase, 960));
    const alt = esc(imageRecord.alt || `${row.name}のキャンパス外観`);
    const sourceLabel = esc(imageRecord.source_label || '写真・ライセンス');
    const titleAttr = esc([imageRecord.creator, imageRecord.license].filter(Boolean).join(' / '));
    return `<div class="card-visual has-image real-university-image" aria-label="${esc(row.name)}の写真"><img class="university-card-image" src="${src}" alt="${alt}" loading="lazy" decoding="async" referrerpolicy="no-referrer" onerror="var p=this.closest('.card-visual');if(p){p.classList.add('image-failed');p.classList.remove('has-image');}"><span class="visual-label">${label}</span><a class="image-source-link" href="${esc(imageRecord.source_url)}" target="_blank" rel="noopener" title="${titleAttr}">${sourceLabel} ↗</a>${favBtnHtml}</div>`;
  }
  return `<div class="card-visual finished-campus-visual" aria-label="${esc(row.name)}の案内ビジュアル"><div class="campus-scene" aria-hidden="true"><span class="campus-sun"></span><span class="campus-building"><i></i><i></i><i></i></span><span class="campus-tree tree-a"></span><span class="campus-tree tree-b"></span><span class="campus-student student-a"></span><span class="campus-student student-b"></span></div><span class="visual-label">${label}</span><span class="visual-theme">${esc(themeName || '総合')}</span>${favBtnHtml}</div>`;
}

function ensureSourceStyle() {
  if (document.querySelector('#detail-photo-source-style')) return;
  const style = document.createElement('style');
  style.id = 'detail-photo-source-style';
  style.textContent = [
    '.detail-photo-source-link{position:absolute;right:12px;bottom:12px;z-index:4;display:inline-flex;align-items:center;gap:.25rem;padding:.42rem .65rem;border-radius:999px;background:rgba(12,12,12,.78);color:#fff!important;text-decoration:none;font-size:.76rem;font-weight:700;backdrop-filter:blur(3px)}',
    '.detail-photo-source-link:hover{text-decoration:underline}',
    '.detail-owner-photo-gallery{position:relative;z-index:1;min-height:220px}',
    '.detail-owner-photo-gallery .detail-photo-preview-shade{background:linear-gradient(180deg,transparent 58%,rgba(5,20,34,.42) 100%)}',
    '@media(min-width:900px){.detail-hero.owner-photo-gallery-active{grid-template-columns:minmax(0,1.2fr) minmax(220px,.54fr) minmax(300px,.88fr)}.detail-hero.owner-photo-gallery-active>.detail-hero-main,.detail-hero.owner-photo-gallery-active>.detail-hero-side{grid-row:1}.detail-hero.owner-photo-gallery-active>.detail-owner-photo-gallery{grid-column:3;grid-row:1;height:100%;min-height:290px;align-self:stretch}}'
  ].join('');
  document.head.appendChild(style);
}

function collectDetailPhotos(record) {
  if (!record?.image_url) return [];
  const raw = [
    { image_url: record.image_url, alt: record.alt || `${record.university_name || '大学'}の実景写真`, role: 'main' },
    ...(Array.isArray(record.gallery) ? record.gallery : []),
    ...(Array.isArray(record.images) ? record.images : [])
  ].map(item => ({ ...item }));
  const seen = new Set();
  return raw.filter(item => {
    const url = item?.image_url || item?.source_url || '';
    if (!url || seen.has(url)) return false;
    seen.add(url);
    item.image_url = url;
    return true;
  }).slice(0, 9);
}

function mountHeroGallery(record, tokyoBase) {
  const hero = document.querySelector('.detail-hero');
  const photos = collectDetailPhotos(record);
  if (!hero || !photos.length) return false;
  if (hero.querySelector('.detail-owner-photo-gallery')) return true;

  ensureSourceStyle();
  hero.classList.add('photo-preview-active', 'owner-photo-gallery-active');
  const universityName = hero.querySelector('h1')?.textContent?.trim() || record.university_name || '大学';

  const gallery = document.createElement('div');
  gallery.className = 'detail-photo-preview-gallery detail-owner-photo-gallery';
  gallery.setAttribute('aria-label', `${universityName}の大学写真`);

  const main = document.createElement('img');
  main.className = 'detail-photo-preview-main detail-owner-photo-main';
  main.referrerPolicy = 'no-referrer';
  main.src = resolveImageUrl(photos[0].image_url, tokyoBase, 1280);
  main.alt = photos[0].alt || `${universityName}の実景写真`;

  const shade = document.createElement('div');
  shade.className = 'detail-photo-preview-shade';
  gallery.append(main, shade);

  if (record.source_url) {
    const source = document.createElement('a');
    source.className = 'detail-photo-source-link';
    source.href = record.source_url;
    source.target = '_blank';
    source.rel = 'noopener';
    source.textContent = `${record.source_label || '写真・ライセンス'} ↗`;
    source.title = [record.creator, record.license].filter(Boolean).join(' / ');
    gallery.appendChild(source);
  }

  let thumbs = null;
  main.addEventListener('error', () => {
    gallery.remove();
    if (thumbs) thumbs.remove();
    hero.classList.remove('photo-preview-active', 'owner-photo-gallery-active');
    delete document.documentElement.dataset.ownerPhotoGallery;
  });

  hero.prepend(gallery);

  if (photos.length > 1) {
    thumbs = document.createElement('div');
    thumbs.className = 'detail-photo-preview-thumbs detail-owner-photo-thumbs';
    thumbs.setAttribute('aria-label', '大学写真を切り替える');
    photos.forEach((photo, index) => {
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'detail-photo-preview-thumb detail-owner-photo-thumb' + (index === 0 ? ' active' : '');
      button.setAttribute('aria-label', index === 0 ? 'メイン写真を表示' : `写真${index + 1}を表示`);
      const thumb = document.createElement('img');
      thumb.referrerPolicy = 'no-referrer';
      thumb.src = resolveImageUrl(photo.image_url, tokyoBase, 640);
      thumb.alt = '';
      button.appendChild(thumb);
      button.addEventListener('click', () => {
        main.src = resolveImageUrl(photo.image_url, tokyoBase, 1280);
        main.alt = photo.alt || `${universityName}の実景写真`;
        thumbs.querySelectorAll('.detail-owner-photo-thumb').forEach(x => x.classList.toggle('active', x === button));
      });
      thumbs.appendChild(button);
    });
    hero.appendChild(thumbs);
  }

  document.documentElement.dataset.ownerPhotoGallery = String(photos.length);
  document.documentElement.dataset.detailPhotoSource =
    (record.rights_basis === 'photographer_permission' || record._sourceKind === 'owner') ? 'owner' : 'registry';
  return true;
}

async function installDetailHero(universityId, tokyoBase = '../tokyo/') {
  if (!universityId) return null;
  try {
    const map = await loadRegistry(tokyoBase);
    const record = map.get(universityId);
    if (!isValidVerifiedRecord(record)) return null;
    for (let attempt = 0; attempt < 25; attempt++) {
      if (mountHeroGallery(record, tokyoBase)) return record;
      await new Promise(r => setTimeout(r, 80));
    }
  } catch (err) {
    console.error('Regional detail photo load failed', err);
  }
  return null;
}

window.BanTaiUniPhotos = {
  commonsDisplayUrl,
  resolveImageUrl,
  loadRegistry,
  renderCardVisual,
  installDetailHero
};
})();
