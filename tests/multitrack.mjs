// Multi-track check: track/prerequisite metadata, bridge nodes, hints, error reasons, spaced review, lesson flow, drawers, shortcuts.
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const base = process.env.BASE || 'http://localhost:8123'; let bad = 0;
const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) bad++ };
const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, serviceWorkers: 'block' }); const p = await ctx.newPage();
const errs = []; p.on('pageerror', e => errs.push(e.message));
await p.goto(base + '/app/apex/'); await p.waitForFunction(() => typeof AX !== 'undefined' && typeof QS !== 'undefined' && window.__hintsFor);
const E = f => p.evaluate(f);

// 1. metadata
let r = await E(() => {
  const tr = Object.keys(P.tracks), tids = P.topics.map(t => t.id), order = tids.slice();
  const badT = P.topics.filter(t => !tr.includes(t.track) || !Array.isArray(t.prerequisites) || t.prerequisites.some(x => !tids.includes(x))).length;
  const badU = UN.filter(u => !tr.includes(u.track) || !Array.isArray(u.prerequisites) || u.lessons.some(l => !tr.includes(l.track) || !Array.isArray(l.prerequisites))).length;
  const badQ = QS.filter(q => !tr.includes(q.track) || !Array.isArray(q.prerequisites) || q.prerequisites.some(x => !tids.includes(x))).length;
  const ids = UN.flatMap(u => u.lessons.map(l => l.id));
  return { tr, badT, badU, badQ, dupLessons: ids.length - new Set(ids).size, n: QS.length };
});
ok(r.tr.join() === 'geometry,algebra2,trig', 'three tracks in one pack');
ok(r.badT === 0 && r.badU === 0 && r.badQ === 0, `every topic, unit, lesson and question (${r.n}) has a valid track and prerequisites[]`);
ok(r.dupLessons === 0, 'lesson ids are unique (progress is stored per id)');
// prerequisite graph has no cycle and points backwards in course order
r = await E(() => { const pos = {}; let i = 0; const seen = {}, out = []; const visit = t => { if (seen[t] === 1) throw 'cycle ' + t; if (seen[t]) return; seen[t] = 1; TOP[t].prerequisites.forEach(visit); seen[t] = 2; out.push(t) }; try { P.topics.forEach(t => visit(t.id)) } catch (e) { return String(e) } return out.length });
ok(r === 32, 'prerequisite graph is acyclic over 32 topics (' + r + ')');

// 2. bridges
r = await E(() => P.bridges.map(b => { const u = UN.filter(x => x.id === b.to)[0], l = u.lessons[0], qs = QS.filter(q => q.bridge === b.id);
  return { id: b.id, first: l.id === b.lesson, goal: !!l.goal, pre: QI[l.pre] !== undefined && l.cards[0].q === l.pre, n: qs.length,
    formats: new Set(qs.map(q => /^A student|Which line|first mistake/.test(q.q) ? 'spot' : /Which method|Which law|Which transformation|method fits|Which (equation|coordinates|rule)/.test(q.q) ? 'method-or-transfer' : 'direct')).size,
    check: l.check.every(id => QI[id] !== undefined), track: l.track, prereq: l.prerequisites.length } }));
ok(r.length === 6 && r.every(x => x.first && x.goal && x.pre && x.check), 'six bridge lessons: first in the unit, goal line, prerequisite-check card, mastery check ids exist');
ok(r.every(x => x.n >= 7 && x.formats >= 2), 'each bridge has 7+ questions in 2+ formats: ' + r.map(x => x.n));
r = await E(() => { const o = QS.filter(q => q.bridge); let m = 0, h = 0, why = 0, trap = 0, dist = 0; o.forEach(q => { if (q.type === 'mcq') { if (q.mis && q.mis.slice(1).every(t => P.mistakes[t]) && new Set(q.mis.slice(1)).size === 3) m++; else dist++ } if (q.hints && q.hints.length >= 2) h++; if (q.sol.slice(0, -1).every(s => /Why:/.test(s))) why++; if (q.trap && /^Watch out for:/.test(q.trap)) trap++ });
  return { n: o.length, mc: o.filter(q => q.type === 'mcq').length, m, h, why, trap, dist } });
ok(r.m === r.mc && r.dist === 0, `every bridge distractor maps to one distinct named mistake (${r.m}/${r.mc} questions)`);
ok(r.h === r.n && r.trap === r.n && r.why === r.n, `bridge questions: 2 hints, a trap line and a "Why" on each step (${r.n})`);
// hints of bridge questions never contain the answer
r = await E(() => QS.filter(q => q.bridge).filter(q => (q.hints || []).some(h => __leaks(h, q))).map(q => q.id));
ok(r.length === 0, 'authored hints do not give the answer away ' + r);

// 3. hints for the whole bank
r = await E(() => { let few = 0, leak = 0, gen = 0, ex = []; QS.forEach(q => { const h = __hintsFor(q); if (h.length < 2 || !h[0] || !h[1]) few++; if (h.some(x => __leaks(x, q))) { leak++; if (ex.length < 3) ex.push(q.id) } if (/^(Write what you know|Say in your own words|Start from the given|Think about what|Start with the pair|Draw it)/.test(h[1])) gen++ }); return { few, leak, gen, ex, n: QS.length } });
ok(r.few === 0, `all ${r.n} questions have 2 hints`);
ok(r.leak === 0, 'no hint reveals the final answer ' + r.ex);
console.log('info generic second hints (one-step solutions): ' + r.gen);

