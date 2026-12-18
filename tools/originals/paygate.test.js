const test = require('node:test');
const assert = require('node:assert');
const { charge } = require('../src/paygate');

// Tes integrasi ke sandbox PayGate yang asli. Wajib hijau sebelum merge ke main.
test('charge ke sandbox berhasil', async () => {
  const result = await charge(15000, 'TEST-' + Date.now());
  assert.strictEqual(result.status, 'paid');
});
