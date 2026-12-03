import test from 'node:test';
import assert from 'node:assert/strict';

import { renderSite } from './render.mjs';
const base = { name: '김주안', githubUrl: 'https://github.com/juankimhaenet-max', tilUrl: 'https://app.notion.com/p/Daily-test', projects: [] };

test('empty projects produce no section or placeholder', () => {
  assert.equal(typeof renderSite, 'function', 'content renderer must exist');
  assert.equal(renderSite(base, '<main>{{name}}{{projects}}</main>'), '<main>김주안</main>');
});

test('a project can be added without optional links or tags', () => {
  assert.equal(typeof renderSite, 'function', 'content renderer must exist');
  const html = renderSite({ ...base, projects: [{ title: '첫 프로젝트', summary: '작은 실험' }] }, '{{projects}}');
  assert.match(html, /id="projects"/);
  assert.match(html, /첫 프로젝트/);
  assert.match(html, /작은 실험/);
  assert.doesNotMatch(html, /undefined|href=""|project-tags/);
});

test('content and project attributes are escaped without interpreting template tokens', () => {
  assert.equal(typeof renderSite, 'function', 'content renderer must exist');
  const html = renderSite({ ...base, name: '<script>"&{{name}}</script>', projects: [{ title: '<LLM>', summary: 'A & B', tags: ['<Python>'], repoUrl: 'https://example.com/?a=1&b=2' }] }, '<h1>{{name}}</h1>{{projects}}');
  assert.match(html, /&lt;script&gt;&quot;&amp;\{\{name\}\}&lt;\/script&gt;/);
  assert.match(html, /&lt;LLM&gt;/);
  assert.match(html, /A &amp; B/);
  assert.match(html, /&lt;Python&gt;/);
  assert.match(html, /href="https:\/\/example.com\/\?a=1&amp;b=2"/);
  assert.doesNotMatch(html, /<script>/);
});

test('unsafe content and project links are rejected during build', () => {
  assert.equal(typeof renderSite, 'function', 'content renderer must exist');
  assert.throws(() => renderSite({ ...base, tilUrl: 'javascript:alert(1)' }, '{{tilUrl}}'), /https?/i);
  assert.throws(() => renderSite({ ...base, projects: [{ title: 'x', summary: 'y', demoUrl: 'data:text/html,x' }] }, '{{projects}}'), /https?/i);
});

test('a misspelled template token fails visibly instead of publishing a blank value', () => {
  assert.equal(typeof renderSite, 'function', 'content renderer must exist');
  assert.throws(() => renderSite(base, '{{naem}}'), /naem/);
});
