/* undercurrent.ink: the explorable river.
   Level 0: the whole river. Hover a colour band and its theme name writes itself in Em's handwriting.
   Level 1: zoomed into a theme. The band splits into topic streams, which write their names on hover.
   Level 2: zoomed into a topic. Each poster is a knot tied in one strand; hover or tap for a preview.
   Scroll or pinch to zoom, drag to wander, search with the magnifier, or open the full list.
   World frame: U along the flow (0..1440), V across (-60..960). Wide screens flow left to right,
   tall screens top to bottom. */
(function () {
  const DATA = window.UC_DATA, G = window.UC_GLYPHS;
  const U = 1440, V = 900, V0 = -60, V1 = 960;
  const canvas = document.getElementById('river'), ctx = canvas.getContext('2d');
  const stage = document.getElementById('stage');
  const preview = document.getElementById('preview');
  const crumbs = document.getElementById('crumbs');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // ---------- geometry ----------
  let seed = 7;
  const rand = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
  const smooth = (a, b, t) => { t = Math.min(Math.max((t - a) / (b - a), 0), 1); return t * t * (3 - 2 * t); };
  const centre = u => 470 + 70 * Math.sin(u / 260 + 0.6) + 30 * Math.sin(u / 97);
  const spread = u => { const s = u / U; return 1 - 0.9 * smooth(0.05, 0.6, s) + 1.15 * smooth(0.7, 1.02, s); };
  // a strand's path across the river: its lane, a slow meander, and (for some strands) a long twist across its neighbours
  const strandV = (v0, ph, amp, u, tw = 0, tl = 200, ph2 = 0) => {
    const s = spread(u);
    return centre(u) + (v0 - centre(0)) * s + (Math.sin(u / 140 + ph) * 0.6 + Math.sin(u / 53 + ph * 2.3 + v0 / 70) * 0.4) * amp * (0.25 + s)
      + tw * Math.sin(u / tl + ph2) * (0.35 + s);
  };
  const sv = (s, u) => strandV(s.v0, s.ph, s.amp, u, s.tw, s.tl, s.ph2);
  const toV0 = (u, v) => centre(0) + (v - centre(u)) / spread(u);     // which strand position a point sits on
  const themes = DATA.themes, nT = themes.length, bandH = (V1 - V0) / nT;
  const bandOf = v0 => Math.min(Math.max(Math.floor((v0 - V0) / bandH), 0), nT - 1);
  const topicOf = (t, v0) => { const n = themes[t].topics.length; return Math.min(Math.max(Math.floor(((v0 - V0) / bandH - t) * n), 0), n - 1); };

  // fewer, inkier strands (Em, 15 Dec 2026): each is drawn like a pen line, with a slight hand wobble and a second,
  // thinner pass that drifts in and out of the first, so up close it looks sketched rather than ruled
  const WIDTHS = [0.8, 1.0, 1.3, 1.7, 2.3], N = 210, SEG = 90, strands = [];
  function inkPath(f) {                                          // f(u) -> v; returns the whole path and short culling pieces
    const path = new Path2D(), segs = []; let pu = -20, pv = f(pu), seg = null; path.moveTo(pu, pv);
    for (let u = -16; u <= U + 30; u += 4) {
      const v = f(u), mx = (pu + u) / 2, my = (pv + v) / 2;
      path.quadraticCurveTo(pu, pv, mx, my);
      if (!seg || u - seg.u0 >= SEG) {
        if (seg) { seg.path.quadraticCurveTo(pu, pv, mx, my); seg.u1 = mx; seg.v0 = Math.min(seg.v0, pv, my); seg.v1 = Math.max(seg.v1, pv, my); }
        seg = { path: new Path2D(), u0: mx, u1: mx, v0: Math.min(pv, my), v1: Math.max(pv, my) }; seg.path.moveTo(mx, my); segs.push(seg);
      } else { seg.path.quadraticCurveTo(pu, pv, mx, my); seg.v0 = Math.min(seg.v0, pv, my); seg.v1 = Math.max(seg.v1, pv, my); seg.u1 = mx; }
      pu = u; pv = v;
    }
    return { path, segs };
  }
  for (let i = 0; i < N; i++) {
    const v0 = V0 + (V1 - V0) * (i + rand()) / N, t = bandOf(v0), twisty = rand() < 0.3;
    const s = { v0, t, k: topicOf(t, v0), ink: themes[t].inks[(r => r < 0.3 ? 1 : r < 0.8 ? 0 : 2)(rand())], ph: rand() * 6.28, amp: 6 + rand() * 20,
                tw: twisty ? 18 + rand() * 40 : 2 + rand() * 6, tl: 110 + rand() * 200, ph2: rand() * 6.28,
                w: WIDTHS[Math.floor(rand() * WIDTHS.length)], op: 0.45 + rand() * 0.45 };
    const j1 = rand() * 6.28, j2 = rand() * 6.28, hand = u => 0.35 * Math.sin(u / 9 + j1) + 0.25 * Math.sin(u / 23 + j2);   // hand wobble
    const drift = u => 0.7 * Math.sin(u / 41 + j2) + 0.4 * Math.sin(u / 17 + j1);                                          // second pass wanders
    Object.assign(s, inkPath(u => sv(s, u) + hand(u)));
    s.re = inkPath(u => sv(s, u) + hand(u) + drift(u));
    const pp = rand() * 6.28, pf = 60 + rand() * 90;                        // pen pressure: swells and thins along the stroke
    for (const P of [s, s.re]) P.segs.forEach(g => { const m = (g.u0 + g.u1) / 2; g.pw = 0.55 + 0.45 * (1 + Math.sin(m / pf + pp)) * 0.5 + 0.35 * Math.max(0, Math.sin(m / 23 + pp * 3)); });
    strands.push(s);
  }

  // how far the strands actually reach at each point along the river (for keeping the title on bare paper)
  const EXT = [];
  for (let u = -20; u <= U + 30; u += 8) { let lo = Infinity, hi = -Infinity; for (const s of strands) { const v = sv(s, u); if (v < lo) lo = v; if (v > hi) hi = v; } EXT.push([lo, hi]); }

  // posters become knots: one strand in their topic stream, spaced along the upstream reach
  const posters = DATA.posters.map(p => ({ ...p, t: themes.findIndex(th => th.id === p.theme) }));
  posters.forEach(p => {
    const th = themes[p.t]; p.k = th.topics.findIndex(tp => tp.id === p.topic);
    const mates = posters.filter(q => q.theme === p.theme && q.topic === p.topic), i = mates.indexOf(p);
    const pool = strands.filter(s => s.t === p.t && s.k === p.k);
    const s = pool[Math.floor((i + 0.5) / (mates.length + 0.0) * pool.length * 0.8 + pool.length * 0.1)] || pool[0];
    p.u = 150 + i * 120 + (p.t % 2) * 40; p.s = s; p.v = sv(s, p.u);
  });

  // ---------- Em's glyphs as canvas paths (potrace outlines: translate(0,H) scale(.1,-.1) inside a w x h box) ----------
  const GL = {};
  for (const [ch, vs] of Object.entries(G.glyphs)) GL[ch] = vs.map(g => {
    const [, , vw, vh] = g.vb.split(' ').map(Number);
    const m = g.g.match(/translate\(([-\d.]+),([-\d.]+)\)\s*scale\(([-\d.]+),([-\d.]+)\)/);
    const paths = [...g.g.matchAll(/ d="([^"]+)"/g)].map(x => new Path2D(x[1]));
    return { ...g, vw, vh, tx: +m[1], ty: +m[2], sx: +m[3], sy: +m[4], paths };
  });

  // ---------- camera: screen = z * base(u, v) + (tx, ty) ----------
  let W, H, portrait, ax, ay, z = 1, tx = 0, ty = 0, dpr = 1, TOP = 0;     // TOP: paper band above the river on phones, for the title
  const base = (u, v) => portrait ? [(v - V0) * ax, u * ay + TOP] : [u * ax, (v - 0) * ay];
  const toScreen = (u, v) => { const [x, y] = base(u, v); return [x * z + tx, y * z + ty]; };
  const toWorld = (x, y) => { const bx = (x - tx) / z, by = (y - ty) / z; return portrait ? [(by - TOP) / ay, bx / ax + V0] : [bx / ax, by / ay]; };
  function resize() {
    W = stage.clientWidth; H = stage.clientHeight; portrait = H > W * 1.1;
    TOP = portrait ? Math.round(H * 0.15) : 0;
    ax = portrait ? W / (V1 - V0) : W / U; ay = portrait ? (H - TOP) / U : H / V;
    dpr = Math.min(devicePixelRatio || 1, 2);
    canvas.width = W * dpr; canvas.height = H * dpr; canvas.style.width = W + 'px'; canvas.style.height = H + 'px';
    clamp(); placeMasthead(); redraw();
  }
  // put the title in the widest stretch of bare paper beside the river (never on the strands)
  const mast = document.querySelector('.masthead'); let mastAt = null;
  function placeMasthead() {
    if (!mast) return;
    const halfH = portrait ? 0.13 * H : 0.09 * H;                         // rough half-height the title needs
    let best = null;
    for (let u = 0.05 * U; u <= 0.92 * U; u += 8) {
      const edge = (uu, side) => {                                          // outer edge of the real strands in screen px
        const i = Math.min(Math.max(Math.round((uu + 20) / 8), 0), EXT.length - 1), v = (side < 0 ? EXT[i][0] - 24 : EXT[i][1] + 24);
        return portrait ? (v - V0) * ax : v * ay;
      };
      // the gap must hold for the whole height of the title, so take the tightest edge across it
      const span = portrait ? halfH / ay : (0.16 * W) / ax;
      let lo = Infinity, hi = -Infinity;
      for (let d = -span; d <= span; d += span / 4) { lo = Math.min(lo, edge(u + d, -1)); hi = Math.max(hi, edge(u + d, 1)); }   // tightest gap across the title
      const room = portrait ? W : H;
      for (const [g0, g1] of [[0, lo], [hi, room]]) {
        const g = g1 - g0; if (!best || g > best.g) best = { g, mid: (g0 + g1) / 2, u };
      }
    }
    if (portrait) {                                                       // phones: centred in the paper band above the river, big enough to read
      mast.style.setProperty('--mw', Math.min(W * 0.8, 440) + 'px');
      mastAt = [-(TOP * 0.44) / ay + 40, (W / 2) / ax + V0]; mast.classList.add('narrow'); return;
    }
    // remember where the title sits in the river's own coordinates, so it zooms and pans with the strands
    const w = portrait ? Math.min(best.g * 0.95, W * 0.66) : Math.min(W * 0.3, 420);
    mast.style.setProperty('--mw', w + 'px');
    mastAt = portrait ? [best.u, best.mid / ax + V0] : [best.u, best.mid / ay];
    mast.classList.toggle('narrow', portrait);
  }
  function clamp() {
    z = Math.min(Math.max(z, 1), 16);
    tx = Math.min(Math.max(tx, W * (1 - z)), 0); ty = Math.min(Math.max(ty, H * (1 - z)), 0);
  }
  const level = () => z < 1.8 ? 0 : z < 4.2 ? 1 : 2;

  // ---------- drawing ----------
  let hover = { t: null, k: null, p: null }, focus = { t: null, k: null }, raf = 0;
  const redraw = () => { if (!raf) raf = requestAnimationFrame(draw); };
  // on slow devices, draw every other strand while the river is moving, then the full river once it settles
  // (speed is judged from the gap between frames while moving, which includes the painting itself)
  let cost = 0, last = 0, slow = false, settle = 0, full = false;
  function draw() {
    raf = 0; const t0 = performance.now(), lite = false;   // the river always looks the same (Em: no changes while moving)
    if (!lite && last && t0 - last < 400) { cost = cost ? cost * 0.6 + (t0 - last) * 0.4 : t0 - last; if (cost > 45) slow = true; }
    last = t0;
    if (lite) { clearTimeout(settle); settle = setTimeout(() => { full = true; draw(); full = false; }, 180); }
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, canvas.width, canvas.height);
    const a = portrait ? 0 : ax * z, b = portrait ? ay * z : 0, c = portrait ? ax * z : 0, d = portrait ? 0 : ay * z;
    const e = portrait ? tx - V0 * ax * z : tx, f = ty + TOP * z;
    ctx.setTransform(a * dpr, b * dpr, c * dpr, d * dpr, e * dpr, f * dpr);
    ctx.globalCompositeOperation = 'source-over'; ctx.lineCap = 'round';   // plain blending: much lighter work for phones
    const lw = 1 / (Math.min(ax, ay) * z) * Math.max(0.8, Math.min(1.6, Math.min(W, H) / 700)) * (1 + Math.log2(z) * 0.28);
    const lt = null, lk = null;                                            // no highlighting (Em: calmer without it)
    // visible window in world units (with a margin for line width), used to skip off-screen pieces
    const cull = z > 3, [wa, wb] = toWorld(-20, -20), [wc, wd] = toWorld(W + 20, H + 20);
    const cu0 = Math.min(wa, wc), cu1 = Math.max(wa, wc), cv0 = Math.min(wb, wd), cv1 = Math.max(wb, wd);
    if (cull) ctx.lineCap = 'butt';                                     // butt ends so pieces join without dark seams
    for (let i = 0; i < N; i++) {
      const s = strands[i];
      let m = 1;
      if (lt !== null) m = s.t === lt ? (lk !== null && s.t === lt && s.k !== lk ? 0.55 : 1.1) : 0.3;
      ctx.strokeStyle = s.ink;
      for (const [P, a, wm] of [[s, 0.85, 1], [s.re, 0.6, 0.4]]) {           // the main pen line, then the lighter second pass
        if (lite && P === s.re) continue;
        ctx.globalAlpha = Math.min(s.op * m * a, 1); ctx.lineWidth = s.w * wm * lw;
        if (!cull) { ctx.stroke(P.path); continue; }
        for (const g of P.segs) if (g.u1 >= cu0 && g.u0 <= cu1 && g.v1 >= cv0 && g.v0 <= cv1) { ctx.lineWidth = s.w * wm * lw * g.pw; ctx.stroke(g.path); }
      }
    }
    if (portrait) {                                                       // the strands rise softly out of the paper below the title
      ctx.globalCompositeOperation = 'destination-out'; ctx.globalAlpha = 1;
      const g = ctx.createLinearGradient(15, 0, 470, 0);                // a long, eased fade so there is no visible edge
      [[0, 1], [0.12, 0.85], [0.3, 0.55], [0.5, 0.28], [0.7, 0.1], [0.85, 0.03], [1, 0]].forEach(([o, a]) => g.addColorStop(o, `rgba(0,0,0,${a})`));
      ctx.fillStyle = g; ctx.fillRect(-2000, V0 - 2000, 2470, V1 - V0 + 4000);
    }
    ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    drawKnots();
    if (mast && mastAt) {                                                 // the title rides along with the river and fades as you zoom in
      const [mx, my] = toScreen(...mastAt), o = Math.max(0, 1 - (z - 1) / (portrait ? 0.3 : 0.6));
      mast.style.transform = `translate(${mx}px, ${my}px) scale(${z}) translate(-50%, -50%)`;
      mast.style.opacity = o; mast.style.visibility = o > 0 ? 'visible' : 'hidden';
    }
    document.body.classList.toggle('zoomed', z > 1.25);
    crumbs.innerHTML = crumbHTML();
  }

  // ---------- knots: their own canvas, growing and glowing as you zoom in ----------
  const kc = document.getElementById('knots'), kx = kc.getContext('2d');
  let kloop = 0;
  function knotSize() { return 3 + 2.4 * Math.log2(z); }                    // z 2 -> 5.4 px, z 16 -> 12.6 px
  function drawKnots() {
    if (kc.width !== canvas.width) { kc.width = canvas.width; kc.height = canvas.height; kc.style.width = W + 'px'; kc.style.height = H + 'px'; }
    kx.setTransform(dpr, 0, 0, dpr, 0, 0); kx.clearRect(0, 0, W, H);
    const fade = Math.min(Math.max((z - 1.3) / 0.7, 0), 1);               // none on the homepage, fading in as you zoom
    if (fade > 0) {
      const now = performance.now() / 1000;
      for (const p of posters) {
        const [x, y] = toScreen(p.u, p.v); if (x < -80 || y < -80 || x > W + 80 || y > H + 80) continue;
        const live = p.status === 'live', on = hover.p === p || pinned === p;
        const r = knotSize() * (on ? 1.35 : 1), ink = themes[p.t].inks[2], glow = themes[p.t].inks[1];
        const breathe = reduce ? 1 : 1 + 0.18 * Math.sin(now * 2.2 + p.u);
        kx.globalAlpha = fade;
        const R = r * (live ? 5 : 3.2) * breathe, g = kx.createRadialGradient(x, y, 0, x, y, R);
        g.addColorStop(0, glow + (live ? 'ee' : '77')); g.addColorStop(0.35, glow + (live ? '66' : '33')); g.addColorStop(1, glow + '00');
        kx.fillStyle = g; kx.beginPath(); kx.arc(x, y, R, 0, 7); kx.fill();
        // an overhand loop drawn in the strand's ink, with a paper core for posters still to come
        kx.globalAlpha = fade * (live ? 1 : 0.8); kx.strokeStyle = ink; kx.lineWidth = 1 + r / 7; kx.lineCap = 'round';
        kx.beginPath(); kx.ellipse(x, y - r * 0.2, r, r * 0.8, -0.5, 0.3, Math.PI * 2.05); kx.stroke();
        kx.beginPath(); kx.arc(x, y, r * 0.4, 0, 7); kx.fillStyle = live ? ink : '#FFF4E2'; kx.fill(); kx.stroke();
      }
      kx.globalAlpha = 1;
      if (!reduce && !kloop) kloop = requestAnimationFrame(() => { kloop = 0; drawKnots(); });
    }
  }

  // ---------- diving all the way into a knot opens its poster ----------
  let entering = false;
  function enterPoster(p) {
    if (entering) return; entering = true;
    const [x, y] = toScreen(p.u, p.v), el = document.getElementById('portal');
    el.style.setProperty('--x', x + 'px'); el.style.setProperty('--y', y + 'px');
    el.style.setProperty('--bg', p.bg || '#F3EEE3'); el.style.setProperty('--glow', themes[p.t].inks[1]);
    el.innerHTML = `<img src="posters/${p.slug}/thumb.webp" alt="">`; el.hidden = false;
    requestAnimationFrame(() => el.classList.add('open'));
    setTimeout(() => { location.href = 'posters/' + p.slug + '/'; }, reduce ? 0 : 900);
  }
  addEventListener('pageshow', () => { entering = false; const el = document.getElementById('portal'); el.classList.remove('open'); el.hidden = true; });
  // after any zoom: if you have zoomed right into a knot, go through it
  function maybeEnter(fx, fy) {
    if (z < 13) return;
    let best = null, bd = 1e9;
    for (const p of posters) { const [x, y] = toScreen(p.u, p.v), d = Math.hypot(x - fx, y - fy); if (d < bd) { bd = d; best = p; } }
    if (!best || bd > Math.min(W, H) * 0.22) return;
    if (best.status === 'live') enterPoster(best);
    else { pinned = best; hover = { t: best.t, k: best.k, p: best }; showPreview(best, ...toScreen(best.u, best.v)); }
  }

  // ---------- hit testing ----------
  function pick(x, y) {
    const [u, v] = toWorld(x, y), L = level();
    if (z > 1.6) {
      let best = null, bd = Math.max(16, knotSize() * 2.2);
      for (const p of posters) { const [px, py] = toScreen(p.u, p.v), dd = Math.hypot(px - x, py - y); if (dd < bd) { bd = dd; best = p; } }
      if (best) return { t: best.t, k: best.k, p: best };
    }
    const v0 = toV0(u, v); if (v0 < V0 || v0 > V1 || u < -20 || u > U + 30) return { t: null, k: null, p: null };
    const t = bandOf(v0); return { t, k: L >= 1 ? topicOf(t, v0) : null, p: null };
  }

  // ---------- handwriting that writes itself along a strand ----------
  // The label rides one strand downstream from where you point, letter by letter, in paper ink with a soft
  // shadow in the theme's deepest ink so it reads on dense colour and on bare paper alike.
  let lab = null;
  const LABELS = false;   // Em prefers no written labels on the river; the about panel explains it instead
  function setLabel(text, strand, u0, key) {
    if (!LABELS) return;
    if (!text) { if (lab) { lab = null; redraw(); } return; }
    if (lab && lab.key === key) return;
    let sd = key.length * 7 + 3; const r = () => { sd = (sd * 16807 + 11) % 2147483647; return sd / 2147483647; };
    const chosen = []; let last = -1;
    for (const ch of text.toLowerCase()) {
      if (!GL[ch]) { chosen.push(null); continue; }
      let k = Math.floor(r() * GL[ch].length); if (k === last) k = (k + 1) % GL[ch].length; last = k; chosen.push(GL[ch][k]);
    }
    lab = { text, strand, u0, key, chosen, t0: performance.now() };
    tick();
  }
  function tick() { redraw(); if (lab && performance.now() - lab.t0 < 1400) requestAnimationFrame(tick); }
  function drawLabel() {
    if (!lab) return;
    const size = Math.min(26, Math.max(18, Math.min(W, H) / 32)), space = 0.5 * size;
    const s = lab.strand, ink = themes[s.t].inks[2];
    // the strand in screen space from u0 downstream, with cumulative arc length
    const pts = []; let len = 0, prev = null;
    const need = lab.chosen.reduce((a, g) => a + (g ? g.w * size : space), 0) + 20;
    for (let u = lab.u0; u < U + 200 && len < need; u += 1.5) {
      const p = toScreen(u, sv(s, u));
      if (prev) len += Math.hypot(p[0] - prev[0], p[1] - prev[1]);
      pts.push([p[0], p[1], len]); prev = p;
    }
    const at = d => { let i = pts.findIndex(q => q[2] >= d); if (i < 1) i = 1; if (i < 0 || i >= pts.length) i = pts.length - 1;
      const [x0, y0] = pts[i - 1], [x1, y1] = pts[i]; return [x1, y1, Math.atan2(y1 - y0, x1 - x0)]; };
    const n = lab.chosen.length, prog = (performance.now() - lab.t0) / 1100 * n;    // letters written so far
    let d = 0;
    ctx.save(); ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    lab.chosen.forEach((g, i) => {
      if (!g) { d += space; return; }
      const f = Math.min(Math.max(prog - i, 0), 1), gw = g.w * size;
      if (f > 0 && pts.length > 2) {
        let [x, y, ang] = at(d + gw / 2);
        if (Math.abs(ang) > Math.PI / 2 && !portrait) ang += Math.PI;               // never upside down
        ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.translate(-gw / 2, -0.35 * size);   // baseline just above the strand
        ctx.beginPath(); ctx.rect(-2, g.top * size - 4, gw * f + 2, g.h * size + 8); ctx.clip();  // pen reveal, left to right
        ctx.translate(0, g.top * size); ctx.scale(gw / g.vw, (g.h * size) / g.vh);
        ctx.translate(g.tx, g.ty); ctx.scale(g.sx, g.sy);
        ctx.shadowColor = ink; ctx.shadowBlur = 7 * dpr; ctx.fillStyle = '#FFF8EC';
        for (const path of g.paths) ctx.fill(path);
        ctx.shadowBlur = 0; for (const path of g.paths) ctx.fill(path);
        ctx.restore();
      }
      d += gw;
    });
    ctx.restore();
  }
  // nearest strand in a band (and topic) to a point, for the label to ride
  function strandNear(t, k, v0) {
    let best = null, bd = 1e9;
    for (const s of strands) if (s.t === t && (k === null || s.k === k)) { const dd = Math.abs(s.v0 - v0); if (dd < bd) { bd = dd; best = s; } }
    return best;
  }
  const writeLabel = () => setLabel('');

  function showPreview(p, x, y) {
    if (!p) { preview.hidden = true; return; }
    const th = themes[p.t];
    preview.innerHTML = (p.status === 'live'
      ? `<a href="posters/${p.slug}/" data-enter="${p.slug}"><img src="posters/${p.slug}/thumb.webp" alt=""></a>`
      : `<div class="ghost" style="--ink:${th.inks[0]}">soon</div>`)
      + `<div class="pt">${ucWrite(G, p.title, { size: 15 })}</div>`
      + `<div class="pm">${p.number ? 'No. ' + p.number + ' · ' : ''}${th.name} · ${th.topics[p.k].name}${p.status === 'live' ? ' · <a href="posters/' + p.slug + '/">open</a>' : ' · coming soon'}</div>`;
    preview.hidden = false; preview.style.setProperty('--ink', th.inks[0]);
    const w = preview.offsetWidth, h = preview.offsetHeight;
    preview.style.left = Math.min(Math.max(x - w / 2, 12), W - w - 12) + 'px';
    preview.style.top = (y - h - 22 > 60 ? y - h - 22 : Math.min(y + 22, H - h - 12)) + 'px';
  }

  function updateHover(x, y) {
    const h = pick(x, y), L = level();
    if (h.t !== hover.t || h.k !== hover.k || h.p !== hover.p) { hover = h; redraw(); }
    if (h.p) { writeLabel('', 0, 0, ''); showPreview(h.p, ...toScreen(h.p.u, h.p.v)); stage.style.cursor = 'pointer'; return; }
    if (!pinned) preview.hidden = true;
    stage.style.cursor = h.t === null ? 'grab' : 'zoom-in';
    if (h.t === null) { writeLabel('', 0, 0, ''); return; }
    const text = L === 0 ? themes[h.t].name : themes[h.t].topics[h.k].name;
    const [u, v] = toWorld(x, y);
    if (!lab || lab.key !== L + ':' + h.t + ':' + h.k) setLabel(text, strandNear(h.t, L >= 1 ? h.k : null, toV0(u, v)), u + 10 / (Math.min(ax, ay) * z), L + ':' + h.t + ':' + h.k);
  }

  preview.addEventListener('click', e => { const a = e.target.closest('[data-enter]'); if (!a) return; e.preventDefault(); enterPoster(posters.find(q => q.slug === a.dataset.enter)); });

  // ---------- camera moves ----------
  let anim = null;
  function flyTo(z1, cu, cv, done) {
    const [bx, by] = base(cu, cv);
    const z0 = z, x0 = tx, y0 = ty, zEnd = Math.min(Math.max(z1, 1), 16);
    const tx1 = W / 2 - bx * zEnd, ty1 = H / 2 - by * zEnd;
    if (reduce) { z = zEnd; tx = tx1; ty = ty1; clamp(); redraw(); done && done(); return; }
    const t0 = performance.now(), D = zEnd < z0 ? 550 : 750;   // zooming out is quicker cancelAnimationFrame(anim);
    const step = now => {
      const k = Math.min((now - t0) / D, 1), e = k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
      // interpolate zoom geometrically so the move feels even
      z = z0 * Math.pow(zEnd / z0, e); tx = x0 + (tx1 - x0) * e; ty = y0 + (ty1 - y0) * e; clamp(); redraw();
      if (k < 1) anim = requestAnimationFrame(step); else done && done();
    };
    anim = requestAnimationFrame(step);
  }
  // dive into a theme or topic right where it was clicked: centre on that spot and zoom until the
  // stream fills about 70% of the view across the flow
  function fitStream(t, k, uc) {
    const n = themes[t].topics.length, lo = k === null ? t : t + k / n, hi = k === null ? t + 1 : t + (k + 1) / n;
    uc = Math.min(Math.max(uc ?? 350, 0), U);
    const vlo = strandV(V0 + lo * bandH, 0, 0, uc), vhi = strandV(V0 + hi * bandH, 0, 0, uc);
    const [x0, y0] = base(uc, vlo), [x1, y1] = base(uc, vhi);
    const span = Math.max(portrait ? Math.abs(x1 - x0) : Math.abs(y1 - y0), 1);
    const z1 = (portrait ? W : H) * 0.7 / span;
    const zmin = k === null ? 2.2 : 4.6, zmax = k === null ? 6 : 12;
    flyTo(Math.min(Math.max(z1, zmin), zmax), uc, (vlo + vhi) / 2);
    focus = { t, k };
  }
  function flyToPoster(p) {
    pinned = p; focus = { t: p.t, k: p.k }; writeLabel('', 0, 0, '');
    flyTo(Math.max(6, z), p.u, p.v, () => { hover = { t: p.t, k: p.k, p }; redraw(); showPreview(p, ...toScreen(p.u, p.v)); });
  }

  // ---------- breadcrumb ----------
  function crumbHTML() {
    const L = level(), t = focus.t; let h = `<a data-go="home">undercurrent.ink</a>`;
    if (L >= 1 && t !== null) h += ` <span>/</span> <a data-go="t">${themes[t].name}</a>`;
    if (L >= 2 && t !== null && focus.k !== null) h += ` <span>/</span> <a data-go="k">${themes[t].topics[focus.k].name}</a>`;
    return h;
  }
  crumbs.addEventListener('click', e => {
    const g = e.target.dataset.go; if (!g) return; pinned = null; preview.hidden = true;
    if (g === 'home') { focus = { t: null, k: null }; flyTo(1, U / 2, V / 2); }
    const [uc] = toWorld(W / 2, H / 2);
    if (g === 't') fitStream(focus.t, null, uc);
    if (g === 'k') fitStream(focus.t, focus.k, uc);
  });

  // ---------- pointer: hover, drag, wheel, pinch, tap ----------
  let pinned = null; const pts = new Map(); let downAt = null, moved = false, pinch0 = null;
  stage.addEventListener('pointerdown', e => {
    if (e.target.closest('#preview, .ui')) return;
    stage.setPointerCapture(e.pointerId); pts.set(e.pointerId, [e.clientX, e.clientY]);
    downAt = [e.clientX, e.clientY, tx, ty]; moved = false;
    if (pts.size === 2) { const [p, q] = [...pts.values()]; pinch0 = { d: Math.hypot(p[0] - q[0], p[1] - q[1]), z, tx, ty, mx: (p[0] + q[0]) / 2, my: (p[1] + q[1]) / 2 }; }
  });
  stage.addEventListener('pointermove', e => {
    if (pts.has(e.pointerId)) pts.set(e.pointerId, [e.clientX, e.clientY]);
    if (pts.size === 2 && pinch0) {
      const [p, q] = [...pts.values()], k = Math.hypot(p[0] - q[0], p[1] - q[1]) / pinch0.d;
      z = pinch0.z * k; tx = pinch0.mx - (pinch0.mx - pinch0.tx) * k; ty = pinch0.my - (pinch0.my - pinch0.ty) * k; clamp(); redraw(); moved = true; return;
    }
    if (pts.size === 1 && downAt) {
      const dx = e.clientX - downAt[0], dy = e.clientY - downAt[1];
      if (moved || Math.hypot(dx, dy) > 6) { moved = true; tx = downAt[2] + dx; ty = downAt[3] + dy; clamp(); redraw(); stage.style.cursor = 'grabbing'; writeLabel('', 0, 0, ''); return; }
    }
    if (e.pointerType === 'mouse') updateHover(e.clientX, e.clientY);
  });
  stage.addEventListener('pointerup', e => {
    if (pinch0 && pts.size === 2) maybeEnter(pinch0.mx, pinch0.my);
    pts.delete(e.pointerId); if (pts.size < 2) pinch0 = null;
    if (!downAt || moved || e.target.closest('#preview, .ui')) { downAt = null; return; }
    downAt = null; tap(e.clientX, e.clientY, e.pointerType);
  });
  function tap(x, y, kind) {
    const h = pick(x, y), L = level();
    if (h.p) {
      // touch: first tap shows the preview, a tap on the preview opens the poster
      if (kind === 'mouse' && h.p.status === 'live') { enterPoster(h.p); return; }
      pinned = h.p; hover = h; redraw(); showPreview(h.p, ...toScreen(h.p.u, h.p.v)); return;
    }
    pinned = null; preview.hidden = true;
    if (h.t === null) return;
    if (kind !== 'mouse') updateHover(x, y);                     // write the name on touch too
    const [uc] = toWorld(x, y);
    if (L === 0) fitStream(h.t, null, uc); else fitStream(h.t, h.k, uc);
  }
  stage.addEventListener('wheel', e => {
    e.preventDefault(); const k = Math.exp(-Math.max(-120, Math.min(120, e.deltaY * (e.deltaMode === 1 ? 33 : 1))) * 0.004), z0 = z;
    z = z * k; clamp(); const r = z / z0; tx = e.clientX - (e.clientX - tx) * r; ty = e.clientY - (e.clientY - ty) * r; clamp();
    const h = pick(e.clientX, e.clientY); if (h.t !== null) focus = { t: h.t, k: level() >= 1 ? h.k : null };
    redraw(); preview.hidden = !pinned; updateHover(e.clientX, e.clientY);
    if (e.deltaY < 0) maybeEnter(e.clientX, e.clientY);
  }, { passive: false });
  stage.addEventListener('pointerleave', () => { if (!pts.size) { hover = { t: null, k: null, p: null }; writeLabel('', 0, 0, ''); redraw(); } });
  addEventListener('keydown', e => {
    if (e.target.matches('input')) return;
    if (e.key === 'Escape') { pinned = null; preview.hidden = true; const L = level(); if (L === 2 && focus.t !== null) fitStream(focus.t, null, toWorld(W / 2, H / 2)[0]); else { focus = { t: null, k: null }; flyTo(1, U / 2, V / 2); } }
    if (e.key === '/') { e.preventDefault(); openSearch(); }
  });
  document.getElementById('zin').onclick = () => flyTo(z * 2.2, ...toWorld(W / 2, H / 2), () => maybeEnter(W / 2, H / 2));
  document.getElementById('zout').onclick = () => flyTo(z / 2.6, ...toWorld(W / 2, H / 2));

  // ---------- search ----------
  const sbox = document.getElementById('search'), sin = sbox.querySelector('input'), sres = sbox.querySelector('ul');
  function openSearch() { sbox.classList.add('open'); sin.focus(); }
  document.getElementById('sbtn').onclick = () => sbox.classList.contains('open') ? (sbox.classList.remove('open'), sin.value = '', sres.innerHTML = '') : openSearch();
  const hay = p => [p.title, p.number ? 'no. ' + p.number + ' ' + p.number : '', themes[p.t].name, themes[p.t].topics[p.k].name, ...(p.keywords || [])].join(' ').toLowerCase();
  sin.addEventListener('input', () => {
    const q = sin.value.trim().toLowerCase().replace(/^#|^no\.?\s*/, '');
    const hits = q ? posters.filter(p => q.split(/\s+/).every(w => hay(p).includes(w))) : [];
    sres.innerHTML = hits.slice(0, 8).map(p => `<li data-slug="${p.slug}"><b>${p.title}</b> <span>${themes[p.t].name} · ${p.status === 'live' ? 'No. ' + p.number : 'soon'}</span></li>`).join('')
      || (q ? '<li class="none">nothing yet</li>' : '');
  });
  sin.addEventListener('keydown', e => { if (e.key === 'Enter') sres.querySelector('li[data-slug]')?.click(); if (e.key === 'Escape') sbox.classList.remove('open'); });
  sres.addEventListener('click', e => { const li = e.target.closest('li[data-slug]'); if (!li) return; sbox.classList.remove('open'); sres.innerHTML = ''; sin.value = ''; sin.blur(); flyToPoster(posters.find(p => p.slug === li.dataset.slug)); });

  // ---------- all posters list ----------
  const panel = document.getElementById('list'), rows = panel.querySelector('ol');
  let sortBy = 'newest';
  const SORTS = {
    newest: (a, b) => (b.date || '').localeCompare(a.date || '') || a.title.localeCompare(b.title),   // release date; posters still to come go last
    az: (a, b) => a.title.localeCompare(b.title),
    topic: (a, b) => a.t - b.t || a.k - b.k || a.title.localeCompare(b.title),
    colour: (a, b) => (a.hue ?? 0) - (b.hue ?? 0) || a.title.localeCompare(b.title)
  };
  function renderList() {
    rows.innerHTML = posters.slice().sort(SORTS[sortBy]).map(p => {
      const th = themes[p.t];
      return `<li data-slug="${p.slug}" class="${p.status}"><span class="sw" style="background:${p.colour || th.inks[0]}"></span>
        <span class="no">${p.number ? p.number : '··'}</span><span class="ti">${p.title}</span>
        <span class="tp">${th.name} · ${th.topics[p.k].name}</span><span class="st">${p.status === 'live' ? 'open' : 'soon'}</span></li>`;
    }).join('');
    panel.querySelectorAll('[data-sort]').forEach(b => b.classList.toggle('on', b.dataset.sort === sortBy));
  }
  panel.addEventListener('click', e => {
    if (e.target.dataset.sort) { sortBy = e.target.dataset.sort; renderList(); return; }
    if (e.target.closest('.close')) { panel.hidden = true; return; }
    const li = e.target.closest('li[data-slug]'); if (!li) return;
    const p = posters.find(q => q.slug === li.dataset.slug);
    if (p.status === 'live') location.href = 'posters/' + p.slug + '/'; else { panel.hidden = true; flyToPoster(p); }
  });
  document.getElementById('lbtn').onclick = () => { renderList(); about.hidden = true; panel.hidden = !panel.hidden; };

  // ---------- about: what the strands mean ----------
  const about = document.getElementById('about');
  about.querySelector('.key').innerHTML = themes.map(th =>
    `<li><span class="sw" style="background:linear-gradient(90deg,${th.inks.join(',')})"></span><b>${th.name}</b><span class="tp">${th.topics.map(t => t.name).join(', ')}</span></li>`).join('');
  document.getElementById('abtn').onclick = () => { panel.hidden = true; about.hidden = !about.hidden; };
  about.querySelector('.close').onclick = () => { about.hidden = true; };

  new ResizeObserver(resize).observe(stage);
  resize();
})();
