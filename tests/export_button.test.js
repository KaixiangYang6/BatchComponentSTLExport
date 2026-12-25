const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

test('Chinese label survives progress, reset and missing Fusion bridge', () => {
  const html = fs.readFileSync(path.join(__dirname, '../resources/export_button.html'), 'utf8');
  const button = { addEventListener(name, callback) { this[name] = callback; } };
  const window = { location: { hash: '#zh-CN' }, setTimeout() {} };
  const document = { documentElement: {}, getElementById: () => button };
  const context = { window, document };
  vm.runInNewContext(html.split('<script>')[1].split('</script>')[0], context);
  assert.equal(button.textContent, '导出选中部件');
  button.click();
  assert.equal(button.textContent, '无法连接到 Fusion');
  context.adsk = { fusionSendData: () => new Promise(() => {}) };
  button.click();
  assert.equal(button.textContent, '正在导出…');
  window.fusionJavaScriptHandler.handle('reset_export', '');
  assert.equal(button.textContent, '导出选中部件');
});

test('retry after lost response, stale completion, rejection or bridge error', async () => {
  const html = fs.readFileSync(path.join(__dirname, '../resources/export_button.html'), 'utf8');
  const button = { addEventListener(name, callback) { this[name] = callback; } };
  const window = {};
  const pending = [];
  const adsk = {
    fusionSendData() {
      return new Promise((resolve, reject) => pending.push({resolve, reject}));
    }
  };
  vm.runInNewContext(html.split('<script>')[1].split('</script>')[0], {
    document: {getElementById: () => button}, window, adsk
  });
  button.click();
  button.click();
  assert.equal(pending.length, 1);
  assert.equal(button.disabled, true);
  window.fusionJavaScriptHandler.handle('reset_export', '');
  assert.equal(button.disabled, false);
  button.click();
  pending[0].resolve('NO_EXPORT');
  await Promise.resolve();
  assert.equal(button.disabled, true);
  pending[1].reject(new Error('failed'));
  await Promise.resolve();
  assert.equal(button.disabled, false);
  adsk.fusionSendData = () => { throw new Error('bridge'); };
  button.click();
  assert.equal(button.disabled, false);
  assert.equal(button.textContent, 'Export Selected');
});
