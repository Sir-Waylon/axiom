// Teach-first check: the engine must not quiz a topic that has not been taught (lesson done, placement known or mastered).
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const base = process.env.BASE || 'http://localhost:8123'; let bad = 0;
const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) bad++ };
const b = await chromium.launch(); const p = await (await b.newContext({ viewport: { width: 820, height: 1100 }, serviceWorkers: 'block' })).newPage();
const errs = []; p.on('pageerror', e => errs.push(e.message));
await p.goto(base + '/app/apex/'); await p.waitForFunction(() => typeof AX !== 'undefined' && typeof QS !== 'undefined');
const E = f => p.evaluate(f);
const reset = () => E(() => { try { closeSess() } catch (e) { } S.un = {}; S.dgr = {}; S.stat = {}; S.mem = {}; S.miss = {}; S.seen = {}; });
await reset();
ok(await E(() => ['fn', 'tg', 'rt', 'sol', 'cn'].every(t => !__taught(t))), 'fresh profile: nothing counts as taught');
ok(await E(() => coachPick({ topics: ['fn'] }) === null && coachPick({}) === null), 'fresh profile: the picker returns no questions');
// 1. practising an untaught topic opens its lesson first
await E(() => startPractice(['fn'], 4));
let r = await E(() => ({ k: Z.kind, u: Z.unit && Z.unit.id, first: Z.steps[0].k }));
ok(r.k === 'lesson' && r.u === 'fn' && r.first === 'card', 'practice on an untaught topic starts the lesson (a teaching card first): ' + JSON.stringify(r));
await reset(); await E(() => startPractice(ALL, 12));
ok(await E(() => Z.kind === 'lesson'), 'general practice on a fresh profile starts a lesson, not a quiz');
await reset(); await E(() => startBlitz());
ok(await E(() => Z.kind === 'lesson'), 'speed round on a fresh profile starts a lesson, not a quiz');
// 2. finishing the first lesson unlocks the topic
await reset(); await E(() => { const u = UN.filter(x => x.id === 'fn')[0]; S.un.fn = { d: { [u.lessons[0].id]: 1 } } });
ok(await E(() => __taught('fn') && !__taught('tg')), 'a finished lesson unlocks that topic only');
await E(() => startPractice(['fn'], 6));
r = await E(() => ({ k: Z.kind, ts: Z.topics }));
ok(r.k !== 'lesson' && r.ts.length === 1 && r.ts[0] === 'fn', 'practice now runs on the taught topic');
let picks = await E(() => { const o = []; for (let i = 0; i < 60; i++)o.push(QS[QI[coachPick({ topics: ALL })]].t); return [...new Set(o)] });
ok(picks.length === 1 && picks[0] === 'fn', 'with only fn taught, the picker only ever serves fn: ' + picks);
// 3. mixed practice only draws from taught topics; blitz too
await E(() => { try { closeSess() } catch (e) { } startPractice(ALL, 12) });
r = await E(() => { const o = []; for (let i = 0; i < 40; i++) { const id = nextAdaptive(); if (id) { Z.seenQ.push(id); o.push(QS[QI[id]].t) } } return [...new Set(o)] });
ok(r.every(t => t === 'fn'), 'mixed practice stays inside taught topics: ' + r);
await E(() => { try { closeSess() } catch (e) { } startBlitz() });
r = await E(() => [...new Set(Z.steps.filter(s => s.k === 'try').map(s => s.it.q.t))]);
ok(r.length > 0 && r.every(t => t === 'fn'), 'speed round only uses taught topics: ' + r);
// 4. due reviews of untaught topics are held back
await reset(); await E(() => { const id = QS.filter(q => q.t === 'tg')[0].id; S.mem[id] = [0, dayN() - 3, 1]; });
ok(await E(() => dueIds().length === 0), 'overdue reviews from an untaught topic are held back');
// 5. placement-known and mastered topics count as taught
await reset(); await E(() => { S.dgr = { rt: 1 }; S.stat = { sol: [9, 10] } });
ok(await E(() => __taught('rt') && __taught('sol') && !__taught('cn')), 'placement-known and mastered topics count as taught');
// 6. the daily mission teaches before it tests
await reset(); await E(() => { try { closeSess() } catch (e) { } startMission() });
r = await E(() => { const tr = Z.steps.filter(s => s.k === 'try').map(s => s.it.q.t); const cards = Z.steps.filter(s => s.k === 'card').length; return { tr: [...new Set(tr)], cards, unit: Z.unit && Z.unit.id } });
ok(r.cards > 0, 'daily mission opens with teaching cards: ' + JSON.stringify(r));
ok(errs.length === 0, 'no page errors ' + errs.join('|'));
await b.close(); process.exit(bad ? 1 : 0);
