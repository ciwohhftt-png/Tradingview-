#!/usr/bin/env python3
"""Checker statis scaffold spike: file, YAML, pin versi, konsistensi nama.

Tidak menjalankan build upstream, tidak install toolchain, tidak jaringan.
Pakai: python3 tools/check_spike.py [folder-spike]
Exit 0 + "LULUS" bila bersih; exit 1 + daftar masalah bila tidak.
"""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

WAJIB = [
    "README.md", "SPIKE-STATUS.md", "NOTICE.md", "LICENSE-GPL-3.0.txt",
    ".github/workflows/spike-android.yml",
    "settings.gradle.kts", "build.gradle.kts", "gradle.properties",
    "app/build.gradle.kts", "app/src/main/AndroidManifest.xml",
    "app/src/main/res/values/strings.xml",
    "app/src/main/res/values/themes.xml",
    "rust/spike-app/Cargo.toml", "rust/spike-app/src/lib.rs",
]

CRATE_PORTABEL = [
    "degenview-market-core", "degenview-market", "degenview-chart-core",
    "degenview-bars", "degenview-pine", "degenview-alert-core",
    "degenview-data-core", "degenview-data",
]


def _baca(root: Path, rel: str) -> str:
    p = root / rel
    return p.read_text(errors="ignore") if p.is_file() else ""


def periksa(root: Path) -> list[str]:
    masalah: list[str] = []
    root = Path(root)

    for rel in WAJIB:
        if not (root / rel).is_file():
            masalah.append(f"file wajib hilang: {rel}")

    # --- Workflow YAML ---
    wf_teks = _baca(root, ".github/workflows/spike-android.yml")
    try:
        import yaml
        wf = yaml.safe_load(wf_teks)
    except Exception as e:  # YAML rusak = masalah, bukan crash checker
        masalah.append(f"workflow YAML tidak ter-parse: {e}")
        wf = None
    if isinstance(wf, dict):
        # PyYAML membaca kunci `on:` sebagai boolean True (YAML 1.1).
        pemicu = wf.get(True, wf.get("on", {}))
        if not (isinstance(pemicu, dict) and set(pemicu) == {"workflow_dispatch"}):
            masalah.append("workflow harus HANYA workflow_dispatch (manual, persetujuan Leo)")
        jobs = wf.get("jobs", {})
        for job in ["portable-check", "app-check-baseline", "apk-debug"]:
            if job not in jobs:
                masalah.append(f"job workflow hilang: {job}")
        if jobs.get("apk-debug", {}).get("needs") != "portable-check":
            masalah.append("job apk-debug harus needs portable-check (crate portabel dulu)")
        if jobs.get("app-check-baseline", {}).get("continue-on-error") is not True:
            masalah.append("job app-check-baseline harus continue-on-error (baseline data)")
    for pin in ['"1.95.0"', "aarch64-linux-android", "7173c5b3168d5bfa72c11302040034c35f22aecc",
                "assembleDebug", "cargo ndk"]:
        if pin not in wf_teks:
            masalah.append(f"workflow kehilangan pin/langkah: {pin}")
    for crate in CRATE_PORTABEL:
        if f"-p {crate}" not in wf_teks:
            masalah.append(f"workflow tidak cargo check crate portabel: {crate}")

    # --- Manifest vs nama crate (lib_name) ---
    cargo = _baca(root, "rust/spike-app/Cargo.toml")
    m = re.search(r'^name\s*=\s*"([^"]+)"', cargo, re.M)
    nama_lib = m.group(1).replace("-", "_") if m else ""
    manifes_teks = _baca(root, "app/src/main/AndroidManifest.xml")
    try:
        ET.fromstring(manifes_teks)
    except ET.ParseError as e:
        masalah.append(f"AndroidManifest.xml tidak valid: {e}")
    if "com.google.androidgamesdk.GameActivity" not in manifes_teks:
        masalah.append("manifest tidak memakai GameActivity")
    m2 = re.search(r'android\.app\.lib_name"\s*\n?\s*android:value="([^"]+)"', manifes_teks)
    if not m2 or m2.group(1) != nama_lib:
        masalah.append(
            f"lib_name manifest ({m2.group(1) if m2 else '?'}) != nama crate ({nama_lib})")

    # --- Pin Rust/eframe ---
    for pin in ['rust-version = "1.95"', 'license = "GPL-3.0-only"',
                'package = "degenview-eframe"', 'version = "=0.37.5"',
                '"android-game-activity"', '"wgpu"', 'crate-type = ["cdylib"']:
        if pin not in cargo:
            masalah.append(f"Cargo.toml spike kehilangan: {pin}")
    lib_rs = _baca(root, "rust/spike-app/src/lib.rs")
    for pin in ["fn android_main", "android_app: Some(app)", "run_native"]:
        if pin not in lib_rs:
            masalah.append(f"lib.rs spike kehilangan: {pin}")

    # --- Gradle ---
    gradle_app = _baca(root, "app/build.gradle.kts")
    for pin in ["androidx.games:games-activity:4.4.0", "arm64-v8a",
                'applicationId = "id.apotheosis.spike"']:
        if pin not in gradle_app:
            masalah.append(f"app/build.gradle.kts kehilangan: {pin}")
    if "prefab" in gradle_app.lower():
        masalah.append("prefab tidak boleh diaktifkan (bentrok glue android-activity)")
    if "android.prefabVersion" in _baca(root, "gradle.properties"):
        masalah.append("android.prefabVersion tidak boleh ada")

    # --- Lisensi & kejujuran ---
    if "GNU GENERAL PUBLIC LICENSE" not in _baca(root, "LICENSE-GPL-3.0.txt"):
        masalah.append("LICENSE-GPL-3.0.txt bukan teks GPL")
    notice = _baca(root, "NOTICE.md")
    for kata in ["GPL-3.0-only", "DegenView", "OFL"]:
        if kata not in notice:
            masalah.append(f"NOTICE.md kehilangan: {kata}")
    status = _baca(root, "SPIKE-STATUS.md")
    for kata in ["BELUM TERBUKTI", "persetujuan Leo"]:
        if kata not in status:
            masalah.append(f"SPIKE-STATUS.md kehilangan pengakuan: {kata}")
    readme = _baca(root, "README.md")
    for kata in ["Kriteria lulus", "gagal"]:
        if kata not in readme:
            masalah.append(f"README.md kehilangan: {kata}")

    # --- Tidak ada secrets/signing rilis di file build ---
    for p in root.rglob("*"):
        if p.is_file() and p.suffix in {".yml", ".kts", ".properties", ".xml", ".toml"}:
            teks = p.read_text(errors="ignore")
            for terlarang in ["keystore", "storePassword", "secrets.", "signingConfig"]:
                if terlarang in teks:
                    masalah.append(f"{p.relative_to(root)} mengandung terlarang: {terlarang}")

    return masalah


def main(argv: list[str]) -> int:
    root = Path(argv[1]) if len(argv) > 1 else Path(__file__).resolve().parent.parent
    masalah = periksa(root)
    if masalah:
        print("GAGAL — masalah statis:")
        for m in masalah:
            print(f"  - {m}")
        return 1
    print(f"LULUS — scaffold spike statis bersih di {root}")
    print("Catatan: ini bukti statis saja; APK/chart live/garis/indikator/alert "
          "BELUM TERBUKTI sampai CI + HP (lihat SPIKE-STATUS.md).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
