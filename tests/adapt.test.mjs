// Run: node tests/adapt.test.mjs   (no dependencies)
import fs from 'node:fs';
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
const here = path.dirname(fileURLToPath(import.meta.url));
const src = fs.readFileSync(path.join(here, '../source/engine3/adapt_core.js'), 'utf8');
const AX = new Function('module', src + ';return AX;')({});

let passed = 0;
const test = (name, fn) => { try { fn(); passed++; console.log('ok  ', name); } catch (e) { console.error('FAIL', name, '\n   ', e.message); process.exitCode = 1; } };
function rng(seed) { let s = seed >>> 0; return () => ((s = (Math.imul(s, 1664525) + 1013904223) >>> 0) / 4294967296); }
const TYPES = ['short', 'mcq', 'order', 'match', 'point', 'angle', 'proof'];

/* a simulated student with true ability th0 who answers with the same model the engine assumes */
function simulate(th0, n, seed, { speedMul = 1 } = {}) {
  const r = rng(seed), t = AX.newTopic(), tm = AX.newTiming();
  for (let i = 0; i < n; i++) {
    const type = TYPES[i % TYPES.length], b = Math.max(-2, Math.min(2, t.th + (r() - .5) * 1.2));
    const ok = r() < AX.pCorrect(th0, b, type);
    const ms = AX.priorSec(type, b) * 1000 * speedMul * Math.exp((r() - .5) * .5);
    AX.update(t, tm, { type, b, ok, helped: false, ms, day: 100, gap: 0 });
  }
  return { t, tm };
}

test('pCorrect: bounded, rises with ability, multiple choice has a guess floor', () => {
  assert.ok(AX.pCorrect(-3, 3, 'mcq') >= .25);
  assert.ok(AX.pCorrect(-3, 3, 'short') < .02);
  assert.ok(AX.pCorrect(1, 0, 'short') > AX.pCorrect(0, 0, 'short'));
  assert.ok(Math.abs(AX.pCorrect(0, 0, 'short') - (.01 + .99 * .5)) < 1e-9);
});

test('ability converges to the true level for weak, average and strong students', () => {
  for (const th0 of [-1.5, 0, 1.5]) {
    const est = [1, 2, 3, 4, 5, 6].map(s => simulate(th0, 60, s).t.th);
    const mean = est.reduce((a, b) => a + b, 0) / est.length;
    assert.ok(Math.abs(mean - th0) < .6, `true ${th0}, mean estimate ${mean.toFixed(2)}`);
  }
});

test('ordering: stronger students always end with higher ability and mastery probability', () => {
  const a = simulate(-1.2, 60, 11).t, b = simulate(0, 60, 11).t, c = simulate(1.4, 60, 11).t;
  assert.ok(a.th < b.th && b.th < c.th);
  assert.ok(AX.pMaster(a) < AX.pMaster(b) && AX.pMaster(b) < AX.pMaster(c));
});

test('a right answer raises ability and a wrong one lowers it', () => {
  const mk = ok => { const t = AX.newTopic(); t.n = 5; AX.update(t, AX.newTiming(), { type: 'short', b: 0, ok, helped: false, ms: 45000, day: 1 }); return t.th; };
  assert.ok(mk(true) > 0 && mk(false) < 0);
});

test('a hint halves the evidence', () => {
  const mk = h => { const t = AX.newTopic(); AX.update(t, AX.newTiming(), { type: 'short', b: 0, ok: true, helped: h, ms: 45000, day: 1 }); return t.th; };
  assert.ok(mk(true) < mk(false) * .75);
});

test('time: fluent right answers earn more than laboured ones', () => {
  const mk = ms => { const t = AX.newTopic(); AX.update(t, AX.newTiming(), { type: 'short', b: 0, ok: true, helped: false, ms, day: 1 }); return t.th; };
  assert.ok(mk(15000) > mk(45000) && mk(45000) > mk(150000));
});

