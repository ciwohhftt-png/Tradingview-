# SPIKE-STATUS — jujur, per 2026-12-27

## BELUM TERBUKTI

Sampai CI dijalankan atas persetujuan Leo dan APK-nya diuji di HP
asli, semua ini **BELUM TERBUKTI**:

- APK debug spike bisa di-build (belum pernah di-build di mana pun).
- Layar egui/GameActivity terbuka dan tidak crash di HP Leo
  (rotate/background/resume).
- Fork `degenview-eframe =0.37.5` masih membawa backend
  `android-game-activity`.
- Crate portabel upstream lolos `cargo check` target Android.
- **chart live** DegenView di Android — belum ada sama sekali di spike.
- **garis** bisa dibuat/diseret dengan jari — belum ada.
- **indikator**/Pine berjalan di HP — belum ada.
- **alert** terpicu + notifikasi Android — belum ada.
- Data bursa live, wgpu di GPU HP Leo, performa, ukuran APK.

Spike ini hanya scaffold + workflow + checker statis. Layar Rust-nya
judul + tombol + penghitung, bukan chart.

## [SUDAH DICEK] yang benar-benar dilakukan pembuat scaffold

- Membaca `../AUDIT.md`, `../RENCANA-ANDROID.md`, `../QA-PROTOTIPE.md`.
- Membaca (tanpa menjalankan) `upstream/Cargo.toml`, `src/lib.rs`,
  `src/main.rs`, `Cargo.lock`, `LICENSE.md`: versi 0.6.0-rc.61,
  edition 2024, rust-version 1.95, GPL-3.0-only, eframe fork
  `=0.37.5` fitur desktop (wayland/x11, tanpa android-*), winit
  0.30.13, android-activity 0.6.1 di lockfile, `run_gui_with()`
  tanpa parameter AndroidApp.
- Checker statis + tesnya dijalankan lokal (hasil di laporan tugas):
  file ada, YAML workflow ter-parse, pin versi konsisten,
  `lib_name` manifest = nama crate, tidak ada secrets/signing rilis.
  Itu bukti statis, **bukan** bukti compile/APK.

## [BELUM TAHU] / risiko yang disadari

- API `eframe::App::ui` dan `NativeOptions.android_app` mengikuti
  dokumentasi eframe 0.37; fork 0.37.5 bisa saja berbeda — CI yang
  membuktikan.
- Versi AGP/Gradle/games-activity/appcompat di-pin dari dokumentasi
  dan kompatibilitas crate android-activity 0.6.1, belum pernah
  di-resolve Gradle sungguhan.
- Rust 1.95.0 diasumsikan tersedia di rustup saat CI jalan
  (upstream mensyaratkan 1.95).
- Scaffold tidak membawa `gradle-wrapper.jar`; CI memasang Gradle 8.9.
  Build lokal butuh Gradle sendiri.
- Job baseline crate aplikasi diperkirakan gagal pertama kali;
  kegagalannya adalah data spike, bukan cacat scaffold.

## Yang sengaja TIDAK dilakukan

Tidak menjalankan script/build/test upstream, tidak install toolchain,
tidak push, tidak menyentuh Apotheosis 1.9.0, tidak menyentuh
secrets/keystore. Workflow hanya `workflow_dispatch` (manual) dan
menunggu persetujuan Leo.
