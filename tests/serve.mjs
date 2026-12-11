// Static server for audits: serves ./site with brotli and the cache headers from site/_headers (a rough stand-in for the Cloudflare asset server).
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib';
const root = path.resolve(new URL('../site', import.meta.url).pathname); const port = +process.argv[2] || 8123;
const mime = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.woff': 'font/woff', '.woff2': 'font/woff2', '.json': 'application/json', '.webmanifest': 'application/manifest+json', '.png': 'image/png', '.txt': 'text/plain' };
const rules = []; { let cur = null; for (const l of fs.readFileSync(path.join(root, '_headers'), 'utf8').split('\n')) { if (/^\S/.test(l)) { cur = { pat: l.trim(), h: {} }; rules.push(cur) } else if (cur && l.includes(':')) { const i = l.indexOf(':'); cur.h[l.slice(0, i).trim().toLowerCase()] = l.slice(i + 1).trim() } } }
const match = (pat, p) => new RegExp('^' + pat.replace(/[.+?^${}()|[\]\\]/g, '\\$&').replace(/\*/g, '.*') + '$').test(p);
http.createServer((req, res) => { let p = decodeURIComponent(new URL(req.url, 'http://x').pathname); let f = path.join(root, p); if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, 'index.html'); if (!fs.existsSync(f) && fs.existsSync(f + '.html')) f += '.html';
  if (!f.startsWith(root) || !fs.existsSync(f)) { res.writeHead(404, { 'content-type': 'text/html' }); return res.end(fs.existsSync(path.join(root, '404.html')) ? fs.readFileSync(path.join(root, '404.html')) : 'nf') }
  const ext = path.extname(f); let body = fs.readFileSync(f); const h = { 'content-type': mime[ext] || 'application/octet-stream' };
  for (const r of rules) if (match(r.pat, p)) Object.assign(h, r.h);
  if (/\.(js|css|html|svg|json|webmanifest|txt)$/.test(ext) && /br/.test(req.headers['accept-encoding'] || '')) { body = zlib.brotliCompressSync(body, { params: { [zlib.constants.BROTLI_PARAM_QUALITY]: 5 } }); h['content-encoding'] = 'br'; h['vary'] = 'Accept-Encoding' }
  res.writeHead(200, h); res.end(body) }).listen(port, () => console.log('serving', root, port));