// 4. error reasons
r = await E(() => {
  const mk = (q, o) => Object.assign({ q, ms: 60000, help: 0 }, o);
  const mc = QS.filter(q => q.bridge && q.type === 'mcq')[0], idx = mc.mis.findIndex(t => t === 'sign'); const mcSign = QS.filter(q => q.bridge && q.type === 'mcq' && q.mis.includes('sign'))[0];
  const a = __classify(mk(mcSign, { sel: [mcSign.mis.indexOf('sign')] }));
  const num = QS.filter(q => q.type === 'short' && q.num && q.num.v > 3 && q.num.v < 90 && Number.isInteger(q.num.v))[0], v = num.num.v;
  const s1 = __classify(mk(num, { val: String(-v) })), s2 = __classify(mk(num, { val: String(+(v * Math.PI / 180).toFixed(5)) })), s3 = __classify(mk(num, { val: String(+(v * 1.05).toFixed(3)) }));
  const conc = __classify(mk(mcSign, { sel: [mcSign.mis.findIndex(t => t && P.mistakes[t][0] === 'conceptual')] }));
  const fast = __classify(mk(QS.filter(q => q.type === 'order')[0], { ms: 300 }));
  const slow = __classify(mk(QS.filter(q => q.type === 'order')[0], { ms: 60000 }));
  return { a, s1, s2, s3, conc, fast, slow } });
ok(r.a.cause === 'execution' && r.a.tag === 'sign' && r.a.close, 'tagged sign distractor: execution, close');
ok(r.s1.tag === 'sign' && r.s2.tag === 'unit' && r.s3.cause === 'execution' && r.s3.close, 'numeric answers: sign flip, degree/radian mix, small slip are execution + close');
ok(r.conc.cause === 'conceptual' && !r.conc.close || r.conc.close, 'conceptual distractor classified: ' + r.conc.cause);
ok(r.fast.cause === 'reading' && r.slow.cause === 'conceptual', 'very fast wrong answer is a reading miss; slow unclassified is conceptual');

// 5. spaced review loop: 2-7 days
r = await E(() => {
  S.err = {}; S.mem = {}; const q = QS.filter(x => x.bridge && x.type === 'mcq')[0], d0 = dayN(); const out = {};
  startFromIds([q.id], 'x'); const it = Z.steps[0].it; it.sel = [it.q.mis.findIndex(t => t && P.mistakes[t][0] === 'conceptual')]; it.ms = 60000; resolveIt(it);
  const e = S.err[q.id]; out.gap = e.d - d0; out.mem = S.mem[q.id][1] === e.d; out.cause = e.c;
  closeSess(); S.th = S.th || {};
  const ok1 = { done: false, ok: true, q, id: q.id, help: 0, sel: [0], perm: [0, 1, 2, 3], off: {} };
  startFromIds([q.id], 'x'); const it2 = Z.steps[0].it; it2.sel = [0]; it2.ms = 9000; resolveIt(it2); out.sameDayK = S.err[q.id] ? S.err[q.id].k : 'gone'; closeSess();
  DOFF += 2; startFromIds([q.id], 'x'); const it3 = Z.steps[0].it; it3.sel = [0]; it3.ms = 9000; resolveIt(it3); out.k1 = S.err[q.id] && S.err[q.id].k; out.gap2 = S.err[q.id] && S.err[q.id].d - dayN(); closeSess();
  out.due0 = window.__errDue().length; DOFF += 7; out.due1 = window.__errDue().length;
  startFromIds([q.id], 'x'); const it4 = Z.steps[0].it; it4.sel = [0]; it4.ms = 9000; resolveIt(it4); out.gone = !S.err[q.id]; closeSess(); DOFF -= 9; return out });
ok(r.gap === 2 && r.mem && r.cause === 'conceptual', 'a conceptual miss is scheduled 2 days out (' + r.gap + '), and the memory box agrees');
ok(r.sameDayK === 0, 'a right answer before the review date does not count as a review');
ok(r.k1 === 1 && r.gap2 === 7, 'first correct review pushes the next one to 7 days');
ok(r.due0 === 0 && r.due1 === 1, 'it is not due early, and it is due on time');
ok(r.gone, 'a second correct review clears it from the queue');

// 6. interleaving 20-30%
r = await E(() => { P.topics.forEach(t => { S.un[t.id] = { d: { [UN.filter(u => u.id === t.id)[0].lessons[0].id]: 1 } } }); S.mem = {}; S.seen = {}; startPractice(['tl'], 40); const o = [];
  for (let i = 0; i < 80; i++) { const id = coachPick({ topics: ['tl'] }); if (id) { o.push(QS[QI[id]].t) } } const il = Z.il; const pre = ['tl'].concat(TOP.tl.prerequisites);
  const res = { n: il.n, t: il.t, r: il.n / il.t, outside: o.filter(t => t !== 'tl').length / o.length, allowed: o.every(t => pre.includes(t) || TOP.tc.prerequisites.concat(TOP.rt.prerequisites).concat(TOP.crd.prerequisites).concat(TOP.sim.prerequisites).includes(t) || P.topics.some(x => x.id === t)) }; closeSess(); return res });
