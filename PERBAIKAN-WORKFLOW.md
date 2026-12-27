# Perbaikan workflow spike-android (run 52039118938 merah)

Penyebab: `android-actions/setup-android@v3` secara default memasang paket
`tools platform-tools`. Paket `tools` sudah dihapus dari repositori SDK
Google, jadi step setup Android gagal cepat (job 1 gagal 16 detik, job 2
18 detik, sebelum cargo check sempat jalan; job 3 tidak jalan karena
bergantung job 1).

Perbaikan: di ketiga job, tambahkan input eksplisit:

```yaml
        uses: android-actions/setup-android@v3
        with:
          packages: platform-tools
```

File workflow tidak bisa diubah lewat connector Muse (403), jadi Leo
mengedit `.github/workflows/spike-android.yml` manual di GitHub:
tambahkan dua baris `with:` / `packages: platform-tools` di bawah setiap
baris `uses: android-actions/setup-android@v3` (ada 3 tempat), komit,
lalu jalankan ulang workflow spike-android.
