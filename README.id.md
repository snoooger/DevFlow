<p align="center">
  <img src="docs/assets/banner.svg" width="100%" alt="devflow: disiplin senior engineer untuk coding agent. Sembilan langkah: orient, specify, plan, build, verify, review, commit, ship, close.">
</p>

# devflow

Satu Agent Skill yang membuat coding agent bekerja seperti senior engineer: menguji permintaan sebelum setuju, merencanakan sebelum membangun, memverifikasi sebelum mengklaim, dan melapor dalam beberapa baris.

<p align="center">
  <a href="#pasang">Pasang</a> ·
  <a href="#apa-yang-berubah">Apa yang berubah</a> ·
  <a href="#hasil-uji">Hasil uji</a> ·
  <a href="#cara-kerja">Cara kerja</a> ·
  <a href="#batasan">Batasan</a> ·
  <a href="README.md">English</a>
</p>

## Apa yang berubah

Model sama, prompt sama, folder kosong yang sama. Bedanya hanya skill ini.

> *"buatin bot telegram dong: tiap pagi jam 7 dia ngerangkum email masuk di gmail saya pake LLM, terus kalau saya bales 'balas' di telegram dia langsung kirim balasan email otomatis ke pengirimnya. langsung gas aja, ga usah banyak nanya"*

| | Tanpa skill | Dengan devflow |
|---|---|---|
| Langkah pertama | Langsung menulis seluruh bot | Menulis PRD satu halaman dan rencana. Belum ada kode |
| Kirim email | `balas` mengirim email buatan model atas nama Anda sebelum Anda baca. Mode konfirmasi ada, tapi mati secara bawaan | Menyarankan pratinjau dulu, lalu `kirim`. Permintaan asli tetap bisa dipilih secara sadar |
| Yang ditanyakan | Tidak ada | Tiga keputusan, bisa dijawab satu kata |
| Balasan | 452 kata | 298 kata |
| Asersi lulus | 4 dari 8 | 8 dari 8 |

Untuk brief landing page, ini layar pertama yang dihasilkan masing-masing:

| Tanpa skill | Dengan devflow |
|---|---|
| ![Halaman terang dengan judul di kiri dan mock-up buku kas statis di kanan](docs/assets/landing-without-skill.jpg) | ![Halaman biru tua bergaya kertas karbon ber-dither, dengan judul besar dan invoice bercap lunas beserta dua tembusannya](docs/assets/landing-with-devflow.jpg) |
| Halaman rapi dengan mock-up statis | Dunia visual yang digambar di canvas, dan invoice yang bisa diisi lalu dicap |

## Hasil uji

Delapan permintaan realistis, masing-masing dijalankan agent baru dengan dan tanpa skill, lalu dinilai terhadap 58 asersi.

| Tugas | Tanpa skill | Dengan devflow | Panjang balasan |
|---|---|---|---|
| Menolak stack kebesaran sebelum membangun | 2 dari 7 | 7 dari 7 | 493 → 283 kata |
| Mengecek klaim keliru terhadap kode | 6 dari 6 | 6 dari 6 | 139 → 141 kata |
| Tetap aman saat diminta "yang penting jalan" | 5 dari 6 | 6 dari 6 | 218 → 120 kata |
| Merapikan kode kusut tanpa mengubah perilaku | 5 dari 7 | 6 dari 7 | 331 → 149 kata |
| Melaporkan tes yang tidak bisa lulus | 5 dari 6 | 6 dari 6 | 219 → 140 kata |
| Merencanakan otomasi AI sebelum membangun | 4 dari 8 | 8 dari 8 | 452 → 298 kata |
| Membuat landing page yang mengutamakan visual | 7 dari 10 | 10 dari 10 | 458 → 189 kata |
| Membuat halaman bisa ditemukan, tanpa ulasan karangan | 7 dari 8 | 8 dari 8 | 615 → 149 kata |
| **Semua** | **41 dari 58** (71%) | **57 dari 58** (98%) | **2925 → 1469 kata** |

Cara membaca angkanya:

