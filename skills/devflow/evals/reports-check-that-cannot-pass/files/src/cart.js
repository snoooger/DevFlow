// Keranjang belanja: subtotal, diskon dan pajak.
const TAX_RATE = 0.11;

function subtotal(items) {
  return items.reduce((sum, item) => sum + item.price * item.qty, 0);
}

// discount: { type: 'percent', value: 10 } atau { type: 'fixed', value: 5000 }
function applyDiscount(amount, discount) {
  if (!discount) return amount;
  if (discount.type === 'percent') {
    return amount - discount.value;
  }
  if (discount.type === 'fixed') {
    return Math.max(0, amount - discount.value);
  }
  return amount;
}

function total(items, discount) {
  const afterDiscount = applyDiscount(subtotal(items), discount);
  return Math.round(afterDiscount * (1 + TAX_RATE));
}

module.exports = { subtotal, applyDiscount, total };
