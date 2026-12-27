"""Tes statis scaffold spike (TDD: ditulis sebelum checker & scaffold).

Jalankan: python3 -m unittest discover -s tests -v   (dari folder spike/)
Tidak menjalankan build upstream, tidak install toolchain, tidak jaringan.
"""
import subprocess
import sys
import unittest
from pathlib import Path

SPIKE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SPIKE / "tools"))


class TestChecker(unittest.TestCase):
    def test_checker_lolos_scaffold(self):
        import check_spike
        masalah = check_spike.periksa(SPIKE)
        self.assertEqual(masalah, [], "\n".join(masalah))

    def test_checker_menangkap_lib_name_salah(self):
        import check_spike, tempfile, shutil
        with tempfile.TemporaryDirectory() as td:
            salin = Path(td) / "spike"
            shutil.copytree(SPIKE, salin, ignore=shutil.ignore_patterns("__pycache__"))
            manifes = salin / "app/src/main/AndroidManifest.xml"
            manifes.write_text(manifes.read_text().replace(
                'android:value="apotheosis_spike"', 'android:value="salah"'))
            masalah = check_spike.periksa(salin)
            self.assertTrue(any("lib_name" in m for m in masalah), masalah)

    def test_cli_exit_0(self):
        r = subprocess.run([sys.executable, str(SPIKE / "tools/check_spike.py"), str(SPIKE)],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("LULUS", r.stdout)


class TestKejujuran(unittest.TestCase):
    def test_status_belum_terbukti(self):
        teks = (SPIKE / "SPIKE-STATUS.md").read_text()
        for kata in ["BELUM TERBUKTI", "APK", "chart live", "garis", "indikator",
                     "alert", "persetujuan Leo"]:
            self.assertIn(kata, teks)

    def test_tidak_ada_secrets_atau_signing_rilis(self):
        gabung = ""
        for p in SPIKE.rglob("*"):
            if p.is_file() and p.suffix in {".yml", ".kts", ".properties", ".xml", ".toml"}:
                gabung += p.read_text(errors="ignore")
        for terlarang in ["keystore", "storePassword", "secrets.", "signingConfig"]:
            self.assertNotIn(terlarang, gabung)


if __name__ == "__main__":
    unittest.main()
