/* Write text in Em's handwriting: each letter picks one of her three versions at random.
   write(text, {size, seed}) returns an SVG string; size = x-height in px. */
function ucWrite(G, text, opt = {}) {
  const size = opt.size || 30, track = opt.track ?? 0.0, space = opt.space ?? 0.5;
  let seed = opt.seed ?? Math.floor(Math.random() * 1e9);
  const rand = () => { seed = (seed * 16807 + 11) % 2147483647; return seed / 2147483647; };
  let x = 0, parts = [], minTop = 0, maxBot = 0, last = null;
  for (const ch of text.toLowerCase()) {
    if (ch === ' ') { x += space; last = null; continue; }
    const vs = G.glyphs[ch]; if (!vs) { x += space * 0.6; continue; }
    let k = Math.floor(rand() * vs.length); if (vs.length > 1 && k === last) k = (k + 1) % vs.length;  // avoid twin letters
    last = k;
    const g = vs[k], dy = (rand() - 0.5) * 0.08;                                  // a little baseline wobble
    parts.push(`<svg x="${(x * size).toFixed(1)}" y="${((g.top + dy) * size).toFixed(1)}" width="${(g.w * size).toFixed(1)}" height="${(g.h * size).toFixed(1)}" viewBox="${g.vb}" overflow="visible">${g.g}</svg>`);
    minTop = Math.min(minTop, g.top); maxBot = Math.max(maxBot, g.top + g.h);
    x += g.w + track;
  }
  const W = x * size, T = minTop * size, H = (maxBot - minTop) * size;
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 ${T.toFixed(1)} ${W.toFixed(1)} ${H.toFixed(1)}" width="${W.toFixed(0)}" height="${H.toFixed(0)}" fill="${opt.ink || G.ink}">${parts.join('')}</svg>`;
}
