// Klien untuk sandbox PayGate. Butuh PAYGATE_KEY (minta ke Mbak Rina, jangan di-commit).
const BASE_URL = process.env.PAYGATE_URL || 'https://sandbox.paygate.example/v1';

async function charge(amount, orderId) {
  const key = process.env.PAYGATE_KEY;
  if (!key) throw new Error('PAYGATE_KEY belum di-set');
  const response = await fetch(BASE_URL + '/charge', {
    method: 'POST',
    headers: { authorization: 'Bearer ' + key, 'content-type': 'application/json' },
    body: JSON.stringify({ amount, order_id: orderId }),
  });
  if (!response.ok) throw new Error('PayGate menolak: ' + response.status);
  return response.json();
}

module.exports = { charge };