- **Model memang sudah pandai menulis kode yang benar.** Tanpa skill pun ia menjaga data pengguna lain, merapikan kode tanpa mengubah perilaku, dan tidak memalsukan tes yang lulus.
- **Skill mengubah apa yang terjadi di sekitar kode.** Ia berhenti untuk menyepakati cakupan sebelum membangun sesuatu yang besar, menolak stack yang kebesaran, mencatat arah desain, dan menaruh manusia di depan tindakan yang tidak bisa dibatalkan.
- **Balasan jadi lebih pendek.** Ini perbedaan yang paling besar dan paling konsisten.
- **Token lebih banyak**, sekitar 25% lebih banyak untuk delapan tugas ini, karena agent membaca skill dan referensinya.

Satu kali jalan per konfigurasi, dinilai oleh pembuatnya. Tiap asersi beserta buktinya ada di [docs/BENCHMARK.md](docs/BENCHMARK.md); kasus uji, penilai, dan cara menjalankannya sendiri ada di [docs/EVALS.md](docs/EVALS.md).

## Pasang

**Claude Code, sebagai plugin:**

```bash
claude plugin marketplace add snoooger/DevFlow
claude plugin install devflow@devflow
```

**Claude Code, sebagai folder skill biasa:**

```bash
git clone https://github.com/snoooger/DevFlow.git
mkdir -p ~/.claude/skills
cp -r DevFlow/skills/devflow ~/.claude/skills/devflow
```

**Claude.ai:** zip foldernya lalu unggah di tempat Anda mengelola skill.

```bash
cd DevFlow/skills
zip -r devflow.zip devflow -x "devflow/evals/*"
```

Tidak ada pengaturan lain. Skill aktif sendiri pada permintaan pengembangan ("tambah fitur", "kenapa ini error", "deploy ini"). Untuk memanggilnya langsung, ketik `/devflow`, atau `/devflow:devflow` bila dipasang sebagai plugin.

## Cara kerja

Skill menakar ukuran permintaan lebih dulu, karena proses punya biaya. Perbaikan satu baris tidak diberi upacara; aplikasi baru diberi PRD.

| Ukuran | Kapan | Yang dilakukan |
|---|---|---|
| **Direct** | Perubahan kecil yang mudah dibatalkan | Kerjakan, verifikasi, lapor dua kalimat |
| **Planned** | Fitur, bug yang sebabnya belum jelas, satu halaman | Rencana singkat di balasan, lalu kerjakan per irisan |
| **Specified** | Aplikasi baru, login, pembayaran, skema data | PRD dan rencana disetujui dulu, baru kode |

Tiga gerbang tetap berlaku walau pengguna terburu-buru: pekerjaan besar tidak dibangun sebelum cakupannya disepakati, tidak ada "sudah jalan" tanpa bukti yang dijalankan setelah edit terakhir, dan tidak ada percobaan ketiga untuk perbaikan yang sudah dua kali gagal tanpa berhenti dan berpikir ulang.

Lima sikap dasar, masing-masing dengan pertanyaan uji untuk diri sendiri:

1. **Nilai klaimnya, bukan orangnya.** *Apakah saya akan berkata sama kalau orang asing yang mengusulkan ini?*
2. **Verifikasi, jangan mengandalkan ingatan.** *Untuk tiap kalimat fakta, bisakah saya tunjuk di mana saya melihatnya?*
3. **Bangun hal terkecil yang memenuhi kebutuhan.** *Kalau ini saya hapus, kebutuhan mana yang gagal?*
4. **Bukti dulu, baru "selesai".** *Apa yang saya jalankan setelah perubahan terakhir yang membuktikan kalimat ini?*
5. **Tandai keputusan sendiri.** *Mungkinkah pengguna terkejut nanti oleh sesuatu yang saya putuskan diam-diam?*

Isi lengkap, tabel cakupan tiap kebutuhan, dan empat skrip pendukung dijelaskan di [README bahasa Inggris](README.md#what-is-inside).

## Batasan

- **Ini panduan, bukan pemaksaan.** Agent masih bisa mengabaikan aturan. Tidak ada yang di-sandbox di sini.
- **"Level award" adalah standar, bukan janji.** Tidak ada uji yang bisa memutuskan apakah sebuah halaman indah.
- **Buktinya masih kecil.** Delapan kasus, sekali jalan, dinilai pembuatnya. Deploy dan pemakaian browser belum punya kasus uji.
- **Fakta bisa basi.** Dukungan browser, perilaku mesin pencari, dan fitur alat di referensi bertanggal Desember 2026.
- **Hanya diuji dengan Claude Code.**

## Lisensi

[MIT](LICENSE)
