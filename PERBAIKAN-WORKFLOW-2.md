# Perbaikan workflow spike-android — run #2

Run #2 (commit e92d337): job 1 portable cargo check LOLOS (termasuk
data-sqlite sukses), job 2 baseline hijau, job 3 Build APK debug gagal.
Step yang gagal persis: "Build .so Rust (release) ke jniLibs", mulai dan
selesai di detik yang sama (02:09:58 UTC) — gagal sebelum compile, step
Gradle tidak pernah jalan.

Penyebab [DUGAAN KUAT]: `cargo ndk ... build --release
--manifest-path rust/spike-app/Cargo.toml` dijalankan dari root repo yang
tidak punya Cargo.toml, dan folder `app/src/main/jniLibs` belum ada.

Perbaikan di `.github/workflows/spike-android.yml`, step
"Build .so Rust (release) ke jniLibs" menjadi:

```yaml
      - name: Build .so Rust (release) ke jniLibs
        working-directory: ${{ env.SPIKE_DIR }}
        run: |
          mkdir -p app/src/main/jniLibs
          cd rust/spike-app
          cargo ndk -t arm64-v8a -o ../../app/src/main/jniLibs \
            build --release
          ls -lh ../../app/src/main/jniLibs/arm64-v8a/
```

Sesudah edit: komit, tab Tindakan → spike-android → Jalankan workflow
(pilihan fork) → Jalankan workflow.
