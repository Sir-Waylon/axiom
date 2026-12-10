// Run: node tests/e2e_adapt.mjs   (needs playwright; serves ./site on a local port)
// Drives the real built Apex app: placement check, timing capture, readiness card, question picking.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
const { chromium } = createRequire(import.meta.url)('playwright');
const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '../site');
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.json': 'application/json', '.woff': 'font/woff', '.woff2': 'font/woff2', '.png': 'image/png', '.webmanifest': 'application/json' };
const server = http.createServer((req, res) => {
  let p = decodeURIComponent(new URL(req.url, 'http://x').pathname); if (p.endsWith('/')) p += 'index.html';
  const f = path.join(root, p);
  if (!f.startsWith(root) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end('nf'); }
  res.writeHead(200, { 'content-type': MIME[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(res);
});
await new Promise(r => server.listen(0, r));
const url = `http://localhost:${server.address().port}/app/apex/`;
const browser = await chromium.launch(); const ctx = await browser.newContext({ viewport: { width: 820, height: 1100 }, serviceWorkers: 'block' });
const page = await ctx.newPage(); const errors = [];
page.on('pageerror', e => errors.push(String(e))); page.on('console', m => { if (m.type() === 'error' && !/404/.test(m.text())) errors.push(m.text()); });
let passed = 0; const ok = (n) => { passed++; console.log('ok  ', n); };
try {
  await page.goto(url); await page.waitForFunction(() => typeof AX !== 'undefined' && typeof QS !== 'undefined');
  ok('app loads and the adaptive engine is present');

  /* answer the current question like a student with a given accuracy; waits `wait` ms first so timing is real */
  const answer = (right, wait) => page.evaluate(async ([right, wait]) => {
    const st = Z.steps[Z.i]; if (!st || st.k !== 'try') return 'nonq';
    await new Promise(r => setTimeout(r, wait)); const it = st.it, q = it.q;
    if (q.type === 'mcq') it.sel = [right ? 0 : 1]; else if (q.type === 'multi') it.sel = right ? q.a.slice() : [];
    else if (q.type === 'short') it.val = right ? shortAnswer(q) : '99999.5';
    else if (q.type === 'order') it.seq = right ? q.items.map((_, i) => i) : q.items.map((_, i) => q.items.length - 1 - i);
    else if (q.type === 'match') { it.mp = {}; q.pairs.forEach((_, i) => it.mp[i] = right ? i : (i + 1) % q.pairs.length) }
    else { /* hands-on widgets (slider, angle, chips...) have their own tested input code; force their verdict so the engine path is exercised */
      if (!window.__forced) { window.__forced = true; const o = isOk; isOk = (x) => (window.__force !== undefined && !['mcq', 'multi', 'short', 'order', 'match'].includes(x.q.type)) ? window.__force : o(x) }
      window.__force = !!right }
    resolveIt(it); const done = it.ok === !!right; advance(); return done ? 'ok' : 'mismatch:' + q.id + ':' + q.type;
  }, [right, wait]);

  /* 1. placement check: strong in geometry, weak in algebra; staircase must add follow-ups and stop */
  await page.evaluate(() => { __startDiag() });
  const first = await page.evaluate(() => ({ n: Z.steps.length, kind: Z.kind }));
  assert.equal(first.kind, 'diag'); assert.ok(first.n >= 18 && first.n <= 22, 'initial probes ' + first.n);
  let guard = 0, results = [];
  while (guard++ < 120) {
    const info = await page.evaluate(() => { const s = Z && Z.steps[Z.i]; return s && s.dx ? { t: s.dx.t, probe: s.dx.probe, type: s.it.q.type } : (Z ? 'none' : 'closed') });
    if (info === 'closed' || !(await page.evaluate(() => !!Z && !Z.fin))) break;
    if (info === 'none') { await page.evaluate(() => advance()); continue; }
    const geo = !info.probe; const res = await answer(geo ? Math.random() < .85 : Math.random() < .25, 60);
    if (res === 'nonq') break; results.push(res);
    if (res.startsWith('mismatch')) throw new Error('could not drive question: ' + res);
  }
  const d = await page.evaluate(() => ({ fin: Z ? Z.fin : null, dres: Z && Z.dres, dg: S.dg, dgr: S.dgr, ax: S.ax && Object.keys(S.ax.tops).length, tm: S.ax && Object.keys(S.ax.tm) }));
  assert.ok(d.fin && d.dg, 'diagnostic finished'); assert.ok(Object.keys(d.dres).length >= 18, 'every probed topic scored');
  assert.ok(results.length > 18 && results.length <= 60, 'staircase asked ' + results.length + ' questions in total');
  ok(`placement check finished in ${results.length} questions for ${Object.keys(d.dres).length} topics`);
  const dgr = d.dgr; const geoPlaced = ['bas', 'log', 'par', 'tri', 'quad', 'sim', 'rt', 'cir', 'con', 'area', 'sol', 'crd', 'trn'].filter(t => dgr[t] === 1).length;
  assert.ok(geoPlaced >= 7, 'strong geometry student placed in most geometry topics, got ' + geoPlaced); ok('placement scores follow the answers');

  /* 2. every answered question records real elapsed time */
  await page.evaluate(() => { try { closeSess() } catch (e) { } });
  await page.evaluate(() => startPractice(['bas'], 4));
  const before = await page.evaluate(() => JSON.stringify(S.ax.tops.bas));
  await answer(true, 1500); await answer(false, 400);
  const after = await page.evaluate(() => ({ t: S.ax.tops.bas, ms: S.ax.tm }));
  assert.notEqual(JSON.stringify(after.t), before); assert.ok(after.t.n >= 2); ok('practice answers update the model');
  assert.ok(Object.keys(after.ms).length >= 1, 'timing baseline seeded'); ok('answer time is stored by question type');
  const msSeen = await page.evaluate(() => Z.steps.filter(s => s.it && s.it.done).map(s => s.it.ms)); assert.ok(msSeen.length >= 2 && msSeen.every(m => m >= 300 && m < 20000), 'ms ' + msSeen); ok('elapsed time is measured per question');

  /* 3. next-question ranking: respects target difficulty and variety */
  const pick = await page.evaluate(() => { S.ax.tops.bas.th = -2; const a = []; for (let i = 0; i < 80; i++) { const id = coachPick({ topics: ['bas'], exclude: [], last: [], target: .8 }); a.push(AX.diffOf(QS[QI[id]])) } return a });
  const mean = pick.reduce((x, y) => x + y, 0) / pick.length; assert.ok(mean < 0.25, 'weak student gets easier questions, mean b ' + mean.toFixed(2)); ok('weak students get easier questions');
  const pick2 = await page.evaluate(() => { S.ax.tops.bas.th = 2; S.ax.tops.bas.ema = .9; const a = []; for (let i = 0; i < 80; i++) { const id = coachPick({ topics: ['bas'], exclude: [], last: [], target: .8 }); a.push(AX.diffOf(QS[QI[id]])) } return a });
  const mean2 = pick2.reduce((x, y) => x + y, 0) / 80; assert.ok(mean2 > mean + .4, `weak ${mean.toFixed(2)} vs strong ${mean2.toFixed(2)}`); ok('strong students get harder questions');

  /* 4. readiness card renders on the Learn screen and is accessible */
  await page.evaluate(() => { closeSess && closeSess(); cur = 'learn'; route() }); await page.waitForTimeout(300);
  const card = await page.evaluate(() => { const e = document.querySelector('.rdy'); return e ? { t: e.innerText, label: e.querySelector('[role=img]').getAttribute('aria-label') } : null });
  if (!card) console.log(await page.evaluate(() => JSON.stringify({ cur, dg: S.dg, hasInView: viewLearn().indexOf('rdy'), bodyHas: document.body.innerHTML.indexOf('rdy'), nav: document.body.innerText.slice(0, 200) })));
  assert.ok(card && /Math Validation readiness/.test(card.t) && /percent ready/.test(card.label), JSON.stringify(card)); ok('readiness card shows with a text label, not color alone');
  await page.screenshot({ path: process.env.SHOT || '/tmp/adapt-learn.png' });
  assert.deepEqual(errors, [], 'console errors: ' + errors.join(' | ')); ok('no console or page errors');
  console.log(`\n${passed} checks passed`);
} catch (e) { console.error('FAIL', e.message); console.error(errors); process.exitCode = 1; }
finally { await browser.close(); server.close(); }
