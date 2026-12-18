<p align="center">
  <img src="docs/assets/banner.svg" width="100%" alt="devflow: disiplin senior engineer untuk coding agent">
</p>

# devflow

<p align="center">
  <b>Satu skill. Coding agent Anda merencanakan, membangun, memverifikasi, mengamankan, mendesain, dan merilis seperti senior engineer.</b><br>
  <a href="README.md">English</a> · <a href="docs/DETAILS.md">Detail</a> · <a href="docs/BENCHMARK.md">Benchmark</a> · <a href="docs/EVALS.md">Evals</a>
</p>

## Pasang

```bash
claude plugin marketplace add snoooger/DevFlow
claude plugin install devflow@devflow
```

Lalu bekerja seperti biasa. Skill aktif sendiri pada setiap permintaan pengembangan.

## Bukti

<p align="center">
  <img src="docs/assets/results.svg" width="100%" alt="With devflow 57 of 58 checks pass, without it 41 of 58. Replies are half as long.">
</p>

| Tanpa | Dengan devflow |
|---|---|
| ![A light page with a static ledger mock-up](docs/assets/landing-without-skill.jpg) | ![Lanskap sawah berundak saat fajar yang dirender di canvas, judul berhuruf ringan dan tiga kartu produk melayang](docs/assets/landing-with-devflow.jpg) |

Model sama, brief satu kalimat yang sama.

## Cara kerja

<p align="center">
  <img src="docs/assets/flow.svg" width="100%" alt="Nine steps: orient, specify, plan, build, verify, review, commit, ship, close. Gates at specify and verify.">
</p>

Skill menakar permintaan dulu. Perbaikan satu baris tanpa upacara. Aplikasi baru diberi PRD.

## Yang Anda dapat

| | |
|---|---|
| **Berani membantah** | Menguji brief yang kebesaran atau keliru, sekali, dengan bukti |
| **Rencana dulu** | PRD dan rencana sebelum pekerjaan besar |
| **Bukti** | Belum "selesai" sebelum dijalankan |
| **Keamanan** | Tinjau diff sendiri terhadap OWASP Top 10 |
| **Kode bersih** | Sederhana, tidak kusut, tanpa mesin tambahan |
| **Desain** | Halaman yang mengutamakan visual, bukan AI slop |
| **Mudah ditemukan** | SEO, AEO, GEO, dengan skrip pemeriksa |
| **Balasan singkat** | Separuh jumlah kata |

## Batasan

Panduan, bukan pemaksaan. Delapan uji, sekali jalan. Hanya diuji dengan Claude Code. [Selengkapnya](docs/DETAILS.md#limits).

## Dibangun dari

Gagasan dari superpowers, caveman, impeccable, taste-skill, Trail of Bits and Sentry skills, Matt Pocock, Addy Osmani, compound-engineering, spec-kit, 12-factor-agents and Anthropic's skills.

[MIT](LICENSE) · [Kontribusi](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)
