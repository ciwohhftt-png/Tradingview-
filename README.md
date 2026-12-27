# Spike Android — jalur fork DegenView (egui/eframe + GameActivity)

Scaffold terpisah untuk **membuktikan jalur**, bukan aplikasi jadi.
Dasar: `../AUDIT.md`, `../RENCANA-ANDROID.md` (§6 tahap 0–1, §8),
`../QA-PROTOTIPE.md`. Status jujur ada di `SPIKE-STATUS.md` — baca itu
dulu sebelum mengklaim apa pun.

## Apa yang dibuktikan spike ini (kalau CI + HP lulus)

1. Crate portabel upstream (`market-core`, `market`, `chart-core`, `bars`,
   `pine`, `alert-core`, `data-core`, `data`) lolos `cargo check` target
   `aarch64-linux-android` dengan Rust 1.95 + NDK.
2. Fork eframe DegenView (`degenview-eframe =0.37.5`) masih membawa
   backend `android-game-activity`: APK debug berisi layar egui minimal
   (judul + tombol + penghitung) terbuka di HP, sentuhan bekerja,
   rotate/background/resume tidak crash.
3. Baseline error compile crate aplikasi `degenview` untuk Android
   tercatat sebagai log artifact (job 2) — bahan daftar `cfg`-gate,
   bukan gerbang lulus/gagal.

Yang **tidak** dibuktikan: chart DegenView, data live bursa, garis bisa
diseret, indikator/Pine di HP, alert/notifikasi, performa wgpu di GPU
HP Leo. Semua itu tahap sesudah spike (RENCANA-ANDROID §6 tahap 2–5,
kriteria QA-PROTOTIPE §3).

## Struktur

```
spike/
  .github/workflows/spike-android.yml  # CI manual saja (workflow_dispatch)
  app/                                  # shell Gradle tipis (GameActivity)
    build.gradle.kts                    # games-activity 4.4.0, arm64-v8a
    src/main/AndroidManifest.xml        # GameActivity + lib_name
    src/main/res/values/                # tema AppCompat + nama
  rust/spike-app/                       # cdylib egui minimal (android_main)
  tools/check_spike.py                  # checker statis (tanpa build)
  tests/test_check_spike.py             # tes checker (TDD)
  NOTICE.md                             # lisensi GPL + atribusi
  LICENSE-GPL-3.0.txt                   # teks GPL-3.0
  SPIKE-STATUS.md                       # status jujur
```

## Pin versi (dan alasannya)

| Hal | Pin | Alasan |
|---|---|---|
| Rust | 1.95.0 | `rust-version = "1.95"`, edition 2024 di upstream |
| Target | `aarch64-linux-android` / `arm64-v8a` | HP Leo; satu ABI dulu |
| eframe | `degenview-eframe =0.37.5` | pin persis upstream; inilah yang diuji |
| egui / winit | 0.37.0 / 0.30.13 | sama dengan upstream |
| games-activity | `androidx.games:games-activity:4.4.0` | crate `android-activity` 0.6.1 (transitif winit 0.30.13) mendukung 4.4.0; jangan naik sendiri |
| NDK | 27.2.12479018 (r27c) | pin agar CI reproduksibel |
| AGP / Gradle / JDK | 8.7.3 / 8.9 / 17 | pasangan yang saling cocok; scaffold tanpa wrapper jar, Gradle dipasang CI |
| compile/target/min SDK | 35 / 35 / 26 | — |
| Upstream | commit `7173c5b3…` | commit yang diaudit; CI mengambil persis ini |

Prefab GameActivity **sengaja tidak diaktifkan**: crate `android-activity`
membawa glue native-nya sendiri dan memperingatkan prefab upstream akan
bentrok.

## Langkah menjalankan (butuh persetujuan Leo)

CI mengompilasi kode pihak ketiga (upstream + ratusan crate dependensi).
Itu eksekusi kode pihak ketiga di runner GitHub — normal untuk Rust,
tapi hanya dijalankan atas persetujuan Leo, bukan otomatis.

1. Leo menyetujui menjalankan CI spike.
2. Folder `spike/` dijadikan root repo baru (atau `.github/` disalin ke
   root repo fork dan `env.SPIKE_DIR` di workflow diubah jadi `spike`).
   Push dilakukan Leo/atas perintah Leo — scaffold ini tidak di-push
   oleh pembuatnya.
3. GitHub → tab **Tindakan** → workflow **spike-android** → **Run
   workflow**, `eframe_source=fork`.
