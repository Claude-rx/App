// serve.mjs: a tiny static server for the screenshot tools, so pages load over HTTP as they do online
// (over file:// Chromium refuses the font preloads). Rooted at the page's folder; follows the site/assets symlink.
import http from 'node:http';
import path from 'node:path';
import fs from 'node:fs';

const TYPES = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.svg': 'image/svg+xml',
  '.webp': 'image/webp', '.png': 'image/png', '.jpg': 'image/jpeg', '.ico': 'image/x-icon', '.json': 'application/json',
  '.woff2': 'font/woff2', '.mp4': 'video/mp4' };

export async function serve(page) {
  const root = path.dirname(path.resolve(page));
  const entry = path.basename(page);
  const server = http.createServer((req, res) => {
    const url = decodeURIComponent(new URL(req.url, 'http://x').pathname);
    const file = path.join(root, url === '/' ? entry : url);
    if (!file.startsWith(root) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) { res.writeHead(404); return res.end('not found'); }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream' });
    fs.createReadStream(file).pipe(res);
  });
  await new Promise(r => server.listen(0, '127.0.0.1', r));
  return { url: `http://127.0.0.1:${server.address().port}/${encodeURIComponent(entry)}`, close: () => server.close() };
}