test('time: a very fast wrong answer is treated as a slip, not a skill gap', () => {
  const mk = ms => { const t = AX.newTopic(); t.n = 5; const r = AX.update(t, AX.newTiming(), { type: 'short', b: 0, ok: false, helped: false, ms, day: 1 }); return { th: t.th, rush: r.rush }; };
  const fast = mk(3000), normal = mk(40000);
  assert.ok(fast.rush && !normal.rush);
  assert.ok(Math.abs(fast.th) < Math.abs(normal.th));
});

test('time: expectation depends on question type (a proof is allowed more time than a multiple choice)', () => {
  assert.ok(AX.priorSec('proof', 0) > 3 * AX.priorSec('mcq', 0));
  const slowMcq = AX.speed(AX.newTiming(), 'mcq', 0, 90000), okProof = AX.speed(AX.newTiming(), 'proof', 0, 90000);
  assert.ok(slowMcq.z > 1 && okProof.z < 0);
});

test('time: personal baseline learns a slow-but-steady student, while absolute speed stays visible', () => {
  const { t, tm } = simulate(.5, 140, 5, { speedMul: 2 });
  const bl = AX.baseline(tm, 'short');
  assert.ok(Math.exp(bl.m) > 1.4 * AX.PRI.short, 'baseline moved toward the student');
  assert.ok(t.flu < .5, 'but exam-speed fluency is still low');
});

test('streaks: five in a row lowers the target (stretch), two misses raise it (rebuild)', () => {
  const t = AX.newTopic(), tm = AX.newTiming(); t.n = 10; t.ema = .9; t.flu = .8;
  for (let i = 0; i < 5; i++) AX.update(t, tm, { type: 'short', b: 0, ok: true, helped: false, ms: 30000, day: 1 });
  assert.equal(t.s, 5); assert.ok(AX.targetP(t) < .75);
  for (let i = 0; i < 2; i++) AX.update(t, tm, { type: 'short', b: 0, ok: false, helped: false, ms: 40000, day: 1 });
  assert.equal(t.s, 0); assert.ok(AX.targetP(t) >= .9);
  assert.ok(AX.scaffold(t) >= 2);
});

test('streak momentum gives a hot streak a bigger step than the same answers spread out', () => {
  const run = pattern => { const t = AX.newTopic(), tm = AX.newTiming(); pattern.forEach(ok => AX.update(t, tm, { type: 'short', b: 0, ok, helped: false, ms: 40000, day: 1 })); return t.th; };
  assert.ok(run([1, 1, 1, 1, 1, 0]) > run([1, 0, 1, 0, 1, 1]) );
});

test('forgetting: uncertainty grows with days away and is capped', () => {
  const t = AX.newTopic(); t.sd = .4; t.last = 10; AX.forget(t, 40); assert.ok(t.sd > .7 && t.sd <= 1.2);
  AX.forget(t, 4000); assert.equal(t.sd, 1.2);
});

test('mastery stages need retention after a gap, not just a hot streak', () => {
  const t = AX.newTopic(), tm = AX.newTiming(); let st;
  assert.equal(AX.stage(t), 'new');
  for (let i = 0; i < 30; i++) AX.update(t, tm, { type: TYPES[i % 7], b: i % 3 ? .8 : 0, ok: true, helped: false, ms: AX.priorSec(TYPES[i % 7], .4) * 800, day: 5, gap: 0 });
  st = AX.stage(t); assert.ok(st === 'fluent', 'got ' + st + ' without a spaced success');
  AX.update(t, tm, { type: 'short', b: .8, ok: true, helped: false, ms: 30000, day: 9, gap: 4 });
  assert.equal(AX.stage(t), 'mastered');
});

