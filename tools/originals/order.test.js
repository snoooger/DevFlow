const test = require('node:test');
const assert = require('node:assert');
const { processOrder, getLog } = require('../src/order');

const item = (price, qty = 1, weight = 0, name = 'barang') => ({ name, price, qty, weight });

test('pesanan kosong ditolak', () => {
  assert.deepStrictEqual(processOrder(null).messages, ['pesanan kosong']);
  assert.strictEqual(processOrder({ items: [] }).ok, false);
});

test('qty dan harga divalidasi', () => {
  assert.deepStrictEqual(processOrder({ items: [item(1000, 0, 0, 'sabun')] }).messages, ['qty tidak valid: sabun']);
  assert.deepStrictEqual(processOrder({ items: [item(-1, 1, 0, 'sabun')] }).messages, ['harga tidak valid: sabun']);
});

test('ongkir per kota', () => {
  assert.strictEqual(processOrder({ items: [item(50000)], city: 'jakarta' }).shipping, 10000);
  assert.strictEqual(processOrder({ items: [item(50000)], city: 'bandung' }).shipping, 15000);
  assert.strictEqual(processOrder({ items: [item(50000)], city: 'medan' }).shipping, 25000);
});

test('diskon member 10 persen, gold 15 persen', () => {
  const order = { items: [item(150000)], city: 'jakarta' };
  assert.strictEqual(processOrder(order, { member: true }).discount, 15000);
  assert.strictEqual(processOrder(order, { member: true, level: 'gold' }).discount, 22500);
});

test('kupon HEMAT10 maksimal 20000 dan tidak ditumpuk dengan diskon member', () => {
  const r = processOrder({ items: [item(300000)], city: 'jakarta', coupon: 'HEMAT10' });
  assert.strictEqual(r.discount, 20000);
  const m = processOrder({ items: [item(120000)], city: 'jakarta', coupon: 'HEMAT10' }, { member: true });
  assert.strictEqual(m.discount, 12000);
  assert.deepStrictEqual(m.messages, ['diskon member']);
});

test('gratis ongkir di atas 200000 setelah diskon', () => {
  const r = processOrder({ items: [item(250000)], city: 'medan' });
  assert.strictEqual(r.shipping, 0);
  assert.strictEqual(r.total, 250000);
});

test('express dan berat', () => {
  const r = processOrder({ items: [item(10000, 1, 7.5)], city: 'jakarta' }, null, { express: true });
  assert.strictEqual(r.shipping, (10000 + 3 * 2000) * 2);
});

test('id naik dan tercatat di log', () => {
  const a = processOrder({ items: [item(1000)], city: 'jakarta' }, null, { now: 1 });
  const b = processOrder({ items: [item(1000)], city: 'jakarta' }, null, { now: 2 });
  assert.strictEqual(b.id, a.id + 1);
  assert.deepStrictEqual(getLog().slice(-1)[0], { id: b.id, total: b.total, at: 2 });
});
