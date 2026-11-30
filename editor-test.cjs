const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

const controls = new Map();
const blobs = [];
const downloads = [];
const timers = [];

function control(id) {
  if (!controls.has(id)) controls.set(id, { id, disabled: false, value: '', files: [] });
  return controls.get(id);
}

class MockBlob {
  constructor(parts, options = {}) {
    this.parts = parts;
    this.type = options.type;
  }
  async text() { return this.parts.join(''); }
}

const sandbox = {
  Blob: MockBlob,
  URL: {
    createObjectURL(blob) { blobs.push(blob); return `blob:test-${blobs.length}`; },
    revokeObjectURL(url) { timers.push(url); },
  },
  setTimeout(callback, delay) { timers.push({ callback, delay }); },
  document: {
    getElementById: control,
    createElement(tag) {
      assert.equal(tag, 'a');
      return { click() { downloads.push({ href: this.href, filename: this.download }); } };
    },
  },
};

const html = fs.readFileSync('editor/index.html', 'utf8');
const script = html.match(/<script>([\s\S]*?)<\/script>/)?.[1];
assert.ok(script, 'editor/index.html must contain its script');
vm.runInNewContext(script, sandbox, { filename: 'editor/index.html' });

const original = fs.readFileSync('site/cheap-date-nights/data/cheap-date-menu.json', 'utf8');
const originalMenu = JSON.parse(original);

async function loadMenu(raw = original) {
  control('file').files = [{ text: async () => raw }];
  await control('file').onchange();
}

async function run() {
  await loadMenu();
  assert.equal(control('draft').value, original, 'file load should preserve the original JSON');
  assert.equal(control('rollback').disabled, false, 'rollback should be enabled after load');
  assert.equal(control('save').disabled, true, 'download should wait for validation');

  control('preview').onclick();
  assert.match(control('status').textContent, /Valid/);
  assert.match(control('output').textContent, /Paused/);
  assert.match(control('output').textContent, /Chicken Parmesan Sandwich/);
  assert.match(control('output').textContent, /Böen Pinot Noir 2023/);
  assert.equal(control('save').disabled, false, 'valid data should enable download');

  control('save').onclick();
  assert.equal(downloads[0].filename, 'cheap-date-menu.json');
  assert.deepEqual(JSON.parse(await blobs[0].text()), JSON.parse(original));

  control('draft').value = original.replace('Chicken Parmesan Sandwich', 'Updated entrée');
  control('draft').oninput();
  assert.equal(control('save').disabled, true, 'editing should invalidate an earlier preview');
  control('preview').onclick();
  assert.equal(control('save').disabled, false);
  assert.match(control('output').textContent, /Updated entrée/);

  control('rollback').onclick();
  assert.equal(downloads[1].filename, 'cheap-date-menu.json');
  assert.equal(await blobs[1].text(), original, 'rollback should download the untouched original');

  const activeFutureMenu = JSON.parse(original);
  activeFutureMenu.active = true;
  activeFutureMenu.validThrough = '2099-12-31';
  activeFutureMenu.sections[0].items[0].pairings = [{ label: 'Wine', name: 'Test Pinot', description: 'California' }];
  control('draft').value = JSON.stringify(activeFutureMenu);
  control('draft').oninput();
  control('preview').onclick();
  assert.equal(control('save').disabled, false, 'a valid future menu should be publishable');
  assert.match(control('output').textContent, /Active/);
  assert.match(control('output').textContent, /Wine: Test Pinot — California/);

  const invalidCases = [
    '{}',
    original.replace('"active": false', '"active": "false"'),
    original.replace(originalMenu.validThrough, 'not-a-date'),
    original.replace(originalMenu.validThrough, '2026-02-31'),
    original.replace(JSON.stringify(originalMenu.sections[0].items[0].name), '" "'),
  ];
  for (const invalid of invalidCases) {
    control('draft').value = invalid;
    control('draft').oninput();
    control('preview').onclick();
    assert.equal(control('save').disabled, true, 'invalid data must not be downloadable');
  }

  const expiredActiveMenu = JSON.parse(original);
  expiredActiveMenu.active = true;
  expiredActiveMenu.validThrough = '2000-01-01';
  control('draft').value = JSON.stringify(expiredActiveMenu);
  control('draft').oninput();
  control('preview').onclick();
  assert.equal(control('save').disabled, true, 'an expired menu must not be activated');
  assert.match(control('status').textContent, /today or a future date/);

  console.log('Editor source tests passed: load, preview, edit invalidation, active/paused menus, date validation, pairings, JSON export, rollback');
}

run().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
