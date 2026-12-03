import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';

function luminance(hex) {
  const rgb = hex.match(/[a-f\d]{2}/gi).map(value => parseInt(value, 16) / 255)
    .map(value => value <= .04045 ? value / 12.92 : ((value + .055) / 1.055) ** 2.4);
  return rgb[0] * .2126 + rgb[1] * .7152 + rgb[2] * .0722;
}

test('informational small text meets 4.5:1 contrast on its card background', async () => {
  const css = await readFile(new URL('styles.css', import.meta.url), 'utf8');
  const pairs = [
    ['.hero-description', '#e9e3f3'], ['.role', '#f0e9df'],
    ['.curiosity', '#e6ece6'], ['.food', '#f4e7da'],
    ['.section-label', '#ffffff'], ['.identity .eyebrow', '#f0e9df'], ['footer', '#f6f5f8']
  ];
  for (const [selector, background] of pairs) {
    const escaped = selector.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    const rule = css.match(new RegExp(`(?:^|\\n)${escaped}\\s*\\{([^}]+)\\}`));
    assert.ok(rule, `${selector} style exists`);
    const color = rule[1].match(/(?:^|;)\s*color:\s*(#[a-f\d]{6})/i)?.[1];
    assert.ok(color, `${selector} has an explicit text color`);
    const values = [luminance(color), luminance(background)].sort((a, b) => b - a);
    const ratio = (values[0] + .05) / (values[1] + .05);
    assert.ok(ratio >= 4.5, `${selector}: ${ratio.toFixed(2)}:1 must be at least 4.5:1`);
  }
});
