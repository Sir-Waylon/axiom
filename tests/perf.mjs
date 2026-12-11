// Performance audit: load the built app in Chromium with a 4x CPU slowdown (about an iPad-class budget), report timings, long tasks and the hottest functions at boot.
// Usage: node tests/perf.mjs [--json out.json] [--route /app/apex/]
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import { createRequire } from 'node:module';
const { chromium } = createRequire(new URL('./x.mjs', import.meta.url))('playwright');
const root = path.resolve(new URL('../site', import.meta.url).pathname); const route = process.argv.includes('--route') ? process.argv[process.argv.indexOf('--route') + 1] : '/app/apex/';
const mime = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.woff': 'font/woff', '.json': 'application/json', '.webmanifest': 'application/manifest+json', '.png': 'image/png' };
const server = http.createServer((req, res) => { let p = decodeURIComponent(new URL(req.url, 'http://x').pathname); if (p.endsWith('/')) p += 'index.html'; const f = path.join(root, p);
  if (!f.startsWith(root) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end('nf') }
  const ext = path.extname(f); const body = fs.readFileSync(f); const h = { 'content-type': mime[ext] || 'application/octet-stream' };
  if (/\.(js|css|html|svg|json)$/.test(ext) && /br/.test(req.headers['accept-encoding'] || '')) { h['content-encoding'] = 'br'; res.writeHead(200, h); return res.end(zlib.brotliCompressSync(body, { params: { [zlib.constants.BROTLI_PARAM_QUALITY]: 5 } })) }
  res.writeHead(200, h); res.end(body) });
await new Promise(r => server.listen(0, r)); const url = `http://localhost:${server.address().port}${route}`;
const browser = await chromium.launch(); const rows = [];
for (let run = 0; run < (+process.env.RUNS || 3); run++) {
  const ctx = await browser.newContext({ viewport: { width: 820, height: 1180 }, serviceWorkers: 'block' }); const page = await ctx.newPage(); const cdp = await ctx.newCDPSession(page);
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 }); await cdp.send('Profiler.enable'); await cdp.send('Profiler.setSamplingInterval', { interval: 500 }); await cdp.send('Profiler.start');
  await page.addInitScript(() => { window.__lt = []; try { new PerformanceObserver(l => l.getEntries().forEach(e => window.__lt.push(e.duration))).observe({ type: 'longtask', buffered: true }) } catch (e) { } });
  const t0 = Date.now(); await page.goto(url, { waitUntil: 'load' }); await page.waitForFunction(() => document.body.children.length > 3 || document.querySelector('.card,.cont,button'), null, { timeout: 60000 }); const tUsable = Date.now() - t0;
  const prof = (await cdp.send('Profiler.stop')).profile;
  const m = await page.evaluate(() => { const n = performance.getEntriesByType('navigation')[0], fcp = performance.getEntriesByName('first-contentful-paint')[0], res = performance.getEntriesByType('resource');
    return { dcl: n.domContentLoadedEventEnd, load: n.loadEventEnd, fcp: fcp ? fcp.startTime : null, transfer: res.reduce((a, r) => a + (r.transferSize || 0), 0), requests: res.length, longTasks: window.__lt.length, longest: Math.max(0, ...window.__lt), tbt: window.__lt.reduce((a, d) => a + Math.max(0, d - 50), 0), heapMB: performance.memory ? performance.memory.usedJSHeapSize / 1048576 : null, dom: document.getElementsByTagName('*').length } });
  const self = new Map(); const nodes = new Map(prof.nodes.map(n => [n.id, n])); const dt = prof.timeDeltas;
  prof.samples.forEach((id, i) => { const n = nodes.get(id), k = (n.callFrame.functionName || '(anon)') + ' ' + path.basename(n.callFrame.url || '') + ':' + n.callFrame.lineNumber; self.set(k, (self.get(k) || 0) + dt[i] / 1000) });
  const top = [...self.entries()].sort((a, b) => b[1] - a[1]).slice(0, 8).map(([k, v]) => [k, +v.toFixed(0)]);
  rows.push({ run, usable: tUsable, ...m, top }); await ctx.close();
}
await browser.close(); server.close();
const med = k => { const v = rows.map(r => r[k]).filter(x => x != null).sort((a, b) => a - b); return v[Math.floor(v.length / 2)] };
const out = { route, cpuSlowdown: 4, median: Object.fromEntries(['usable', 'dcl', 'load', 'fcp', 'transfer', 'requests', 'longTasks', 'longest', 'tbt', 'heapMB', 'dom'].map(k => [k, +(med(k) || 0).toFixed(1)])), hottest: rows[1].top };
console.log(JSON.stringify(out, null, 1)); if (process.argv.includes('--json')) fs.writeFileSync(process.argv[process.argv.indexOf('--json') + 1], JSON.stringify(out, null, 1));