4. Baca hasil per job:
   - Job 1 gagal → crate portabel tidak seportabel dugaan; catat crate
     + error pertama, jangan lanjut ke APK sebelum dipahami.
   - Job 3 gagal di compile Rust dengan fitur `android-game-activity`
     tidak dikenal → fork eframe membuang backend Android. Jalankan
     ulang dengan `eframe_source=upstream`; kalau itu lulus, keputusan
     fork: pakai eframe resmi (perbaikan jendela desktop fork tidak
     relevan di Android) atau fork fork-nya.
   - Job 2 hampir pasti gagal pertama kali; unduh artifact
     `app-check-baseline-log`, kelompokkan error (desktop-only,
     dependensi OS, multi-window) jadi daftar `cfg`-gate.
5. Unduh artifact `apotheosis-spike-debug-apk`, pasang APK-nya di HP
   (applicationId `id.apotheosis.spike`, tidak menimpa Apotheosis).
6. Uji di HP: buka, ketuk tombol (penghitung naik), rotate,
   background → resume, tutup → buka lagi. Screenshot + catat model HP
   dan versi Android. Hasil HP inilah penilaian, bukan CI hijau.

Cek statis lokal (tanpa toolchain, tanpa jaringan):

```
python3 tools/check_spike.py .
python3 -m unittest discover -s tests -v
```

## Kriteria lulus / gagal (ditulis sebelum mulai)

**Lulus spike** bila semua ini terbukti dengan bukti, bukan klaim:

- [ ] Job 1 hijau: 8 crate portabel lolos `cargo check` Android.
      Hasil `data-sqlite` dicatat terpisah (boleh gagal, wajib dicatat).
- [ ] Job 3 hijau: APK debug ter-build, artifact + sha256 ada.
- [ ] APK terpasang & terbuka di HP Leo: layar egui tampil, tombol
      merespons sentuhan, tidak crash saat rotate/background/resume.
- [ ] Log baseline job 2 terunduh dan error-nya terkelompokkan.
- [ ] Sumber eframe yang lulus jelas: fork atau upstream.

**Gagal spike** bila salah satu ini terjadi:

- Fork eframe tidak punya backend Android **dan** eframe upstream pun
  mentok di GameActivity/wgpu di HP Leo.
- Crate portabel gagal compile Android karena asumsi OS struktural
  (bukan sekadar satu dependensi yang bisa di-`cfg`-gate).
- APK terbuka tapi crash di lifecycle dasar dan penyebabnya di lapisan
  eframe/winit/wgpu, bukan di kode spike.

Kalau gagal: nilai ulang jalur cadangan B (core Rust + UI baru) dengan
data error nyata, sesuai RENCANA-ANDROID §4/§8 — jangan diteruskan
membabi buta.

## Langkah fork sesudah spike lulus (belum dikerjakan di sini)

Temuan baca-kode yang wajib jadi pekerjaan fork pertama
[SUDAH DICEK dari `upstream/src/lib.rs` & `Cargo.toml`]:

1. `degenview::run_gui_with()` membangun `NativeOptions` sendiri tanpa
   `android_app` dan viewport root tersembunyi multi-window. Fork perlu
   jalur Android: `android_main(app)` → `run_gui_android(app)` yang
   meneruskan `android_app: Some(app)`, satu viewport terlihat.
2. Dependensi eframe upstream mengaktifkan `wayland`+`x11`; untuk
   Android perlu varian target-cfg dengan `android-game-activity`
   tanpa wayland/x11. Begitu juga `egui_system_font_provider`
   (CoreText/DirectWrite/fontconfig) tidak ada di Android.
3. `cfg`-gate desktop-only: self-update, keychain per-OS, file dialog
   (rfd), notifikasi desktop, MCP server, broker/IBKR/MT5, iCloud,
   multi-window. Daftar persisnya dari log job 2, bukan tebakan.
4. Path data/SQLite ke direktori internal aplikasi Android; TLS root
   untuk ureq/tungstenite di Android; lifecycle surface GPU.
5. Baru sesudah itu: data satu bursa live, UI sentuh, garis/indikator/
   alert sesuai kriteria QA-PROTOTIPE §3 (screenshot 412x915, EMA,
   alert terpicu terbukti). OKX perp upstream belum ada (spot saja) —
   pekerjaan venue baru.

## Lisensi

GPL-3.0-only. Lihat `NOTICE.md`. Nama/logo DegenView tidak dipakai
sebagai identitas; aplikasi tetap Apotheosis dengan atribusi.
