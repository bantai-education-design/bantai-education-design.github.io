(function () {
  'use strict';

  const SCENE_W = 1344;
  const SCENE_H = 756;
  const CYCLE_SEC = 12;

  function makeGlowSprite(makeCanvas, rgb) {
    const size = 96;
    const cv = makeCanvas(size, size);
    const ctx = cv.getContext('2d');
    const g = ctx.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
    g.addColorStop(0, 'rgba(' + rgb + ',1)');
    g.addColorStop(0.38, 'rgba(' + rgb + ',0.45)');
    g.addColorStop(1, 'rgba(' + rgb + ',0)');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, size, size);
    return cv;
  }

  function createSportsScene(makeCanvas) {
    const tau = Math.PI * 2;
    const { sin, cos, hypot } = Math;
    const clip = x => Math.max(0, Math.min(1, x));
    const smooth = x => { const u = clip(x); return u * u * (3 - 2 * u); };

    const glowIce = makeGlowSprite(makeCanvas, '135,224,255');
    const glowWhite = makeGlowSprite(makeCanvas, '235,250,255');
    const glowCrimson = makeGlowSprite(makeCanvas, '255,92,64');
    const glowAmber = makeGlowSprite(makeCanvas, '255,196,88');
    const glowGold = makeGlowSprite(makeCanvas, '255,224,138');

    let seed = 20261217;
    const rand = () => ((seed = (Math.imul(1664525, seed) + 1013904223) >>> 0) / 4294967296);

    // 1. Figure Skating spiral curve around the skater (x: 315..645, y: 225..615)
    const skateCtrl = [
      [632, 610], [420, 608], [295, 488], [326, 372],
      [357, 256], [534, 240], [636, 286],
      [684, 308], [662, 232], [588, 198]
    ];
    const skatePts = [];
    let skateLen = 0;
    for (let i = 0; i < skateCtrl.length - 1; i += 3) {
      for (let k = i ? 1 : 0; k <= 90; k++) {
        const t = k / 90, u = 1 - t;
        const x = u * u * u * skateCtrl[i][0] + 3 * u * u * t * skateCtrl[i + 1][0] + 3 * u * t * t * skateCtrl[i + 2][0] + t * t * t * skateCtrl[i + 3][0];
        const y = u * u * u * skateCtrl[i][1] + 3 * u * u * t * skateCtrl[i + 1][1] + 3 * u * t * t * skateCtrl[i + 2][1] + t * t * t * skateCtrl[i + 3][1];
        const prev = skatePts[skatePts.length - 1];
        if (prev) skateLen += hypot(x - prev.x, y - prev.y);
        skatePts.push({ x, y, len: skateLen });
      }
    }
    function samplePath(pts, total, u) {
      const target = total * clip(u);
      let lo = 0, hi = pts.length - 1;
      while (hi - lo > 1) {
        const mid = (lo + hi) >> 1;
        if (pts[mid].len < target) lo = mid; else hi = mid;
      }
      const A = pts[lo], B = pts[hi];
      const f = (target - A.len) / Math.max(0.001, B.len - A.len);
      return [A.x + (B.x - A.x) * f, A.y + (B.y - A.y) * f];
    }

    // 2. Ekiden tasuki & road curve (from foreground road stripe through crimson tasuki toward Mt. Fuji dawn)
    const ekidenCtrl = [
      [560, 742], [650, 620], [724, 518], [786, 392],
      [818, 330], [832, 376], [858, 332],
      [884, 288], [866, 232], [892, 184]
    ];
    const ekidenPts = [];
    let ekidenLen = 0;
    for (let i = 0; i < ekidenCtrl.length - 1; i += 3) {
      for (let k = i ? 1 : 0; k <= 80; k++) {
        const t = k / 80, u = 1 - t;
        const x = u * u * u * ekidenCtrl[i][0] + 3 * u * u * t * ekidenCtrl[i + 1][0] + 3 * u * t * t * ekidenCtrl[i + 2][0] + t * t * t * ekidenCtrl[i + 3][0];
        const y = u * u * u * ekidenCtrl[i][1] + 3 * u * u * t * ekidenCtrl[i + 1][1] + 3 * u * t * t * ekidenCtrl[i + 2][1] + t * t * t * ekidenCtrl[i + 3][1];
        const prev = ekidenPts[ekidenPts.length - 1];
        if (prev) ekidenLen += hypot(x - prev.x, y - prev.y);
        ekidenPts.push({ x, y, len: ekidenLen });
      }
    }

    const iceCrystals = Array.from({ length: 34 }, () => [rand(), rand(), rand(), rand()]);
    const speedLines = Array.from({ length: 16 }, () => [rand(), rand(), rand(), rand()]);
    const saltGrains = Array.from({ length: 44 }, () => [rand(), rand(), rand(), rand()]);

    function drawGlow(c, sprite, x, y, r, alpha) {
      if (alpha <= 0.01) return;
      c.save();
      c.globalAlpha = alpha;
      c.drawImage(sprite, x - r, y - r, r * 2, r * 2);
      c.restore();
    }

    function drawStar(c, x, y, r, alpha, color) {
      if (alpha <= 0.02) return;
      c.save();
      c.translate(x, y);
      c.globalAlpha = alpha;
      c.beginPath();
      for (let k = 0; k < 8; k++) {
        const a = (tau * k) / 8;
        const d = k % 2 ? r * 0.18 : r;
        if (k === 0) c.moveTo(d * cos(a), d * sin(a));
        else c.lineTo(d * cos(a), d * sin(a));
      }
      c.closePath();
      c.fillStyle = color;
      c.fill();
      c.restore();
    }

    function spotlightWeight(time, index, lockedSport) {
      if (lockedSport) {
        const map = { figure: 0, ekiden: 1, sumo: 2 };
        return map[lockedSport] === index ? 1 : 0.28;
      }
      const slot = ((time % CYCLE_SEC) / CYCLE_SEC) * 3;
      let dist = Math.abs(slot - (index + 0.5));
      dist = Math.min(dist, 3 - dist);
      return 0.34 + 0.66 * (1 - smooth(dist / 0.85));
    }

    function activeSportKey(time, lockedSport) {
      if (lockedSport) return lockedSport;
      const idx = Math.floor(((time % CYCLE_SEC) / CYCLE_SEC) * 3) % 3;
      return ['figure', 'ekiden', 'sumo'][idx];
    }

    function paint(c, time, lockedSport) {
      const phase = ((time % CYCLE_SEC) / CYCLE_SEC) * tau;
      const wFigure = spotlightWeight(time, 0, lockedSport);
      const wEkiden = spotlightWeight(time, 1, lockedSport);
      const wSumo = spotlightWeight(time, 2, lockedSport);

      c.save();
      c.globalCompositeOperation = 'screen';

      // === ZONE 1: FIGURE SKATING (Ice Blade Ribbon, Crystal Spray & Cool Arena Beams) ===
      drawGlow(c, glowIce, 392, 168, 220, (0.10 + 0.06 * sin(phase * 2)) * wFigure);
      drawGlow(c, glowIce, 470, 490, 210, (0.12 + 0.08 * cos(phase * 2)) * wFigure);

      // Sweeping ice-edge light arc
      const sProg = (time * 0.42) % 1;
      const headU = clip(sProg * 1.18);
      const tailLen = 0.34;
      let prevPt = samplePath(skatePts, skateLen, headU - tailLen);
      for (let j = 1; j <= 28; j++) {
        const k = j / 28;
        const u = headU - tailLen * (1 - k);
        const pt = samplePath(skatePts, skateLen, u);
        if (u > 0 && u <= 1) {
          c.beginPath();
          c.moveTo(prevPt[0], prevPt[1]);
          c.lineTo(pt[0], pt[1]);
          c.lineWidth = (0.9 + 3.4 * k) * (0.7 + 0.4 * wFigure);
          c.strokeStyle = j > 22 ? '#e8fbff' : '#7dd3fc';
          c.globalAlpha = k * k * (0.35 + 0.58 * wFigure);
          c.stroke();
          if (j % 5 === 0) {
            const sp = (1 - k) * 20;
            drawStar(c, pt[0] + sp * cos(j + phase * 3), pt[1] + sp * sin(j * 1.7), 3 + 4 * k, k * 0.75 * wFigure, '#e0f7ff');
          }
        }
        prevPt = pt;
      }
      if (headU > 0.03 && headU < 0.99) {
        const tip = samplePath(skatePts, skateLen, headU);
        drawGlow(c, glowWhite, tip[0], tip[1], 44, 0.75 * wFigure);
        drawStar(c, tip[0], tip[1], 11 + 4 * wFigure, 0.9 * wFigure, '#ffffff');
      }

      // Floating diamond ice spray crystals
      for (let i = 0; i < iceCrystals.length; i++) {
        const [a, b, d, e] = iceCrystals[i];
        const u = (time * (0.14 + 0.16 * d) + b) % 1;
        const base = samplePath(skatePts, skateLen, (a * 0.85 + u * 0.22) % 1);
        const x = base[0] + (e - 0.5) * 95 + sin(phase * 3 + i) * 12;
        const y = base[1] - u * 75 + (d - 0.5) * 40;
        const alpha = sin(u * Math.PI) * (0.28 + 0.62 * wFigure);
        if (i % 4 === 0) {
          drawStar(c, x, y, 4 + 6 * d, alpha, '#dff8ff');
        } else {
          c.globalAlpha = alpha;
          c.fillStyle = '#bae6fd';
          c.beginPath();
          c.arc(x, y, 1.1 + 2.2 * d, 0, tau);
          c.fill();
        }
      }

      // === ZONE 2: EKIDEN (Crimson Tasuki Pulse, Road Speed Lines & Mt. Fuji Dawn Glow) ===
      // Sunrise breath over Mt. Fuji
      drawGlow(c, glowAmber, 892, 198, 250, (0.10 + 0.08 * sin(phase)) * (0.5 + 0.5 * wEkiden));
      // Crimson tasuki handoff energy pulse at [786, 388]
      const tasukiPulse = 0.5 + 0.5 * sin(time * 4.2);
      drawGlow(c, glowCrimson, 786, 388, 68 + 26 * tasukiPulse, (0.28 + 0.44 * wEkiden));
      drawGlow(c, glowGold, 786, 388, 34 + 12 * tasukiPulse, (0.32 + 0.48 * wEkiden));

      // Flowing crimson-gold relay energy ribbon along road -> tasuki
      const eProg = (time * 0.55) % 1;
      const eHead = clip(eProg * 1.2);
      const eTail = 0.30;
      let ePrev = samplePath(ekidenPts, ekidenLen, eHead - eTail);
      for (let j = 1; j <= 24; j++) {
        const k = j / 24;
        const u = eHead - eTail * (1 - k);
        const pt = samplePath(ekidenPts, ekidenLen, u);
        if (u > 0 && u <= 0.88) {
          c.beginPath();
          c.moveTo(ePrev[0], ePrev[1]);
          c.lineTo(pt[0], pt[1]);
          c.lineWidth = (1.0 + 3.2 * k) * (0.7 + 0.4 * wEkiden);
          c.strokeStyle = j > 18 ? '#ffd166' : '#ff5e3a';
          c.globalAlpha = k * k * (0.30 + 0.58 * wEkiden);
          c.stroke();
        }
        ePrev = pt;
      }

      // Diagonal sprint speed lines along the road perspective
      for (let i = 0; i < speedLines.length; i++) {
        const [a, b, d, e] = speedLines[i];
        const u = (time * (0.75 + 0.65 * d) + b) % 1;
        const x0 = 510 + a * 260;
        const y0 = 745 - a * 85;
        const x1 = 720 + e * 165;
        const y1 = 430 + e * 95;
        const p0 = clip(u - 0.16 - 0.10 * d);
        const p1 = clip(u);
        if (p1 > p0) {
          c.beginPath();
          c.moveTo(x0 + (x1 - x0) * p0, y0 + (y1 - y0) * p0);
          c.lineTo(x0 + (x1 - x0) * p1, y0 + (y1 - y0) * p1);
          c.lineWidth = 1.1 + 1.6 * d;
          c.strokeStyle = i % 3 === 0 ? '#ff784f' : '#ffe09e';
          c.globalAlpha = sin(u * Math.PI) * (0.20 + 0.52 * wEkiden);
          c.stroke();
        }
      }

      // === ZONE 3: GRAND SUMO (Tachiai Shockwave Rings, Overhead Beams & Rising Salt/Gold Dust) ===
      // Overhead arena spotlight breath
      drawGlow(c, glowGold, 1135, 90, 260, (0.12 + 0.08 * cos(phase * 2)) * (0.55 + 0.45 * wSumo));
      drawGlow(c, glowAmber, 1118, 392, 135, (0.14 + 0.22 * wSumo));

      // Expanding Tachiai shockwave rings (both at clash center and perspective clay dohyo)
      for (let rIdx = 0; rIdx < 2; rIdx++) {
        const wave = ((time * 0.48) + rIdx * 0.5) % 1;
        const fade = (1 - wave) * smooth(wave / 0.12);
        // Perspective clay ring shockwave on dohyo [1115, 626]
        c.save();
        c.translate(1115, 626);
        c.scale(1, 0.26);
        c.beginPath();
        c.arc(0, 0, 55 + wave * 210, 0, tau);
        c.lineWidth = 2.6 + (1 - wave) * 3.5;
        c.strokeStyle = rIdx === 0 ? '#ffd27d' : '#ff8c5a';
        c.globalAlpha = fade * (0.22 + 0.56 * wSumo);
        c.stroke();
        c.restore();

        // Subtle upper clash shockwave aura around [1118, 386]
        c.beginPath();
        c.arc(1118, 386, 26 + wave * 125, 0, tau);
        c.lineWidth = 1.6 + (1 - wave) * 2.2;
        c.strokeStyle = '#ffe4a3';
        c.globalAlpha = fade * (0.14 + 0.40 * wSumo);
        c.stroke();
      }

      // Swirling purification salt crystals & golden dohyo dust rising into spotlight beams
      for (let i = 0; i < saltGrains.length; i++) {
        const [a, b, d, e] = saltGrains[i];
        const u = (time * (0.16 + 0.18 * d) + b) % 1;
        const spread = 45 + u * 165;
        const x = 1125 + (a - 0.44) * spread * 1.45 + sin(phase * 2 + e * tau) * 16;
        const y = 590 - u * 470 + (e - 0.5) * 55;
        const alpha = sin(u * Math.PI) * (0.26 + 0.62 * wSumo);
        c.globalAlpha = alpha;
        c.fillStyle = i % 3 === 0 ? '#fffdf7' : '#ffd584';
        c.beginPath();
        c.arc(x, y, 1.0 + 2.5 * d, 0, tau);
        c.fill();
      }

      c.restore();
      return activeSportKey(time, lockedSport);
    }

    return { paint, activeSportKey };
  }

  const hero = document.querySelector('.sports-stage-hero');
  if (!hero) return;
  const art = hero.querySelector('.sports-stage-art');
  const layer = hero.querySelector('.sports-stage-canvas');
  const control = hero.querySelector('.sports-motion-toggle');
  const pills = Array.from(hero.querySelectorAll('[data-hero-sport]'));
  if (!art || !layer || !control) return;

  const context = layer.getContext('2d');
  if (!context) return;

  const preference = matchMedia('(prefers-reduced-motion: reduce)');
  const storageKey = 'bantai.sports.motion.v1';
  let paused = preference.matches;
  try {
    if (localStorage.getItem(storageKey) === 'paused') paused = true;
  } catch (e) {}

  let visible = true;
  let initialized = false;
  let readyToAnimate = false;
  let started = false;
  let frame = null;
  let last = null;
  let elapsed = 1600;
  let lockedSport = null;
  let scene = null;
  let scale = 1, ox = 0, oy = 0;
  let lastPillKey = '';

  function syncPills(activeKey) {
    if (activeKey === lastPillKey) return;
    lastPillKey = activeKey;
    pills.forEach(p => {
      p.classList.toggle('is-spotlight', Boolean(activeKey) && p.dataset.heroSport === activeKey);
    });
  }

  function fit() {
    const width = layer.clientWidth;
    const height = layer.clientHeight;
    if (!width || !height) return;
    const ratio = Math.min(1.6, window.devicePixelRatio || 1, 1600 / width);
    layer.width = Math.round(width * ratio);
    layer.height = Math.round(height * ratio);
    const pos = getComputedStyle(art).objectPosition.split(' ').map(v => parseFloat(v) / 100);
    const px = Number.isFinite(pos[0]) ? pos[0] : 0.62;
    const py = Number.isFinite(pos[1]) ? pos[1] : 0.5;
    const zoom = Math.max(width / SCENE_W, height / SCENE_H);
    scale = ratio * zoom;
    ox = ratio * (width - SCENE_W * zoom) * px;
    oy = ratio * (height - SCENE_H * zoom) * py;
    if (started && scene) draw();
  }

  function draw() {
    context.resetTransform();
    context.clearRect(0, 0, layer.width, layer.height);
    context.setTransform(scale, 0, 0, scale, ox, oy);
    const key = scene.paint(context, elapsed / 1000, lockedSport);
    syncPills(paused ? (lockedSport || '') : key);
  }

  function tick(now) {
    if (last === null) last = now;
    if (now - last >= 32) {
      elapsed += Math.min(80, now - last);
      last = now;
      draw();
    }
    frame = requestAnimationFrame(tick);
  }

  function refresh() {
    if (frame !== null) {
      cancelAnimationFrame(frame);
      frame = null;
    }
    last = null;
    control.dataset.mode = paused ? 'paused' : 'playing';
    const label = control.querySelector('span');
    if (label) label.textContent = paused ? '動きを再生' : '動きを止める';
    hero.classList.toggle('is-motion-paused', paused);

    if (paused) {
      if (started) {
        context.resetTransform();
        context.clearRect(0, 0, layer.width, layer.height);
      }
      syncPills(lockedSport || '');
      return;
    }
    if (document.hidden || !visible || !readyToAnimate) return;
    if (!scene) {
      scene = createSportsScene((w, h) => {
        const cv = document.createElement('canvas');
        cv.width = w;
        cv.height = h;
        return cv;
      });
      fit();
    }
    if (!started) {
      started = true;
      draw();
    }
    frame = requestAnimationFrame(tick);
  }

  function setup() {
    if (!art.naturalWidth || initialized) return;
    initialized = true;
    control.hidden = false;

    control.addEventListener('click', () => {
      paused = !paused;
      try {
        localStorage.setItem(storageKey, paused ? 'paused' : 'play');
      } catch (e) {}
      refresh();
    });

    pills.forEach(p => {
      const sport = p.dataset.heroSport;
      p.addEventListener('mouseenter', () => { lockedSport = sport; if (started && !paused) draw(); else syncPills(sport); });
      p.addEventListener('mouseleave', () => { lockedSport = null; if (started && !paused) draw(); else syncPills(''); });
      p.addEventListener('focus', () => { lockedSport = sport; if (started && !paused) draw(); else syncPills(sport); });
      p.addEventListener('blur', () => { lockedSport = null; if (started && !paused) draw(); else syncPills(''); });
    });

    if (preference.addEventListener) {
      preference.addEventListener('change', event => {
        if (event.matches) {
          paused = true;
          refresh();
        }
      });
    }
    window.addEventListener('resize', fit, { passive: true });
    if ('ResizeObserver' in window) new ResizeObserver(fit).observe(layer);
    document.addEventListener('visibilitychange', refresh);
    if ('IntersectionObserver' in window) {
      const io = new IntersectionObserver(([entry]) => {
        visible = entry.isIntersecting;
        refresh();
      });
      io.observe(hero);
    }

    // Prioritize static hero paint first; start animated foreground layer after load + idle.
    const schedule = () => requestAnimationFrame(() => requestAnimationFrame(() => {
      const begin = () => { readyToAnimate = true; refresh(); };
      if ('requestIdleCallback' in window) window.requestIdleCallback(begin, { timeout: 1000 });
      else setTimeout(begin, 180);
    }));
    if (document.readyState === 'complete') schedule();
    else window.addEventListener('load', schedule, { once: true });
    refresh();
  }

  if (art.complete && art.naturalWidth) setup();
  else art.addEventListener('load', setup, { once: true });
})();
