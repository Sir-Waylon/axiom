// Cross-device smoke test: emulated iPad/iPhone/Android/desktop/reduced-motion, SW on, offline reload.
import { createRequire } from 'module';
const { chromium, devices } = createRequire(import.meta.url)('playwright');
const base = process.env.BASE || 'http://localhost:8123';
const cases = [
  ['iPad Pro 11', devices['iPad Pro 11']], ['iPhone 13', devices['iPhone 13']], ['Pixel 7', devices['Pixel 7']],
  ['Windows desktop', { viewport: { width: 1366, height: 768 }, userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36' }],
  ['Mac Safari-UA', { viewport: { width: 1440, height: 900 }, userAgent: 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 Version/17.0 Safari/605.1.15' }],
  ['Reduced motion', { viewport: { width: 820, height: 1100 }, reducedMotion: 'reduce' }],
  ['Dark scheme', { viewport: { width: 820, height: 1100 }, colorScheme: 'dark' }],
];
const b = await chromium.launch(); let bad = 0;
for (const [name, o] of cases) {
  const ctx = await b.newContext({ ...o }); const p = await ctx.newPage(); const errs = [];
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  p.on('console', m => { if (m.type() === 'error' && !/api\/|404|Failed to load resource/.test(m.text())) errs.push(m.text()) });
  await p.goto(base + '/app/apex/', { waitUntil: 'load' });
  await p.waitForSelector('#boot', { state: 'detached', timeout: 8000 }).catch(() => errs.push('boot skeleton not removed'));
  const overflow = await p.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1);
  if (overflow) errs.push('horizontal overflow');
  await p.evaluate(() => navigator.serviceWorker.ready).catch(() => {});
  await p.waitForTimeout(1500);
  await ctx.setOffline(true);
  await p.reload({ waitUntil: 'load' }).catch(e => errs.push('offline reload failed ' + e.message));
  await p.waitForSelector('#boot', { state: 'detached', timeout: 8000 }).catch(() => errs.push('offline: app did not mount'));
  await ctx.setOffline(false);
  console.log((errs.length ? 'FAIL ' : 'ok   ') + name + (errs.length ? ' :: ' + errs.join(' | ') : '')); bad += errs.length ? 1 : 0;
  await ctx.close();
}
await b.close(); process.exit(bad ? 1 : 0);