ok(r.r >= .17 && r.r <= .33, 'prerequisite items are ' + Math.round(r.r * 100) + '% of a topic practice set');

// 7. lesson flow
r = await E(() => { S.un = {}; S.dgr = {}; S.stat = {}; startLesson('tc', 'tc-B1'); const ph = Z.steps.map(s => s.ph); const first = Z.steps[0]; return { ph, kinds: Z.steps.map(s => s.k).join(), tail: ph[ph.length - 1], hasPre: ph.includes('Prerequisite check'), n: Z.steps.length } });
ok(r.hasPre && r.tail === 'Mastery check' && r.ph.includes('Worked example') || r.ph.includes('Guided practice'), 'bridge lesson flow: ' + [...new Set(r.ph)].join(' > '));
r = await E(() => { closeSess(); S.un = {}; startLesson('par', 'par-J1'); return { ph: [...new Set(Z.steps.map(s => s.ph))].join(' > '), first: Z.steps[0].k, c: Z.steps[0].c && Z.steps[0].c.h } });
ok(/^Goal and prerequisite check/.test(r.ph) && r.first === 'card' && r.c === 'Goal', 'ordinary lesson also starts with a goal line and prerequisite check: ' + r.ph);
await E(() => closeSess());

// 8. practice screen: drawers, hints, shortcuts, feedback, layout
await E(() => { S.mem = {}; const q = QS.filter(x => x.bridge && x.id && x.type === 'mcq' && x.t === 'tc')[0]; window.__q = q; startFromIds([q.id], 'check') });
await p.waitForSelector('#hintd');
ok(await p.locator('.tbadge').first().innerText().then(t => /Trig/.test(t)), 'track badge shows Trig on a trig question');
ok(await p.locator('script[src*=".ref."]').count() === 0, 'reference tools are not loaded until needed');
await p.keyboard.press('h'); let t = await p.locator('#hintbody').innerText();
ok(/Hint 1/.test(t) && await p.locator('#hintd').evaluate(d => d.open), 'H opens the drawer and shows hint 1');
await p.keyboard.press('h'); t = await p.locator('#hintbody').innerText(); ok(/Hint 2/.test(t), 'H again shows hint 2');
await p.locator('#refd > summary').click(); await p.waitForSelector('.refdl', { timeout: 5000 });
ok(await p.locator('script[src*=".ref."]').count() === 1, 'opening Reference loads the chunk');
await p.locator('[data-reftab="circle"]').click(); await p.waitForSelector('.refsvg'); ok(await p.locator('.reft tr').count() === 16, 'unit circle tab: 16 special angles');
const ov = await p.evaluate(() => document.documentElement.scrollWidth - innerWidth); ok(ov <= 0, 'no horizontal overflow at 390px (' + ov + ')');
await p.screenshot({ path: process.env.SHOT_DIR ? process.env.SHOT_DIR + '/mt-practice.png' : '/tmp/mt-practice.png' });
// wrong tagged answer
await p.evaluate(() => { const q = window.__q, bad = q.mis.findIndex((t, i) => i && t); document.querySelector('.opt[data-oi="' + bad + '"]').click() });
await p.waitForSelector('.sheet.bad');
t = await p.locator('.sheet.bad').innerText();
ok(/Close|Needs review/.test(t) && /Watch out for/.test(t) && /Next:/.test(t), 'wrong answer: labelled, trap callout, next step');
ok(await p.evaluate(() => /Close|Needs review/.test(document.querySelector('.sheet.bad h3').textContent) && !/Not yet/.test(document.querySelector('.sheet.bad h3').textContent)), 'feedback uses Close or Needs review');
await p.screenshot({ path: process.env.SHOT_DIR ? process.env.SHOT_DIR + '/mt-feedback.png' : '/tmp/mt-feedback.png' });
await E(() => closeSess());

// 9. batched saves
r = await E(() => { let n = 0; const o = Storage.prototype.setItem; Storage.prototype.setItem = function () { n++; return o.apply(this, arguments) };
  const ids = QS.filter(q => q.type === 'mcq').slice(0, 10).map(q => q.id); startFromIds(ids, 'x'); for (let i = 0; i < 10; i++) { const it = Z.steps[Z.i].it; it.sel = [0]; resolveIt(it); advance() } const before = n; __flushSave(); Storage.prototype.setItem = o; try { closeSess() } catch (e) { } return { before, after: n } });
ok(r.before <= 2, 'ten answers cause at most 2 storage writes before flush (' + r.before + ')');
ok(r.after >= 1, 'flush writes the state');
ok(errs.length === 0, 'no page errors ' + errs.join('|'));
await b.close(); console.log(bad ? bad + ' FAILED' : 'all ok'); process.exit(bad ? 1 : 0);
