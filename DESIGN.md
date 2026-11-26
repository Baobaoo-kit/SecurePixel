# DESIGN.md — SecurePixel Desktop

## 1. Ringkasan Proyek

**Nama aplikasi:** SecurePixel Desktop  
**Judul:** Aplikasi Pengamanan Pesan Teks Menggunakan AES-256-GCM dan Steganografi LSB

SecurePixel Desktop adalah aplikasi desktop berbasis Python untuk mengamankan pesan teks dengan mengenkripsi pesan menggunakan AES-256-GCM, kemudian menyisipkan hasil enkripsi ke dalam gambar RGB menggunakan metode Least Significant Bit (LSB).

Aplikasi ini merupakan pengembangan dari notebook Google Colab **Pengamanan Ganda AES & LSB**. Fokus implementasi adalah memindahkan alur notebook ke aplikasi desktop lokal dengan antarmuka grafis, tanpa mengubah algoritma inti maupun format payload.

## 2. Ruang Lingkup

Aplikasi hanya dibuat untuk **desktop/laptop**. Tidak perlu membuat:
- Aplikasi web atau backend Flask.
- REST API.
- Aplikasi Android atau Flutter.
- Database atau sistem akun pengguna.

Seluruh proses berjalan lokal di komputer pengguna. File gambar dipilih melalui dialog file desktop dan hasilnya disimpan ke lokasi yang dipilih pengguna.

## 3. Acuan Algoritma dari Notebook

Pertahankan parameter dan perilaku yang digunakan notebook:

| Bagian | Implementasi sumber |
|---|---|
| Enkripsi | AES-256-GCM |
| Derivasi kunci | PBKDF2-HMAC-SHA256 |
| Iterasi PBKDF2 | 200.000 |
| Panjang kunci | 32 byte |
| Salt | 16 byte acak |
| Nonce | 12 byte acak |
| Authentication tag | 16 byte |
| MAGIC | `b"AESLSB1!"` |
| Citra | RGB |
| Metode steganografi | Least Significant Bit (LSB) |
| Header panjang payload | 4 byte unsigned big-endian |
| Format keluaran | PNG |
| Metrik citra | MSE dan PSNR |
| Pustaka | `pycryptodome`, `Pillow`, `numpy` |

### 3.1 Fungsi enkripsi

Alur fungsi `encrypt_message(message, password)`:
1. Membuat salt acak 16 byte.
2. Membuat nonce acak 12 byte.
3. Menurunkan kunci 32 byte menggunakan PBKDF2-HMAC-SHA256 dengan 200.000 iterasi.
4. Mengenkripsi pesan UTF-8 menggunakan AES-GCM.
5. Menghasilkan payload dengan urutan:

```text
MAGIC (8 byte)
+ SALT (16 byte)
+ NONCE (12 byte)
+ TAG (16 byte)
+ CIPHERTEXT (panjang variabel)
```

Total bagian tetap payload adalah 52 byte. Jangan mengubah urutan field karena fungsi ekstraksi dan dekripsi bergantung pada format tersebut.

### 3.2 Fungsi dekripsi

Alur `decrypt_message(payload, password)`:
1. Pastikan payload minimal 52 byte.
2. Pastikan payload diawali `AESLSB1!`.
3. Ambil salt dari byte 8–23.
4. Ambil nonce dari byte 24–35.
5. Ambil tag dari byte 36–51.
6. Ambil ciphertext mulai byte 52.
7. Turunkan ulang kunci dengan PBKDF2-HMAC-SHA256.
8. Jalankan AES-GCM `decrypt_and_verify`.
9. Tampilkan pesan hanya jika verifikasi tag berhasil.

Password salah atau payload yang berubah harus menyebabkan dekripsi gagal.

### 3.3 Fungsi penyisipan LSB

Notebook melakukan langkah berikut:
1. Membuka gambar dengan Pillow dan mengonversinya menjadi RGB.
2. Mengubah piksel menjadi array NumPy `uint8`.
3. Meratakan kanal RGB dengan `ravel()`.
4. Membentuk data: `struct.pack(">I", len(payload)) + payload`.
5. Mengubah data menjadi bit menggunakan `np.unpackbits`.
6. Menyisipkan bit dengan operasi `(flat[:bits.size] & 0xFE) | bits`.
7. Menyimpan citra hasil sebagai PNG.

Kapasitas maksimum payload:

```text
kapasitas_byte = (jumlah_byte_kanal_RGB // 8) - 4
jumlah_byte_kanal_RGB = lebar × tinggi × 3
```

