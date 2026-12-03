import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = dirname(fileURLToPath(import.meta.url));
const routes = new Map([
  ['/', ['index.html', 'text/html; charset=utf-8']],
  ['/index.html', ['index.html', 'text/html; charset=utf-8']],
  ['/styles.css', ['styles.css', 'text/css; charset=utf-8']],
  ['/favicon.svg', ['favicon.svg', 'image/svg+xml']],
  ['/mascot.js', ['mascot.js', 'text/javascript; charset=utf-8']],
  ['/assets/juan-mascot.png', ['assets/juan-mascot.png', 'image/png']],
  ['/assets/juan-mascot-wave.png', ['assets/juan-mascot-wave.png', 'image/png']]
]);

export function createPreviewServer(directory = join(root, 'dist')) {
  return createServer(async (request, response) => {
    if (!['GET', 'HEAD'].includes(request.method)) {
      response.writeHead(405, { Allow: 'GET, HEAD' }).end();
      return;
    }
    const route = routes.get((request.url ?? '/').split('?')[0]);
    if (!route) { response.writeHead(404).end('Not found'); return; }
    try {
      const body = await readFile(join(directory, route[0]));
      response.writeHead(200, {
        'Content-Type': route[1], 'Content-Length': body.length,
        'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff'
      });
      response.end(request.method === 'HEAD' ? undefined : body);
    } catch {
      response.writeHead(404).end('Build first: npm run build');
    }
  });
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const port = Number(process.env.PORT || 4173);
  const server = createPreviewServer();
  server.on('error', error => { console.error(error.message); process.exitCode = 1; });
  server.listen(port, '127.0.0.1', () => console.log(`Portfolio preview: http://localhost:${server.address().port}`));
}
