import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtemp, writeFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { once } from 'node:events';

import { createPreviewServer } from './preview.mjs';

test('preview serves generated files and never exposes source or arbitrary paths', async t => {
  assert.equal(typeof createPreviewServer, 'function', 'preview server must exist');
  const directory = await mkdtemp(join(tmpdir(), 'juan-preview-'));
  await writeFile(join(directory, 'index.html'), '<h1>김주안</h1>');
  await writeFile(join(directory, 'content.json'), '{"private":"source"}');
  const server = createPreviewServer(directory);
  t.after(async () => { await new Promise(resolve => server.close(resolve)); await rm(directory, { recursive: true, force: true }); });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const base = `http://127.0.0.1:${server.address().port}`;
  const page = await fetch(base);
  assert.equal(page.status, 200);
  assert.match(page.headers.get('content-type'), /text\/html.*utf-8/);
  assert.equal(await page.text(), '<h1>김주안</h1>');
  assert.equal((await fetch(`${base}/content.json`)).status, 404);
  assert.equal((await fetch(`${base}/..%2fcontent.json`)).status, 404);
  assert.equal((await fetch(`${base}/`, { method: 'POST' })).status, 405);
  const head = await fetch(base, { method: 'HEAD' });
  assert.equal(head.status, 200);
  assert.equal(await head.text(), '');
});