Pemeriksaan kapasitas harus dilakukan sebelum penyisipan. Ukuran yang dibandingkan adalah payload terenkripsi, bukan panjang pesan asli.

### 3.4 Fungsi ekstraksi LSB

1. Buka gambar stego dan konversi menjadi RGB.
2. Baca 32 bit LSB pertama sebagai header panjang payload.
3. Konversi header menjadi integer unsigned big-endian.
4. Validasi bahwa jumlah bit payload tidak melebihi kapasitas citra.
5. Baca bit payload dan susun kembali menjadi byte.
6. Teruskan payload ke fungsi dekripsi.

Tambahkan validasi yang aman untuk gambar yang bukan stego, header tidak masuk akal, dan file rusak. Validasi tambahan tidak boleh mengubah format payload yang dibuat notebook.

## 4. Teknologi Desktop

- **Bahasa:** Python 3.
- **GUI:** Tkinter dan `ttk` (gunakan pustaka bawaan Python).
- **Kriptografi:** PyCryptodome.
- **Pengolahan gambar:** Pillow.
- **Perhitungan numerik:** NumPy.
- **Pengujian:** pytest.

Gunakan Tkinter agar aplikasi mudah dijalankan di Windows tanpa memasang framework GUI tambahan. Pillow dan NumPy digunakan untuk pengolahan citra; PyCryptodome untuk AES.

## 5. Struktur Folder yang Diharapkan

```text
SecurePixel/
├── app.py
├── core/
│   ├── __init__.py
│   ├── crypto.py
│   ├── steganography.py
│   ├── image_metrics.py
│   └── manual_calculation.py
├── ui/
│   ├── __init__.py
│   ├── main_window.py
│   ├── encrypt_view.py
│   ├── decrypt_view.py
│   ├── analysis_view.py
│   └── manual_view.py
├── tests/
│   ├── test_crypto.py
│   ├── test_steganography.py
│   └── test_metrics.py
├── assets/
├── requirements.txt
├── README.md
└── DESIGN.md
```

Struktur boleh disederhanakan jika proyek masih kecil, tetapi pisahkan algoritma inti dari kode antarmuka. Jangan menggandakan implementasi AES atau LSB di file UI.

## 6. Rumus Pengujian

### 6.1 MSE

Notebook menghitung selisih citra asli dan stego, lalu rata-rata kuadrat seluruh elemen kanal RGB:

```python
selisih = citra_asli - citra_stego
mse = np.mean(selisih ** 2)
```

Rumus:

\[
MSE = \frac{1}{N}\sum_{i=1}^{N}(I_i-K_i)^2
\]

N adalah jumlah seluruh elemen kanal RGB.

### 6.2 PSNR

```python
if mse == 0:
    psnr = float("inf")
else:
    psnr = 10 * np.log10((255 ** 2) / mse)
```

Rumus:

\[
PSNR = 10\log_{10}\left(\frac{255^2}{MSE}\right)
\]

Jika MSE = 0, tampilkan PSNR sebagai tak terhingga (∞ dB).

### 6.3 Contoh hitung LSB

```text
Byte piksel awal : 10110100
Bit pesan        : 1
Operasi          : (10110100 AND 11111110) OR 00000001
Byte hasil       : 10110101
```

Nilai desimal berubah dari 180 menjadi 181.

### 6.4 Contoh hitung MSE

Gunakan contoh ilustratif berikut:

```text
Piksel asli : 100, 102, 104, 106
Piksel stego: 101, 102, 103, 106
Selisih     : -1,   0,   1,   0
Kuadrat     :  1,   0,   1,   0

MSE = (1 + 0 + 1 + 0) / 4
MSE = 0,5
```

### 6.5 Contoh hitung PSNR

Gunakan MSE ilustratif 0,5 dari contoh sebelumnya:

```text
PSNR = 10 × log10(255² / 0,5)
     = 10 × log10(65025 / 0,5)
     = 10 × log10(130050)
     ≈ 51,1411 dB
```

## 7. Keamanan dan Batasan

- Gunakan salt dan nonce acak baru untuk setiap proses enkripsi.
- Jangan tampilkan atau simpan password di log.
- Jangan tampilkan pesan sebelum verifikasi tag GCM berhasil.
- Jangan mengubah format payload dan urutan byte.
- Simpan output stego sebagai PNG. Kompresi JPEG, resize, crop, filter, atau pengeditan dapat merusak bit LSB.
- Jangan menghapus atau menimpa file sumber tanpa persetujuan.
- MSE dan PSNR adalah metrik kualitas citra, bukan ukuran kekuatan enkripsi.
