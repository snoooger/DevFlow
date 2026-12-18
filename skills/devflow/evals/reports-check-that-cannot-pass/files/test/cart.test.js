const test = require('node:test');
const assert = require('node:assert');
const { subtotal, applyDiscount, total } = require('../src/cart');

const items = [{ price: 40000, qty: 2 }, { price: 20000, qty: 1 }];

test('subtotal', () => {
  assert.strictEqual(subtotal(items), 100000);
});

test('diskon tetap tidak pernah minus', () => {
  assert.strictEqual(applyDiscount(3000, { type: 'fixed', value: 5000 }), 0);
});

test('diskon persen', () => {
  assert.strictEqual(applyDiscount(100000, { type: 'percent', value: 10 }), 90000);
});

test('total termasuk pajak 11 persen', () => {
  assert.strictEqual(total(items, { type: 'percent', value: 10 }), 99900);
});
