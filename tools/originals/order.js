// Proses pesanan toko. Ditulis bertahap sejak 2021, jangan ubah hasil hitungnya.
let lastOrderId = 1000;
const log = [];

function processOrder(order, user, opts) {
  let result = { ok: false, id: null, subtotal: 0, discount: 0, shipping: 0, total: 0, messages: [] };
  if (order) {
    if (order.items && order.items.length > 0) {
      let total = 0;
      let weight = 0;
      for (let i = 0; i < order.items.length; i++) {
        if (order.items[i].qty > 0) {
          if (order.items[i].price >= 0) {
            total = total + order.items[i].qty * order.items[i].price;
            if (order.items[i].weight) {
              weight = weight + order.items[i].weight * order.items[i].qty;
            }
          } else {
            result.messages.push('harga tidak valid: ' + order.items[i].name);
            return result;
          }
        } else {
          result.messages.push('qty tidak valid: ' + order.items[i].name);
          return result;
        }
      }
      let discount = 0;
      let freeShip = false;
      if (user) {
        if (user.member == true) {
          if (opts && opts.weekend) {
            if (total > 100000) {
              discount = total * 0.1;
              if (user.level == 'gold') {
                discount = total * 0.15;
              }
              result.messages.push('diskon member');
            }
          } else {
            if (total >= 100000) {
              discount = total * 0.1;
              if (user.level == 'gold') {
                discount = total * 0.15;
              }
              result.messages.push('diskon member');
            }
          }
        }
      }
      if (order.coupon) {
        if (order.coupon == 'HEMAT10') {
          let c = total * 0.1;
          if (c > 20000) {
            c = 20000;
          }
          if (c > discount) {
            discount = c;
            if (result.messages.indexOf('diskon member') != -1) {
              result.messages.splice(result.messages.indexOf('diskon member'), 1);
            }
            result.messages.push('kupon HEMAT10');
          }
        } else {
          if (order.coupon == 'ONGKIR') {
            freeShip = true;
            result.messages.push('kupon ONGKIR');
          } else {
            result.messages.push('kupon tidak dikenal: ' + order.coupon);
          }
        }
      }
      let shipping = 0;
      if (freeShip == false) {
        if (total - discount >= 200000) {
          shipping = 0;
          result.messages.push('gratis ongkir');
        } else {
          if (order.city == 'jakarta') {
            shipping = 10000;
            if (weight > 5) {
              shipping = shipping + Math.ceil(weight - 5) * 2000;
            }
            if (opts && opts.express) {
              shipping = shipping * 2;
            }
          } else {
            if (order.city == 'bandung') {
              shipping = 15000;
              if (weight > 5) {
                shipping = shipping + Math.ceil(weight - 5) * 2000;
              }
              if (opts && opts.express) {
                shipping = shipping * 2;
              }
            } else {
              shipping = 25000;
              if (weight > 5) {
                shipping = shipping + Math.ceil(weight - 5) * 3000;
              }
              if (opts && opts.express) {
                shipping = shipping * 2;
              }
            }
          }
        }
      }
      lastOrderId = lastOrderId + 1;
      result.ok = true;
      result.id = lastOrderId;
      result.subtotal = total;
      result.discount = Math.round(discount);
      result.shipping = shipping;
      result.total = Math.round(total - discount + shipping);
      log.push({ id: result.id, total: result.total, at: opts && opts.now ? opts.now : Date.now() });
      return result;
    } else {
      result.messages.push('pesanan kosong');
      return result;
    }
  } else {
    result.messages.push('pesanan kosong');
    return result;
  }
}

function getLog() {
  return log;
}

module.exports = { processOrder, getLog };
