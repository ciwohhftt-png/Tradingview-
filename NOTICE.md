# Lisensi & atribusi

## GPL-3.0-only

Spike ini adalah bagian dari rencana fork **DegenView**
(https://github.com/degenview/degenview, commit yang diaudit
`7173c5b3168d5bfa72c11302040034c35f22aecc`, versi 0.6.0-rc.61), yang
berlisensi **GNU General Public License v3.0 only** (GPL-3.0-only) —
bukan "or later". Teks lisensi lengkap: `LICENSE-GPL-3.0.txt`.

Konsekuensi yang mengikat sejak kode DegenView pertama dipakai dan
APK dibagikan:

- Seluruh aplikasi turunan wajib berlisensi GPL-3.0-only juga; tidak
  bisa diubah jadi proprietary/tertutup.
- Kode sumber lengkap fork (termasuk perubahan kita) wajib tersedia
  bagi penerima APK. Praktisnya: repo fork publik dan APK menunjuk
  ke sana (halaman Tentang).
- Pemberitahuan copyright dan teks lisensi upstream dipertahankan;
  perubahan kita ditandai (riwayat git fork).
- Scaffold spike ini sendiri dinyatakan GPL-3.0-only (`license` di
  `rust/spike-app/Cargo.toml`) agar tidak ada ambiguitas saat digabung
  ke fork.

## Nama & merek

GPL memberi hak atas kode, bukan merek. Nama/logo DegenView **tidak**
dipakai sebagai identitas aplikasi; aplikasi tetap bernama Apotheosis
dengan logo sendiri dan atribusi "berbasis DegenView (GPL-3.0)" di
halaman Tentang. Logo bursa di aset upstream adalah merek pihak
ketiga dan tidak dipakai ulang untuk branding. Tidak ada afiliasi
dengan TradingView maupun DegenView yang boleh dikesankan.

## Font & dependensi

Font bawaan upstream (Inter, JetBrains Mono NL, Noto Sans Symbols 2,
Noto Sans SC, Noto Sans Devanagari) berlisensi SIL OFL 1.1, bukan GPL;
teks OFL-nya (`assets/fonts/OFL-*.txt` upstream) wajib ikut disertakan
saat distribusi. Spike ini tidak membawa font upstream.

Dependensi lain (egui/eframe/winit/android-activity, AndroidX
games-activity/appcompat/core, rusqlite, dll.) punya lisensi masing-
masing yang umumnya kompatibel dengan GPL-3.0; daftar lisensi final
wajib dibuat dari `Cargo.lock` + dependensi Gradle saat rilis
(upstream memakai cargo-deny, `deny.toml`).

Ini ringkasan teknis, bukan nasihat hukum.
