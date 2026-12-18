// Semua isi halaman dirender di browser.
const data = {
  name: 'Rapi Laundry',
  tagline: 'Laundry kiloan antar jemput di Depok',
  intro: 'Cucian dijemput, dicuci terpisah per pelanggan, disetrika, lalu diantar kembali dalam 24 jam. Melayani Beji, Margonda, Kukusan dan Pondok Cina sejak 2019.',
  services: [
    { name: 'Cuci kering setrika', price: 'Rp 8.000 per kg', note: 'Selesai 24 jam, minimal 3 kg' },
    { name: 'Express 6 jam', price: 'Rp 14.000 per kg', note: 'Masuk sebelum jam 12 siang' },
    { name: 'Bed cover dan selimut', price: 'Rp 25.000 per lembar', note: 'Selesai 2 hari' },
    { name: 'Setrika saja', price: 'Rp 5.000 per kg', note: 'Selesai 24 jam' },
  ],
  steps: ['Pesan lewat WhatsApp', 'Kurir menjemput dan menimbang di depan Anda', 'Cucian diantar kembali, bayar tunai atau QRIS'],
  address: 'Jl. Margonda Raya No. 214, Beji, Depok 16423',
  phone: '+62 000-0000-0000',
  hours: 'Setiap hari 07.00 sampai 21.00',
  pickup: 'Antar jemput gratis dalam radius 3 km',
};

const app = document.getElementById('app');
app.innerHTML = `
  <header><img src="logo.svg"><div class="title">${data.name}</div></header>
  <section class="hero"><div class="big">${data.tagline}</div><p>${data.intro}</p>
  <a class="btn" href="https://wa.me/620000000000">Pesan lewat WhatsApp</a></section>
  <section><div class="h">Layanan dan harga</div>
  ${data.services.map(s => `<div class="card"><b>${s.name}</b><span>${s.price}</span><i>${s.note}</i></div>`).join('')}</section>
  <section><div class="h">Cara pesan</div><ol>${data.steps.map(s => `<li>${s}</li>`).join('')}</ol></section>
  <footer><div>${data.address}</div><div>${data.phone}</div><div>${data.hours}</div><div>${data.pickup}</div><img src="toko.svg"></footer>
`;
