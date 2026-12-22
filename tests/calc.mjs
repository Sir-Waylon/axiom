// Math calculator (37.8): LaTeX conversion + evaluation against known values, lazy load, drag, keypad, CSP, layout.
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const base = process.env.BASE || 'http://localhost:8123'; let bad = 0;
const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) bad++ };
const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 820, height: 1000 }, serviceWorkers: 'block' }); const p = await ctx.newPage();
const errs = [], csp = [], reqs = []; p.on('pageerror', e => errs.push(e.message));
p.on('console', m => { if (/Refused|violates the following Content Security/.test(m.text())) csp.push(m.text().slice(0, 160)) });
p.on('request', r => reqs.push(r.url()));
await p.goto(base + '/app/apex/'); await p.waitForFunction(() => typeof AX !== 'undefined' && typeof QS !== 'undefined' && window.calcPolicy);
const E = (f, a) => p.evaluate(f, a);
ok(!(await E(() => !!window.__mcalc)), 'calculator code is not loaded before first use');
ok(!reqs.some(u => /mathlive/.test(u)), 'MathLive is not requested before first use');
const qid = await E(() => QS.filter(q => q.num && calcPolicy(q) >= 1 && q.type === 'short')[0].id);
await E(id => { startFromIds([id], 'calc test') }, qid);
await p.waitForSelector('#tmath', { timeout: 8000 });
ok(true, 'toolbar shows the Math calculator button when the policy allows a calculator');
ok(!reqs.some(u => /mathlive/.test(u)), 'still nothing from MathLive after the session opens (lazy)');
await p.click('#tmath'); await p.waitForSelector('.mcalc.in math-field', { timeout: 15000 });
await p.waitForFunction(() => document.querySelector('.mcalc math-field').hasFocus && document.querySelector('.mcalc math-field').hasFocus(), null, { timeout: 5000 }).catch(() => {});
ok(await E(() => document.querySelector('.mcalc math-field').hasFocus()), 'the field takes focus on open, so typing works straight away');
ok(reqs.some(u => /mathlive\.min\.js/.test(u)) && reqs.some(u => /\.calc\.js/.test(u)), 'MathLive and the calculator chunk load on first open');
// conversion + evaluation against known values (degrees mode)
await E(() => window.__calcDeg(true));
const T = [
  ['\\frac{1}{2}+\\frac{1}{3}', 5 / 6], ['\\sqrt{16}+\\sqrt{9}', 7], ['2^{10}', 1024], ['\\sqrt[3]{27}', 3], ['\\sqrt[4]{81}', 3],
  ['\\sin(30)', 0.5], ['\\cos\\left(60\\right)', 0.5], ['\\tan(45)', 1], ['\\sin(180)', 0], ['\\cos(90)', 0], ['\\sin^{-1}', null],
  ['3\\pi', 3 * Math.PI], ['\\frac{\\pi}{2}', Math.PI / 2], ['\\ln(e)', 1], ['\\log(1000)', 3], ['\\log_{2}(8)', 3], ['\\log_{5}{25}', 2],
  ['|-7|', 7], ['\\left|3-10\\right|', 7], ['2\\times3+4', 10], ['10\\div4', 2.5], ['2\\cdot\\frac{3}{4}', 1.5], ['5!', 120], ['50\\%', 0.5],
  ['\\frac{\\sqrt{3}}{2}', Math.sqrt(3) / 2], ['(-2)^{2}', 4], ['-2^{2}', -4], ['\\frac{1+\\frac{1}{2}}{3}', 0.5], ['2(3+4)', 14], ['\\sec(60)', 2], ['\\csc(30)', 2], ['\\cot(45)', 1],
  ['\\arcsin(0.5)', 30], ['\\operatorname{Ans}*0+4', 4], ['1.5\\times10^{2}', 150], ['\\frac{7}{2}', 3.5], ['\\sqrt{2}^{2}', 2]
];
const R = await E(T0 => T0.map(([l]) => { try { return window.__mcalc.evalLatex(l) } catch (e) { return 'ERR' } }), T);
T.forEach(([l, want], i) => { if (want === null) return; const got = R[i]; ok(typeof got === 'number' && Math.abs(got - want) < 1e-9 * Math.max(1, Math.abs(want)), `${l} = ${want} (got ${got})`) });
const BADS = ['\\frac{1}{0}', '\\sqrt{-4}', '1+', '\\tan(90)', '(', '2\\times', '\\log_{1}(5)', ''];
const RB = await E(B => B.map(l => { try { window.__mcalc.evalLatex(l); return 'value' } catch (e) { return 'ERR' } }), BADS);
BADS.forEach((l, i) => ok(RB[i] === 'ERR', `invalid or undefined input is refused: "${l}"`));
await E(() => window.__calcDeg(false));
const RR = await E(() => ['\\sin(\\pi/2)', '30^{\\circ}', '\\sin\\left(\\frac{\\pi}{6}\\right)'].map(l => window.__mcalc.evalLatex(l)));
ok(Math.abs(RR[0] - 1) < 1e-12 && Math.abs(RR[1] - Math.PI / 6) < 1e-12 && Math.abs(RR[2] - 0.5) < 1e-12, 'radian mode: sin(pi/2)=1, 30 degrees = pi/6, sin(pi/6)=0.5');
await E(() => window.__calcDeg(true));
// typing through the keypad
const key = async lab => { await p.click(`.mc-keys button[aria-label="${lab}"]`) };
await key('7'); await key('plus'); await key('fraction'); await p.keyboard.type('1'); await p.keyboard.press('ArrowRight'); await p.keyboard.type('2');
let latex = await E(() => document.querySelector('.mcalc math-field').getValue('latex'));
ok(/^7\+\\frac(\{1\}\{2\}|12)$/.test(latex), 'keypad builds a fraction in the field: ' + latex);
await p.keyboard.press('Enter'); await p.waitForTimeout(300);
let res = await E(() => ({ t: document.getElementById('mcres').textContent, k: !!document.querySelector('#mcres .katex'), h: document.querySelectorAll('#mchist .mc-row').length }));
ok(res.k && /15/.test(res.t) && /2/.test(res.t), 'Enter evaluates; result drawn with KaTeX as an exact fraction: ' + res.t.replace(/\s+/g, ' ').slice(0, 40));
ok(res.h === 1, 'history row added');
await key('square root'); await p.keyboard.type('49'); await p.keyboard.press('Enter'); await p.waitForTimeout(250);
res = await E(() => document.getElementById('mcres').textContent); ok(/7/.test(res), 'square root key: sqrt(49) = 7');
await key('equals'); await p.waitForTimeout(100);
res = await E(() => ({ t: document.getElementById('mcres').textContent, bad: document.getElementById('mcres').classList.contains('bad') }));
ok(res.bad && /Type something/.test(res.t), 'empty equals gives a plain message, not a crash');
await p.keyboard.type('1+'); await p.keyboard.press('Enter'); await p.waitForTimeout(150);
res = await E(() => ({ t: document.getElementById('mcres').textContent, bad: document.getElementById('mcres').classList.contains('bad') }));
ok(res.bad && /Check the expression/.test(res.t), 'bad input shows a constructive message');
await key('clear');
// drag by the grip, clamp at edges, keyboard move
const box0 = await E(() => { const r = document.querySelector('.mcalc').getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height } });
const g = await p.locator('.mc-t').boundingBox();
await p.mouse.move(g.x + 10, g.y + 10); await p.mouse.down(); await p.mouse.move(g.x - 200, g.y - 150, { steps: 6 }); await p.mouse.up();
const box1 = await E(() => { const r = document.querySelector('.mcalc').getBoundingClientRect(); return { x: r.left, y: r.top } });
ok(Math.abs((box0.x - box1.x) - 210) < 4 && Math.abs((box0.y - box1.y) - 160) < 4, `title bar drags the panel (moved ${Math.round(box0.x - box1.x)}, ${Math.round(box0.y - box1.y)})`);
await p.mouse.move(g.x - 190, g.y - 140); await p.mouse.down(); await p.mouse.move(-500, -500, { steps: 5 }); await p.mouse.up();
const box2 = await E(() => { const r = document.querySelector('.mcalc').getBoundingClientRect(); return { x: r.left, y: r.top } });
ok(box2.x >= 7 && box2.y >= 7, 'panel cannot be dragged off screen');
await p.focus('.mc-mv'); await p.keyboard.press('ArrowRight'); await p.keyboard.press('ArrowDown');
const box3 = await E(() => { const r = document.querySelector('.mcalc').getBoundingClientRect(); return { x: r.left, y: r.top } });
ok(box3.x - box2.x === 16 && box3.y - box2.y === 16, 'arrow keys move the panel from the grip button');
const saved = await E(() => localStorage.getItem('vx:mcpos')); ok(!!saved, 'position remembered');
await p.mouse.move(10, 10); 
// shared angle mode
await p.click('#mcdeg'); ok((await E(() => window.__calcDeg())) === false && (await E(() => document.getElementById('mcdeg').textContent)) === 'RAD', 'DEG/RAD button toggles the shared angle mode');
await p.click('#mcdeg');
// layout at phone width
await p.setViewportSize({ width: 390, height: 844 }); await p.waitForTimeout(300);
const lay = await E(() => { const r = document.querySelector('.mcalc').getBoundingClientRect(); const small = [...document.querySelectorAll('.mcalc button')].filter(x => { const q = x.getBoundingClientRect(); return q.width < 43.5 || q.height < 43.5 }).length;
  return { l: r.left, r: r.right, t: r.top, bt: r.bottom, vw: document.documentElement.clientWidth, sw: document.documentElement.scrollWidth, small } });
