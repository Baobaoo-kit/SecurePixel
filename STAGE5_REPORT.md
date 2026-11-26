# Tahap 5 — Packaging & Deployment SecurePixel Desktop

**Tanggal:** 2026-11-18  
**Tool Packaging:** PyInstaller 6.22.3  
**Python:** 3.12.10  
**Platform:** Windows 10 (x64)

---

## 1. Audit Struktur Proyek

```
DESKTOP/
├── app.py                    ← Entry point aplikasi
├── app_utils.py              ← [BARU] Path resolution untuk source & .exe
├── build_win.bat             ← [BARU] Script build ulang Windows
├── SecurePixel.spec          ← [BARU] Konfigurasi PyInstaller
├── DEPLOYMENT_README.md      ← [BARU] Panduan instalasi & penggunaan
├── requirements.txt          ← pycryptodome, Pillow, numpy, pytest
├── core/
│   ├── __init__.py
│   ├── crypto.py             ← AES-256-GCM + PBKDF2
│   ├── steganography.py      ← LSB embed/extract
│   └── image_metrics.py      ← MSE, PSNR
├── ui/
│   ├── __init__.py
│   ├── components.py         ← [DIPERBARUI] Pakai get_stats_path()
│   ├── main_window.py
│   ├── dashboard_view.py
│   ├── encrypt_view.py
│   ├── decrypt_view.py
│   ├── analysis_view.py
│   ├── manual_view.py
│   └── about_view.py
├── data/
│   └── securepixel_stats.json
├── tests/
│   ├── test_crypto.py
│   ├── test_steganography.py
│   ├── test_metrics.py
│   ├── test_gui.py
│   ├── test_integration.py
│   ├── test_tahap3_integration.py
│   ├── test_qa_suite.py
│   └── test_stage5_functional.py ← [BARU]
└── dist/
    └── SecurePixel/              ← Hasil build
        ├── SecurePixel.exe       ← Executable utama (9.2 MB)
        ├── data/                 ← Folder data pengguna (writable)
        └── _internal/            ← Library bundled (75.5 MB total)
            ├── python312.dll
            ├── _tkinter.pyd
            ├── _tcl_data/
            ├── _tk_data/
            ├── Crypto/           ← PyCryptodome
            ├── PIL/              ← Pillow
            ├── numpy/            ← NumPy
            ├── numpy.libs/
            ├── VCRUNTIME140.dll
            └── [1164 file lainnya]
```

---

## 2. Dependency yang Disertakan

| Library | Versi | Status |
|---------|-------|--------|
| Python Runtime | 3.12.10 | ✅ Bundled (`python312.dll`) |
| Tkinter + Tcl/Tk | 8.6.x | ✅ Bundled (`_tkinter.pyd`, `tcl86t.dll`, `tk86t.dll`) |
| PyCryptodome | 4.5.0 | ✅ Bundled (`Crypto/`) |
| Pillow | 13.0.0 | ✅ Bundled (`PIL/`) |
| NumPy | 2.5.5 | ✅ Bundled (`numpy/`, `numpy.libs/`) |
| VCRUNTIME | 14.x | ✅ Bundled (`VCRUNTIME140.dll`) |

> [!NOTE]
> `pytest` secara eksplisit di-*exclude* dari bundel karena tidak diperlukan saat runtime aplikasi.

---

## 3. Perubahan yang Dilakukan untuk Packaging

### A. `app_utils.py` (file baru)
Menyediakan fungsi path resolution yang aman untuk kedua mode:
- **Source mode:** mengembalikan direktori proyek (tempat `app.py`)
- **Executable mode:** mengembalikan direktori `sys.executable` (bukan `sys._MEIPASS` yang bersifat read-only & temporer)

```python
def get_app_dir() -> str:
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)   # dist/SecurePixel/
    else:
        return os.path.dirname(os.path.abspath(__file__))  # project root
```

### B. `ui/components.py` (diperbarui)
`AppState.__init__()` sebelumnya menghitung path JSON relatif terhadap lokasi file `components.py` (yang berada di dalam `_internal/` saat di-bundle — **read-only**). Sekarang menggunakan `get_stats_path()` yang selalu mengarah ke folder yang dapat ditulis.

### C. `SecurePixel.spec`
- Mode `--onedir` (lebih mudah debug, tidak perlu extraction saat startup)
- `console=False` (tidak ada jendela Command Prompt)
- `upx=False` (menghindari false positive antivirus)
- Semua hidden imports dikumpulkan: `Crypto.*`, `PIL.*`, `numpy.*`, `tkinter.*`, modul aplikasi

---

## 4. Perintah Build

```bat
# Cara 1: Gunakan script build (direkomendasikan)
build_win.bat

# Cara 2: Manual dari Command Prompt/PowerShell
cd "C:\Kuliah\SEMESTER 7\KRIPTOGRAFI -Rabu\DESKTOP"
python -m PyInstaller SecurePixel.spec --clean --noconfirm
```

