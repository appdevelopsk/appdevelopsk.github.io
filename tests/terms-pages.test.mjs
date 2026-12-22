// Per-app Terms of Use pages linked from Google Play's trader status form.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readdirSync, readFileSync, statSync } from 'node:fs';

const dirs = readdirSync('terms').filter((d) => statSync(`terms/${d}`).isDirectory());

test('there is a terms page for every app', () => {
  assert.ok(dirs.length >= 100, `only ${dirs.length} terms pages`);
});

for (const d of dirs) {
  test(`terms/${d}/ is a public, self-contained terms page`, () => {
    const html = readFileSync(`terms/${d}/index.html`, 'utf8');
    assert.match(html, /^<!DOCTYPE html>/i);
    assert.match(html, /<title>Terms of Use - [^<]+<\/title>/);
    assert.ok(html.includes(`<link rel="canonical" href="https://appdevelopsk.com/terms/${d}/">`), 'canonical must match its folder');
    assert.doesNotMatch(html, /noindex/i);
    assert.doesNotMatch(html, /http-equiv="refresh"/i);
    assert.doesNotMatch(html, /apps\.apple\.com/);
    assert.doesNotMatch(html, /yahoo\.co\.jp|skky1839/);
    assert.match(html, /mailto:app\.?develop\.?sk@gmail\.com/);
  });
}
