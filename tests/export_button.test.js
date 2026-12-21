const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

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