---

## 5. Lokasi Hasil Build

| Artefak | Path |
|---------|------|
| Executable | `dist\SecurePixel\SecurePixel.exe` |
| Folder distribusi | `dist\SecurePixel\` |
| Ukuran EXE | 9.2 MB |
| Total ukuran folder | ~75.5 MB |
| Jumlah file di `_internal\` | 1.164 file |
| Data pengguna | `dist\SecurePixel\data\securepixel_stats.json` |

---

## 6. Hasil Pengujian

### 6A. Pengujian Functional (9/9 LULUS)

| # | Pengujian | Status |
|---|-----------|--------|
| 1 | `app_utils` path resolution (source mode) | ✅ LULUS |
| 2 | AES-256-GCM encrypt → decrypt roundtrip | ✅ LULUS |
| 3 | Penolakan password salah | ✅ LULUS |
| 4 | LSB embed → extract → decrypt roundtrip | ✅ LULUS |
| 5 | Dimensi gambar tetap terjaga setelah embedding | ✅ LULUS |
| 6 | MSE & PSNR calculation | ✅ LULUS |
| 7 | `AppState.storage_path` resolusi benar | ✅ LULUS |
| 8 | `AppState` persistence ke JSON | ✅ LULUS |
| 9 | JSON stats bebas data sensitif | ✅ LULUS |

### 6B. Full Test Suite (60 Tests)

| Test File | Tests | Status |
|-----------|-------|--------|
| `test_crypto.py` | 11 | ✅ Semua LULUS |
| `test_steganography.py` | 6 | ✅ Semua LULUS |
| `test_metrics.py` | 5 | ✅ Semua LULUS |
| `test_gui.py` | 8 | ✅ Semua LULUS |
| `test_integration.py` | 10 | ✅ Semua LULUS |
| `test_tahap3_integration.py` | 4 | ✅ Semua LULUS |
| `test_qa_suite.py` | 16 | ✅ Semua LULUS |
| **Total** | **60** | ✅ **60/60 LULUS** |

### 6C. Build Log Summary

```
INFO: PyInstaller: 6.22.3
INFO: Python: 3.12.10
INFO: Building PYZ (ZlibArchive) ... completed successfully.
INFO: Building PKG (CArchive) ... completed successfully.
INFO: Building EXE from EXE-00.toc completed successfully.
INFO: Building COLLECT COLLECT-00.toc completed successfully.
INFO: Build complete! Results: dist\SecurePixel\
```

---

## 7. Kendala & Solusi

| Kendala | Solusi |
|---------|--------|
| `AppState` menyimpan JSON ke path dalam `_internal/` (read-only) | Dibuat `app_utils.py` dengan `get_app_dir()` yang mendeteksi mode frozen vs source |
| PowerShell tidak bisa menjalankan `python -c "..."` multi-line | Dibuat file script `tests/test_stage5_functional.py` yang dijalankan sebagai modul |
| `collect_submodules('numpy')` membawa semua test numpy (~besar) | Diterima — demi kompatibilitas maksimal; ukuran total ~75 MB masih wajar |
| PyInstaller mencetak warning ke stderr (muncul sebagai error di PS) | Hanya informational, bukan error; build tetap sukses |

> [!NOTE]
> UPX dinonaktifkan (`upx=False`) untuk menghindari false positive deteksi antivirus pada beberapa sistem Windows. Jika ukuran penting, aktifkan kembali setelah verifikasi kompatibilitas.

---

## 8. Status Akhir Deployment

| Aspek | Status |
|-------|--------|
| Build PyInstaller berhasil | ✅ |
| Executable `SecurePixel.exe` tersedia | ✅ |
| Semua library di-bundle (offline-ready) | ✅ |
| Path data pengguna writable dari .exe | ✅ |
| Tidak ada perubahan algoritma AES/LSB | ✅ |
| Tidak ada perubahan format payload | ✅ |
| GUI Tkinter tetap sama | ✅ |
| Tidak ada dependensi internet/server | ✅ |
| Semua 60 unit test + 9 functional test lulus | ✅ |
| Script build ulang tersedia (`build_win.bat`) | ✅ |

> [!IMPORTANT]
> Executable **belum diuji pada mesin tanpa Python terinstal**. Untuk verifikasi penuh, salin folder `dist\SecurePixel\` ke mesin lain (tanpa Python) dan jalankan `SecurePixel.exe`. Semua dependency sudah bundled, namun pengujian cross-machine belum dilakukan dalam lingkungan ini.

---

## 9. Cara Distribusi

Untuk mendistribusikan aplikasi:

1. Salin seluruh folder `dist\SecurePixel\` ke komputer target
2. Jalankan `SecurePixel.exe`
3. Folder `data\` akan dibuat otomatis saat pertama kali berjalan

**Jangan** memindahkan `SecurePixel.exe` keluar dari folder tanpa menyertakan `_internal\`.
