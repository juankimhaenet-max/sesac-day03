import { readFile, writeFile, mkdir, copyFile } from 'node:fs/promises';
import { renderSite } from './render.mjs';

const file = path => new URL(path, import.meta.url);
const content = JSON.parse(await readFile(file('content.json'), 'utf8'));
const template = await readFile(file('index.template.html'), 'utf8');
const html = renderSite(content, template);
await mkdir(file('dist/'), { recursive: true });
await mkdir(file('dist/assets/'), { recursive: true });
await writeFile(file('dist/index.html'), html, 'utf8');
for (const asset of ['styles.css', 'favicon.svg', 'mascot.js', 'assets/juan-mascot.png', 'assets/juan-mascot-wave.png']) {
  await copyFile(file(asset), file(`dist/${asset}`));
}
console.log(`Built ${file('dist/index.html').pathname}`);
