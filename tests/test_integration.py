"""Pengujian Integrasi Menyeluruh AES + LSB + Image Metrics untuk SecurePixel Desktop."""

import math
import numpy as np
import pytest
from PIL import Image

from core.crypto import encrypt_message, decrypt_message
from core.steganography import embed_lsb, extract_lsb
from core.image_metrics import calculate_metrics, calculate_mse, calculate_psnr


def test_full_pipeline_png_cover(tmp_path):
    """Pengujian alur lengkap menggunakan cover PNG:

    1. Enkripsi pesan rahasia dengan AES-256-GCM.
    2. Sisipkan payload ke dalam citra PNG dengan LSB.
    3. Hitung MSE dan PSNR antara citra cover dan citra stego.
    4. Ekstrak payload dari citra stego PNG yang tersimpan di disk.
    5. Dekripsi payload dengan kata sandi yang benar.
    6. Pastikan pesan hasil sama dengan pesan awal.
    """
    # Siapkan citra cover PNG 120x120
    cover_path = str(tmp_path / "cover.png")
    stego_path = str(tmp_path / "stego.png")

    arr = np.random.randint(20, 230, size=(120, 120, 3), dtype=np.uint8)
    Image.fromarray(arr, mode="RGB").save(cover_path, format="PNG")

    pesan_rahasia = (
        "Laporan Kriptografi Ganda 2026: Pesan ini berhasil dienkripsi "
        "dengan AES-256-GCM (PBKDF2 200.000 iterasi) dan disisipkan "
        "menggunakan LSB 1-bit ke dalam kanal RGB citra PNG. "
        "Integritas data terjamin 100%! 🛡️🔒"
    )
    password = "KunciRahasiaKripto2026#$"

    # 1. Enkripsi
    payload = encrypt_message(pesan_rahasia, password)
    assert len(payload) > 52

    # 2. Sisipkan ke gambar
    summary = embed_lsb(cover_path, payload, stego_path)
    assert summary["digunakan_byte"] == len(payload)
    assert summary["kapasitas_byte"] >= len(payload)

    # 3. Hitung metrik citra
    metrics = calculate_metrics(cover_path, stego_path)
    mse = metrics["mse"]
    psnr = metrics["psnr"]

    # Karena hanya 1 bit LSB yang berubah pada sebagian piksel,
    # perubahan per kanal maksimal 1, sehingga MSE < 1 dan PSNR > 50 dB
    assert mse < 1.0
    assert psnr > 50.0

    # 4. Ekstrak payload dari stego
    extracted_payload = extract_lsb(stego_path)
    assert extracted_payload == payload

    # 5. Dekripsi pesan
    pesan_terpulihkan = decrypt_message(extracted_payload, password)
    assert pesan_terpulihkan == pesan_rahasia


def test_full_pipeline_jpeg_cover(tmp_path):
    """Pengujian alur lengkap dengan cover JPEG:

    Cover JPEG dikonversi ke RGB, payload disisipkan, disimpan sebagai PNG,
    diekstrak, dan didekripsi dengan hasil identik.
    """
    cover_jpeg = str(tmp_path / "cover.jpg")
    stego_png = str(tmp_path / "stego_from_jpg.png")

    arr = np.random.randint(10, 240, size=(100, 100, 3), dtype=np.uint8)
    Image.fromarray(arr, mode="RGB").save(cover_jpeg, format="JPEG", quality=95)

    pesan = "Uji Coba Cover JPEG -> Stego PNG."
    password = "PasswordJpeg2026"

    # Enkripsi & Sisip
    payload = encrypt_message(pesan, password)
    embed_lsb(cover_jpeg, payload, stego_png)

    # Ekstrak & Dekripsi
    extracted = extract_lsb(stego_png)
    recovered = decrypt_message(extracted, password)

    assert recovered == pesan


def test_pipeline_wrong_password_after_extraction(tmp_path):
    """Uji bahwa setelah ekstraksi berhasil, jika password salah maka dekripsi gagal."""
    cover_path = str(tmp_path / "cover.png")
    stego_path = str(tmp_path / "stego.png")

    arr = np.zeros((80, 80, 3), dtype=np.uint8)
    Image.fromarray(arr).save(cover_path, format="PNG")

    pesan = "Rahasia Negara"
    password_asli = "PasswordAsli"
    password_palsu = "PasswordPalsu"

    payload = encrypt_message(pesan, password_asli)
    embed_lsb(cover_path, payload, stego_path)

    extracted = extract_lsb(stego_path)

    with pytest.raises(ValueError, match="Dekripsi gagal"):
        decrypt_message(extracted, password_palsu)


def test_pipeline_tampered_stego_image_fails_decryption(tmp_path):
    """Uji bahwa jika citra stego dimanipulasi pada area payload, autentikasi tag GCM gagal."""
    cover_path = str(tmp_path / "cover.png")
    stego_path = str(tmp_path / "stego.png")

    arr = np.ones((80, 80, 3), dtype=np.uint8) * 128
    Image.fromarray(arr).save(cover_path, format="PNG")

    pesan = "Integritas data terverifikasi oleh authentication tag"
    password = "SecurePassword"

    payload = encrypt_message(pesan, password)
    embed_lsb(cover_path, payload, stego_path)

    # Buka citra stego, ubah bit piksel pada area ciphertext payload
    # Indeks 0..31 = header panjang (4 byte)
    # Indeks 32..447 = MAGIC (8 byte) + SALT (16 byte) + NONCE (12 byte) + TAG (16 byte) = 52 byte * 8 = 416 bit
    # Indeks 448 ke atas = Ciphertext
    with Image.open(stego_path) as img:
        stego_pixels = np.array(img.convert("RGB"), dtype=np.uint8)

    # Ubah 1 bit LSB pada indeks flat 500 (area ciphertext)
    stego_pixels.reshape(-1)[500] ^= 1

    tampered_stego_path = str(tmp_path / "tampered_stego.png")
    Image.fromarray(stego_pixels).save(tampered_stego_path, format="PNG")

    # Ekstraksi tetap berjalan namun payload biner telah berubah pada bagian ciphertext
    extracted_tampered = extract_lsb(tampered_stego_path)
    assert extracted_tampered != payload
    assert extracted_tampered.startswith(b"AESLSB1!")  # MAGIC tetap utuh

    # Dekripsi harus menolak karena authentication tag GCM tidak cocok
    with pytest.raises(ValueError, match="Dekripsi gagal"):
        decrypt_message(extracted_tampered, password)
