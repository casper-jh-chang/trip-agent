/* trip-agent page acceptance checks.
 * Runs inside the built page (site/index.html or the deployed URL).
 * - With node: `trip qa <trip_dir>` (tripkit/qa/run_qa.mjs) injects this file at several window sizes.
 * - Without node: paste this whole file into your agent's browser console / JS tool, then run
 *   `await window.__tripQA()` and read the returned report.
 * Every check here is a rule the Xiamen build was corrected on (see docs/RULES.md).
 */
window.__tripQA = async function (opts = {}) {
  const wait = ms => new Promise(r => setTimeout(r, ms));
  const settle = opts.settle || 3200;
  const out = { size: `${innerWidth}x${innerHeight}`, checks: [] };
  const add = (name, ok, detail) => out.checks.push({ name, ok: !!ok, detail });
  const R = el => el.getBoundingClientRect();
  const overlap = (a, b) => a.width && b.width && a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom;
  const mobile = innerWidth <= 760;
  const go = async h => { if (location.hash !== h) { location.hash = h; await wait(settle); } };
  // background tabs throttle animation frames: animated steps then need much longer to finish
  const fps = await new Promise(r => { let n = 0; const t0 = performance.now(); const f = () => { n++; performance.now() - t0 < 400 ? requestAnimationFrame(f) : r(n / 0.4); }; requestAnimationFrame(f); });
  const slow = fps < 20, anim = ms => wait(slow ? ms * 5 : ms);
  out.fps = Math.round(fps);

  // ---- cover ----
  await go('#cover');
  const base = R(document.getElementById('base'));
  add('cover: map fills the viewport', base.left <= 0.5 && base.top <= 0.5 && base.right >= innerWidth - 0.5, `${Math.round(base.left)},${Math.round(base.top)},${Math.round(base.right)}`);
  add('no horizontal scroll', document.documentElement.scrollWidth <= innerWidth + 1, document.documentElement.scrollWidth);
  const q = s => document.querySelector(s);
  if (q('.pager') && q('.osm')) add('pager does not cover the map credit', !overlap(R(q('.pager')), R(q('.osm'))));
  if (q('.pager') && q('.poster')) add('pager does not cover the cover panel', !overlap(R(q('.pager')), R(q('.poster'))));
  const dateLine = q('.poster .hint');
  if (dateLine) add('cover date line is visible', getComputedStyle(dateLine).opacity !== '0' && getComputedStyle(dateLine).position !== 'fixed', dateLine.textContent);

  // ---- each day ----
  const nDays = document.querySelectorAll('#nav button').length - 2;
  for (let d = 1; d <= nDays; d++) {
    await go('#day' + d);
    const card = R(document.getElementById('card'));
    const pins = [...document.querySelectorAll('.pin')];
    const dots = pins.map(p => R(p.querySelector('b')));
    const inMap = r => r.left >= 0 && r.top >= 0 && r.right <= innerWidth && r.bottom <= innerHeight && (mobile ? r.bottom <= card.top : r.right <= card.left);
    const hidden = pins.filter((p, i) => !inMap(dots[i])).map((p, i) => { const r = R(p.querySelector('b')); return `pin ${p.dataset.n} at ${Math.round(r.x + r.width / 2)},${Math.round(r.y + r.height / 2)}`; });
    add(`day ${d}: all pins visible beside the card`, hidden.length === 0,
      `${dots.length - hidden.length}/${dots.length}` + (hidden.length ? `; hidden: ${hidden.join(', ')}; card ${mobile ? 'top ' + Math.round(card.top) : 'left ' + Math.round(card.left)}` : ''));
    // routes start/end exactly on the pin centres
    let worst = 0;
    for (const g of document.querySelectorAll('#vec .rtg')) {
      const n = +g.dataset.b, path = g.querySelector('path'), L = path.getTotalLength(), M = path.getScreenCTM();
      const end = path.getPointAtLength(L).matrixTransform(M), st = path.getPointAtLength(0).matrixTransform(M);
      const pe = pins.find(e => +e.dataset.n === n), ps = pins.find(e => +e.dataset.n === n - 1);
      if (!pe || !ps) continue;
      const a = R(pe.querySelector('b')), b = R(ps.querySelector('b'));
      worst = Math.max(worst, Math.hypot(a.x + a.width / 2 - end.x, a.y + a.height / 2 - end.y), Math.hypot(b.x + b.width / 2 - st.x, b.y + b.height / 2 - st.y));
    }
    add(`day ${d}: route ends sit on pin centres`, worst < 0.5, worst.toFixed(2) + 'px');
    // hover: only the incoming leg lights up, popup avoids it
    if (!mobile) {
      let wrongLit = 0, covered = 0; const coveredPins = [];
      for (const el of pins) {
        const n = +el.dataset.n;
        el.dispatchEvent(new MouseEvent('mouseover', { bubbles: true }));
        const lit = [...document.querySelectorAll('#vec .rtg.on')].map(g => +g.dataset.b);
        if (lit.some(b => b !== n)) wrongLit++;
        const pr = R(document.getElementById('pop'));
        const g = [...document.querySelectorAll('#vec .rtg')].find(g => +g.dataset.b === n);
        if (g) {
          const path = g.querySelector('path'), L = path.getTotalLength(), M = path.getScreenCTM();
          for (let j = 0; j <= 60; j++) { const p = path.getPointAtLength(L * j / 60).matrixTransform(M); if (p.x > pr.left && p.x < pr.right && p.y > pr.top && p.y < pr.bottom) { covered++; coveredPins.push(`pin ${n} (popup ${Math.round(pr.width)}x${Math.round(pr.height)} at ${Math.round(pr.left)},${Math.round(pr.top)})`); break; } }
        }
        el.dispatchEvent(new MouseEvent('mouseout', { bubbles: true }));
      }
      add(`day ${d}: hover lights only the leg arriving at the pin`, wrongLit === 0, wrongLit + ' pins wrong');
      add(`day ${d}: popup never covers the lit route`, covered === 0, covered + ' pins covered' + (covered ? ': ' + coveredPins.join(', ') : ''));
    }
  }

  // ---- gestures and spot card (day 1) ----
  await go('#day1');
  const h0 = location.hash;
  const mapEl = document.elementFromPoint(mobile ? innerWidth / 2 : 120, mobile ? 200 : innerHeight / 2);
  if (mapEl) mapEl.dispatchEvent(new WheelEvent('wheel', { deltaY: -100, bubbles: true, cancelable: true, clientX: 120, clientY: innerHeight / 2 }));
  await wait(1200);
  add('wheel over the map zooms instead of turning the page', location.hash === h0, location.hash);
  const tile = document.querySelector('.tile[data-k]');
  if (tile) {
    tile.click(); await anim(1200);
    const st = document.getElementById('scStage');
    const fr = R(document.querySelector('.sc-front'));
    add('spot card opens centred', st.classList.contains('on') && Math.abs(fr.left + fr.width / 2 - innerWidth / 2) < 4, `${Math.round(fr.left)}..${Math.round(fr.right)}`);
    const hero = R(document.querySelector('.sc-hero'));
    add('spot card model takes about 30% of the card', Math.abs(hero.height / fr.height - 0.3) < 0.05, (hero.height / fr.height).toFixed(2));
    document.querySelector('.sc-hero').dispatchEvent(new WheelEvent('wheel', { deltaX: 90, bubbles: true, cancelable: true }));
    document.getElementById('scClose').dispatchEvent(new KeyboardEvent('keydown', { key: 'ArrowRight', bubbles: true }));
    await wait(1500);
    add('spot card blocks page turns while open', location.hash === h0, location.hash);
    // close: card fades out while the tile fades back in (no pop)
    const flip = document.getElementById('scFlip'); const samples = [];
    const iv = setInterval(() => samples.push([+getComputedStyle(flip).opacity, +getComputedStyle(tile).opacity]), 50);
    document.getElementById('scClose').click(); await anim(1000); clearInterval(iv);
    const mid = samples.filter(s => s[0] > 0.05 && s[0] < 0.95 && s[1] > 0.05 && s[1] < 0.95).length;
    if (slow) add('spot card closes with a cross-fade into its tile (skipped: page runs in background, bring the window to front)', true, `${Math.round(fps)} fps`);
    else add('spot card closes with a cross-fade into its tile', mid >= 1, `${mid} cross-fade samples of ${samples.length}`);
  }
  out.ok = out.checks.every(c => c.ok);
  return out;
};