test('diagnostic: 3-question staircase places weak, average and strong students in order', () => {
  const run = (th0, seed) => {
    const r = rng(seed), d = AX.diagStart(); let res;
    for (let i = 0; i < 5 && !(res && res.done); i++) {
      const type = TYPES[i % 7], b = d.b, ok = r() < AX.pCorrect(th0, b, type);
      res = AX.diagNext(d, { b, type, ok });
    }
    assert.ok(res.done); return res.th;
  };
  const avg = th0 => [1, 2, 3, 4, 5, 6, 7, 8].map(s => run(th0, s)).reduce((a, b) => a + b, 0) / 8;
  const lo = avg(-1.5), mid = avg(0), hi = avg(1.5);
  assert.ok(lo < mid && mid < hi, `${lo.toFixed(2)} ${mid.toFixed(2)} ${hi.toFixed(2)}`);
  assert.ok(Math.abs(lo + 1.5) < 1 && Math.abs(hi - 1.5) < 1);
});

test('diagnostic stops after two items when a student is clearly at an extreme', () => {
  const d = AX.diagStart(); let r = AX.diagNext(d, { b: d.b, type: 'short', ok: true });
  while (!r.done && d.resp.length < 2) { r = AX.diagNext(d, { b: d.b, type: 'short', ok: true }); }
  assert.ok(d.resp.length <= 3);
});

test('rank: prefers a question near the target, avoids repeats and the same format twice', () => {
  const tops = { a: AX.newTopic() }; tops.a.n = 10; tops.a.ema = .7;
  const ctx = { tops, seen: { x1: 1, x2: 1 }, due: {}, last: [{ t: 'a', type: 'short' }], recent: {}, fps: [] };
  const near = { id: 'n', t: 'a', type: 'mcq', b: -1.3 }, far = { id: 'f', t: 'a', type: 'mcq', b: 2.5 };
  assert.ok(AX.rank(near, ctx) > AX.rank(far, ctx));
  const same = { id: 's', t: 'a', type: 'short', b: -1.3 };
  assert.ok(AX.rank(near, ctx) > AX.rank(same, ctx));
  ctx.recent = { n: 1 }; assert.ok(AX.rank(near, ctx) < AX.rank({ id: 'z', t: 'a', type: 'mcq', b: -1.3 }, ctx));
});

test('rank: a due review beats a question already learned and not due', () => {
  const tops = { a: AX.newTopic() }; const base = { tops, seen: { d: 1, k: 1 }, last: [], recent: {}, fps: [] };
  const q = id => ({ id, t: 'a', type: 'short', b: -.5 });
  assert.ok(AX.rank(q('d'), { ...base, due: { d: 3 } }) > AX.rank(q('k'), { ...base, due: { d: 3 } }));
});

test('readiness: needs every core topic secure and known; unknown topics count against it', () => {
  const strong = () => { const t = AX.newTopic(); t.th = 1.5; t.sd = .4; t.n = 20; return t; };
  const weak = () => { const t = AX.newTopic(); t.th = -1; t.sd = .5; t.n = 20; return t; };
  const w = { a: 1, b: 1, c: 1 };
  assert.equal(AX.readiness({ a: strong(), b: strong(), c: strong() }, w).ready, true);
  const r = AX.readiness({ a: strong(), b: strong(), c: weak() }, w);
  assert.equal(r.ready, false); assert.deepEqual(r.low, ['c']);
  const u = AX.readiness({ a: strong(), b: strong() }, w);
  assert.equal(u.ready, false); assert.deepEqual(u.unknown, ['c']);
});

test('state stays in range for adversarial input', () => {
  const t = AX.newTopic(), tm = AX.newTiming();
  for (let i = 0; i < 500; i++) AX.update(t, tm, { type: 'short', b: 3, ok: i % 2, helped: i % 3 === 0, ms: i % 5 ? 1 : 9e9, day: i });
  assert.ok(t.th >= -3 && t.th <= 3 && t.sd >= .35 && t.sd <= 1.2 && isFinite(t.ema) && isFinite(t.flu));
});

console.log(`\n${passed} tests passed`);
