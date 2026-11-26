# SecurePixel Desktop — Panduan Instalasi & Penggunaan

**Versi:** 1.0.0  
**Platform:** Windows 10/11 (64-bit)  
**Teknologi:** Python 3.12 • Tkinter • AES-256-GCM • LSB Steganografi  

---

## 📦 Cara Menjalankan Aplikasi

### Opsi A — Langsung dari Executable (Tanpa Python)

1. Buka folder `dist\SecurePixel\`
2. Jalankan `SecurePixel.exe`
3. Aplikasi langsung terbuka tanpa instalasi tambahan

> [!NOTE]
> Seluruh library (Python runtime, PyCryptodome, Pillow, NumPy) sudah disertakan di dalam folder `dist\SecurePixel\`. Aplikasi berjalan **100% offline** tanpa koneksi internet.

### Opsi B — Dari Source Code (Butuh Python 3.12+)

```bash
# Instal dependency
pip install -r requirements.txt

# Jalankan aplikasi
python app.py
```

---

## 🗂️ Struktur Folder Distribusi

```
dist\SecurePixel\
├── SecurePixel.exe          ← Executable utama (jalankan ini)
├── _internal\               ← Library bundled (Tkinter, NumPy, dll.)
│   ├── python312.dll
│   ├── _tkinter.pyd
│   ├── Crypto\              ← PyCryptodome
│   ├── PIL\                 ← Pillow
│   └── numpy\               ← NumPy
└── [file lainnya]
```

> [!IMPORTANT]
> Jangan pindahkan `SecurePixel.exe` keluar dari folder `dist\SecurePixel\`. Executable harus tetap di dalam folder yang sama dengan `_internal\`.

### File Data Pengguna

Statistik aktivitas disimpan di:

```
dist\SecurePixel\data\securepixel_stats.json
```

File ini dibuat secara otomatis saat pertama kali proses enkripsi/dekripsi dijalankan. **Tidak berisi password atau pesan rahasia.**

---

## 🛡️ Fitur Utama

| Fitur | Keterangan |
|-------|-----------|
| **Enkripsi & Sisipkan** | Enkripsi pesan dengan AES-256-GCM, sisipkan ke gambar PNG via LSB |
| **Ekstraksi & Dekripsi** | Ekstrak payload dari gambar stego, dekripsi dengan password |
| **Analisis Citra** | Hitung MSE dan PSNR antara gambar asli dan gambar stego |
| **Perhitungan Manual** | Visualisasi langkah-langkah LSB, MSE, dan PSNR |
| **Dashboard** | Statistik aktivitas dan riwayat proses |

---

## 🔐 Spesifikasi Keamanan

- **Enkripsi:** AES-256-GCM (authenticated encryption)
- **Key Derivation:** PBKDF2-HMAC-SHA256 (200.000 iterasi)
- **Salt:** 16 byte acak (di-generate tiap enkripsi)
- **Nonce:** 12 byte acak (di-generate tiap enkripsi)
- **Authentication Tag:** 16 byte (GCM built-in integrity check)
- **Format Payload:** `MAGIC(8) + SALT(16) + NONCE(12) + TAG(16) + CIPHERTEXT`
- **Steganografi:** LSB (Least Significant Bit) pada kanal RGB

> [!CAUTION]
> Simpan password enkripsi dengan aman. Password yang hilang **tidak dapat dipulihkan** — tidak ada reset password atau backdoor.

---

## 🖼️ Format Gambar

- **Input:** PNG, JPEG, BMP, TIFF, WebP
- **Output:** PNG (lossless, wajib untuk menjaga payload steganografi)

> [!WARNING]
> Jangan mengompresi atau mengkonversi gambar stego PNG ke JPEG atau format lossy lainnya. Proses kompresi akan merusak payload steganografi dan dekripsi akan gagal.

---

## 🔄 Cara Build Ulang Executable

Jika ingin membuat ulang executable dari source:

```bat
# Jalankan dari Command Prompt di folder project
build_win.bat
```

Atau secara manual:

```bash
pip install pyinstaller
python -m PyInstaller SecurePixel.spec --clean --noconfirm
```

Hasil build akan berada di `dist\SecurePixel\`.

---

## ❓ Pemecahan Masalah

| Masalah | Solusi |
|---------|--------|
| Aplikasi tidak terbuka | Pastikan folder `_internal\` ada di samping `SecurePixel.exe` |
| Enkripsi gagal | Pastikan gambar cukup besar untuk menampung pesan |
| Dekripsi gagal | Periksa password, pastikan gambar tidak dimodifikasi setelah enkripsi |
| Statistik tidak tersimpan | Pastikan folder `data\` dapat ditulis (tidak ada masalah izin Windows) |
| Error "gambar terlalu kecil" | Gunakan gambar yang lebih besar atau kurangi panjang pesan |

---

## 📞 Informasi Teknis

- **Dikembangkan sebagai:** Proyek Kriptografi Semester 7
- **Mata Kuliah:** Kriptografi
- **Algoritma Referensi:** Notebook *Pengamanan Ganda AES & LSB*
