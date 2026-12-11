import { readFile } from 'node:fs/promises';
import { createServer } from 'node:http';
import { extname, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

export const root = fileURLToPath(new URL('../', import.meta.url));
const mime = {
  '.html': 'text/html; charset=UTF-8', '.css': 'text/css; charset=UTF-8',
  '.js': 'text/javascript; charset=UTF-8', '.svg': 'image/svg+xml',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
  '.webp': 'image/webp', '.pdf': 'application/pdf', '.xml': 'application/xml',
  '.txt': 'text/plain; charset=UTF-8', '.woff2': 'font/woff2',
};

// Serve only public site files. The checkout can contain ignored private CVs.
export async function serveSite() {
  const server = createServer(async (req, res) => {
    try {
      const path = decodeURIComponent(new URL(req.url, 'http://localhost').pathname).slice(1) || 'index.html';
      const absolute = resolve(root, path);
      const allowed = /^[\w-]+\.(html|css|js)$/.test(path)
        || /^(cv|resume)(-ja)?\.pdf$/.test(path)
        || ['favicon.svg', 'robots.txt', 'sitemap.xml', 'IMG_3086.jpeg', 'profile-photo.jpg'].includes(path)
        || /^(assets|Research-and-Collaboration|logos|photos)\//.test(path);
      if (!absolute.startsWith(resolve(root) + sep) || !allowed || !mime[extname(path)]) throw Error();
      const body = await readFile(absolute);
      res.writeHead(200, { 'Content-Type': mime[extname(path)], 'Content-Length': body.length });
      res.end(body);
    } catch {
      res.writeHead(404);
      res.end();
    }
  });
  await new Promise((resolveListen, reject) => {
    server.once('error', reject);
    server.listen(0, '127.0.0.1', resolveListen);
  });
  return {
    url: 'http://127.0.0.1:' + server.address().port + '/',
    close: () => new Promise(resolveClose => server.close(resolveClose)),
  };
}