ok(lay.l >= 0 && lay.r <= lay.vw && lay.t >= 0 && lay.bt <= 844, 'panel fits inside a 390x844 screen');
ok(lay.sw <= lay.vw, 'no horizontal page scroll with the calculator open');
ok(lay.small === 0, 'every calculator button is at least 44px');
// close with Escape returns focus to the toolbar button
await p.click('#mcdeg'); await p.click('.mcalc math-field'); await p.waitForFunction(() => document.activeElement === document.querySelector('.mcalc math-field'), null, { timeout: 2000 }).catch(() => {}); ok(await E(() => document.activeElement === document.querySelector('.mcalc math-field')), 'clicking into the field takes focus even when a button had it'); await p.keyboard.press('Escape'); await p.waitForTimeout(150);
ok(!(await E(() => !!document.querySelector('.mcalc'))) && (await E(() => document.activeElement && document.activeElement.id)) === 'tmath', 'Escape closes it and focus returns to the toolbar button');
// reopen is instant (already loaded) and closing the session closes it
const t0 = Date.now(); await p.click('#tmath'); await p.waitForSelector('.mcalc.in'); ok(Date.now() - t0 < 1500, 'second open is fast');
await E(() => closeSess()); await p.waitForTimeout(200);
ok(!(await E(() => !!document.querySelector('.mcalc'))), 'leaving the session closes the calculator');
ok(csp.length === 0, 'no Content-Security-Policy refusals ' + csp.join('|'));
ok(errs.length === 0, 'no page errors ' + errs.join('|'));
await b.close(); console.log(bad ? bad + ' FAILED' : 'all ok'); process.exit(bad ? 1 : 0);
