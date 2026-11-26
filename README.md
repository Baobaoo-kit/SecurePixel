# SecurePixel Desktop

Aplikasi desktop Python untuk pengamanan pesan teks menggunakan **AES-256-GCM** dan **steganografi Least Significant Bit (LSB)**. Pesan dienkripsi terlebih dahulu, kemudian payload terenkripsi disisipkan ke dalam gambar RGB. Pesan dapat dipulihkan dengan mengekstrak payload dan memasukkan password yang benar.

Proyek ini dikembangkan dari notebook Google Colab **Pengamanan Ganda AES & LSB**.

## Fitur

- Enkripsi pesan menggunakan AES-256-GCM.
- Pembentukan kunci menggunakan PBKDF2-HMAC-SHA256 (200.000 iterasi).
- Penyisipan ciphertext ke gambar dengan metode LSB.
- Ekstraksi payload dan dekripsi pesan.
- Validasi password melalui authentication tag AES-GCM.
- Pemeriksaan kapasitas gambar sebelum penyisipan.
- Penyimpanan gambar hasil dalam format PNG.
- Pengujian kualitas citra menggunakan MSE dan PSNR.
- Halaman perhitungan manual LSB, MSE, dan PSNR.
- Antarmuka desktop berbasis Tkinter (Tahap 2).

## Teknologi

| Komponen | Teknologi |
|---|---|
| Bahasa pemrograman | Python 3 |
| GUI desktop | Tkinter / ttk |
| Kriptografi | PyCryptodome |
| Pengolahan gambar | Pillow |
| Perhitungan numerik | NumPy |
| Pengujian | pytest |

## Struktur Proyek

```text
SecurePixel/
├── core/
│   ├── __init__.py
│   ├── crypto.py
│   ├── steganography.py
│   └── image_metrics.py
├── tests/
│   ├── __init__.py
│   ├── test_crypto.py
│   ├── test_steganography.py
│   ├── test_metrics.py
│   └── test_integration.py
├── requirements.txt
├── DESIGN.md
└── README.md
```

## Instalasi

```bash
pip install -r requirements.txt
```

## Menjalankan Pengujian

```bash
pytest -v
```
