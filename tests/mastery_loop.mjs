// Mastery loop: a miss keeps the same kind of question coming until two fresh ones in a row are right.
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const base = process.env.BASE || 'http://localhost:8123'; let bad = 0;
const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) bad++ };
const b = await chromium.launch(); const p = await (await b.newContext({ serviceWorkers: 'block' })).newPage();
const errs = []; p.on('pageerror', e => errs.push(e.message));
await p.goto(base + '/app/apex/'); await p.waitForFunction(() => window.loopNext);
const E = f => p.evaluate(f);
const r = await E(() => {
  S.ax.loop = {}; S.seen = {}; const out = {};
  const q0 = QS.filter(q => q.t === 'eq' && q.type === 'short' && q.fp)[0];
  startFromIds([q0.id, QS.filter(q => q.t === 'eq' && q.type === 'short' && q.id !== q0.id)[0].id], 'x');
  const miss = () => { const it = Z.steps[Z.i].it; it.val = '99999.5'; if (it.sel) it.sel = [1]; resolveIt(it); return it };
  const right = () => { const it = Z.steps[Z.i].it; const oq = QS[QI[it.id]]; if (oq.type === 'short') { it.val = shortAnswer(oq); if (it.sel) it.sel = [] } else it.sel = [0]; resolveIt(it); return it };
  const q0o = QS[QI[Z.steps[Z.i].it.id]]; const it = miss(); const added = loopNext(it); const nxt = Z.steps[Z.i + 1] || Z.steps[Z.i + 2] || Z.steps[Z.i + 3];
  const sib = Z.steps.slice(Z.i + 1).filter(s => s.loopk)[0];
  out.added = added && !!sib; out.same = sib && sib.it.q.t === q0o.t && QS[QI[sib.it.id]].type === q0o.type && sib.it.id !== q0o.id;
  out.label = !!(sib && sib.follow && sib.loopn >= 1); out.open = Object.keys(S.ax.loop).length === 1 && S.ax.loop[Object.keys(S.ax.loop)[0]].open === 1;
  // answer the sibling right twice -> locked
  Z.i = Z.steps.indexOf(sib); right(); const more = loopNext(Z.steps[Z.i].it);
  const s2 = Z.steps.slice(Z.i + 1).filter(s => s.loopk)[0]; out.second = !!s2; if (s2) { Z.i = Z.steps.indexOf(s2); right(); loopNext(Z.steps[Z.i].it) }
  out.locked = S.ax.loop[Object.keys(S.ax.loop)[0]].open === 0;
  // a wrong sibling resets, repeated misses stop after 5 tries
  S.ax.loop = {}; const q1 = QS.filter(q => q.t === 'eq' && q.type === 'short')[5];
  Z.steps.push({ k: 'try', it: mkItem(q1.id) }); Z.i = Z.steps.length - 1; let n = 0, stopped = false;
  for (let i = 0; i < 9; i++) { const it = miss(); const a = loopNext(it); if (!a) { stopped = true; break } n++; Z.i = Z.steps.length - 1 - 0; const s = Z.steps.slice(Z.i).filter(s => s.loopk && !s.it.done)[0] || Z.steps.filter(s => s.loopk && !s.it.done)[0]; if (!s) break; Z.i = Z.steps.indexOf(s) }
  out.tries = n; out.stopped = stopped; out.stuck = Object.values(S.ax.loop).some(e => e.stuck === 1 && e.open === 1);
  // open loop gets picked first in a later session
  S.ax.loop = { x: { t: 'eq', ty: 'short', fp: QS.filter(q => q.t === 'eq' && q.type === 'short')[0].fp, ok: 0, miss: 1, tries: 1, open: 1, last: Date.now() } }; S.un.eq = { d: { [UN.filter(u => u.id === 'eq')[0].lessons[0].id]: 1 } };
  try { closeSess() } catch (e) { } startFromIds([QS.filter(q => q.t === 'lin')[0].id], 'y'); const id = coachPick({ topics: ['eq'] }); out.picked = QS[QI[id]].fp === S.ax.loop.x.fp;
  return out });
ok(r.added && r.same, 'a miss schedules a new question of the same topic and type (not the same question)');
ok(r.label && r.open, 'the follow-up is labelled and the skill is recorded as open');
ok(r.second && r.locked, 'two right in a row locks the skill in');
ok(r.stopped && r.tries <= 6 && r.stuck, 'after repeated misses the loop pauses and stays open for next time (tries ' + r.tries + ')');
ok(r.picked, 'an open skill is served first in a later session');
ok(errs.length === 0, 'no page errors ' + errs.join('|'));
await b.close(); console.log(bad ? bad + ' FAILED' : 'all ok'); process.exit(bad ? 1 : 0);
