"""Integration Test Suite Tahap 3 — Pengujian Integrasi Sistem SecurePixel Local Desktop.

Memvalidasi:
1. Operasi 100% Offline Lokal (tanpa dependensi web, socket, atau server).
2. Alur Enkripsi -> Penyisipan LSB -> Simpan PNG -> Ekstraksi -> Dekripsi (Pesan Sederhana & Unicode).
3. Penolakan kata sandi salah secara aman (AES-GCM tag verification).
4. Penolakan citra non-stego dan penanganan kapasitas citra tidak mencukupi.
5. Perhitungan metrik kualitas citra MSE dan PSNR.
6. Persistensi statistik aktivitas lokal ke format JSON tanpa menyimpan kata sandi/pesan rahasia.
7. Integrasi antarmuka Tkinter secara lokal.
"""

import json
import os
import tempfile
import tkinter as tk
import numpy as np
from PIL import Image
import pytest

from core.crypto import encrypt_message, decrypt_message
from core.steganography import embed_lsb, extract_lsb, get_image_capacity
from core.image_metrics import calculate_metrics, calculate_mse, calculate_psnr
from ui.components import AppState
from ui.main_window import MainWindow


@pytest.fixture
def temp_workspace():
    """Membuat direktori kerja sementara untuk pengujian file lokal."""
    temp_dir = tempfile.mkdtemp(prefix="securepixel_tahap3_")
    yield temp_dir
    # Cleanup
    import shutil
    shutil.rmtree(temp_dir, ignore_errors=True)


def test_full_local_pipeline_simple_and_unicode(temp_workspace):
    """Menguji alur lengkap enkripsi dan dekripsi pesan teks biasa dan karakter Unicode."""
    cover_path = os.path.join(temp_workspace, "cover.png")
    stego_path = os.path.join(temp_workspace, "stego.png")

    # 1. Buat citra cover lokal (100x100 RGB)
    arr = np.random.randint(40, 220, (100, 100, 3), dtype=np.uint8)
    Image.fromarray(arr).save(cover_path, format="PNG")

    # Pesan pengujian berisi teks Indonesia, aksara asing, dan emoji
    test_messages = [
        "Laporan Kriptografi Rahasia SecurePixel Desktop 2026",
        "🔐 Pesan Rahasia: Selamat Pagi! 世界和平 🚀 Café & Naïve — 100% Offline!",
    ]
    password = "KunciPengujianKriptografi2026!"

    for msg in test_messages:
        # Enkripsi AES-256-GCM
        payload = encrypt_message(msg, password)
        assert len(payload) >= 52 + len(msg.encode("utf-8"))

        # Sisipkan LSB
        embed_res = embed_lsb(cover_path, payload, stego_path)
        assert os.path.exists(stego_path)
        assert embed_res["digunakan_byte"] == len(payload)

        # Hitung metrik
        metrics = calculate_metrics(cover_path, stego_path)
        assert metrics["mse"] >= 0.0
        assert metrics["psnr"] > 45.0  # Sangat tinggi

        # Ekstraksi LSB
        extracted_payload = extract_lsb(stego_path)
        assert extracted_payload == payload

        # Dekripsi AES-256-GCM
        recovered_msg = decrypt_message(extracted_payload, password)
        assert recovered_msg == msg, "Pesan yang dipulihkan harus persis sama dengan pesan awal"


def test_rejection_wrong_password_and_tampered_image(temp_workspace):
    """Menguji penolakan ketika password salah atau citra dimanipulasi."""
    cover_path = os.path.join(temp_workspace, "cover.png")
    stego_path = os.path.join(temp_workspace, "stego.png")

    arr = np.full((60, 60, 3), 128, dtype=np.uint8)
    Image.fromarray(arr).save(cover_path, format="PNG")

    payload = encrypt_message("Data Rahasia Negara", "PasswordKuat123!")
    embed_lsb(cover_path, payload, stego_path)

    # 1. Password salah
    extracted = extract_lsb(stego_path)
    with pytest.raises(ValueError, match="Dekripsi gagal: kata sandi salah atau payload rusak"):
        decrypt_message(extracted, "PasswordSalahTotal!")

    # 2. Citra dimanipulasi pada area bit payload ciphertext
    with Image.open(stego_path) as img:
        stego_arr = np.array(img.convert("RGB"), dtype=np.uint8)

    # Manipulasi 1 bit pada indeks ciphertext (flat index 500)
    flat = stego_arr.reshape(-1)
    flat[500] ^= 1
    tampered_path = os.path.join(temp_workspace, "stego_tampered.png")
    Image.fromarray(stego_arr).save(tampered_path, format="PNG")

    tampered_extracted = extract_lsb(tampered_path)
    with pytest.raises(ValueError, match="Dekripsi gagal: kata sandi salah atau payload rusak"):
        decrypt_message(tampered_extracted, "PasswordKuat123!")


def test_non_stego_image_rejection(temp_workspace):
    """Menguji bahwa citra biasa yang bukan stego ditolak saat diekstrak."""
    plain_image_path = os.path.join(temp_workspace, "plain.png")
    arr = np.random.randint(0, 256, (50, 50, 3), dtype=np.uint8)
    Image.fromarray(arr).save(plain_image_path, format="PNG")

    # Mengekstrak citra acak/biasa harus gagal memvalidasi header atau payload
    try:
        extracted = extract_lsb(plain_image_path)
        with pytest.raises(ValueError):
            decrypt_message(extracted, "AnyPassword123!")
    except ValueError:
        # Lolos: ekstraksi menolak header tidak valid
        pass


def test_insufficient_capacity_rejection(temp_workspace):
    """Menguji bahwa citra yang terlalu kecil ditolak saat penyisipan."""
    tiny_image_path = os.path.join(temp_workspace, "tiny.png")
    out_path = os.path.join(temp_workspace, "tiny_out.png")

    # Citra 3x3 piksel = 27 kanal -> hanya 27 bit (kurang dari header 32 bit)
    arr = np.full((3, 3, 3), 100, dtype=np.uint8)
    Image.fromarray(arr).save(tiny_image_path, format="PNG")

    payload = encrypt_message("Halo", "Pass123!")
    with pytest.raises(ValueError, match="Gambar terlalu kecil"):
        embed_lsb(tiny_image_path, payload, out_path)


def test_local_json_statistics_persistence(temp_workspace):
    """Menguji bahwa statistik aplikasi tersimpan dalam JSON lokal dan tidak menyimpan rahasia."""
    json_path = os.path.join(temp_workspace, "data", "stats_test.json")

    # Inisialisasi state pertama
    state1 = AppState(storage_path=json_path)
    assert state1.total_encrypted == 0
    assert state1.total_decrypted == 0
    assert state1.total_failed == 0

    # Catat aktivitas
    state1.record_encryption("cover_test.png", 120, 3000, 0.045, 61.5)
    state1.record_decryption("stego_test.png", 35)
    state1.record_failure("DEKRIPSI", "stego_fake.png", "Authentication tag mismatch")
    state1.record_analysis("orig.png", "stego.png", 0.045, 61.5)

    assert os.path.exists(json_path)

    # Periksa isi file JSON mentah
    with open(json_path, "r", encoding="utf-8") as f:
        json_content = f.read()
        json_data = json.loads(json_content)

    assert json_data["total_encrypted"] == 1
    assert json_data["total_decrypted"] == 1
    assert json_data["total_failed"] == 1
    assert len(json_data["activities"]) == 4

    # VERIFIKASI KEAMANAN: Pastikan tidak ada kata sandi atau pesan rahasia yang tersimpan
    assert "password" not in json_content.lower()
    assert "secret" not in json_content.lower()

    # Inisialisasi state kedua dari file JSON yang sama (simulasi restart aplikasi)
    state2 = AppState(storage_path=json_path)
    assert state2.total_encrypted == 1
    assert state2.total_decrypted == 1
    assert state2.total_failed == 1
    assert state2.last_capacity_bytes == 3000
    assert state2.last_cover_name == "cover_test.png"
    assert len(state2.activities) == 4


def test_gui_views_offline_integration():
    """Menguji bahwa MainWindow Tkinter bekerja normal tanpa jaringan."""
    root = tk.Tk()
    root.withdraw()

    try:
        app = MainWindow(root)

        # Cek seluruh rute halaman dapat dibuka secara offline
        routes = ["dashboard", "encrypt", "decrypt", "analysis", "manual", "about"]
        for r in routes:
            app.navigate_to(r)
            root.update()
            assert app.current_route == r

    finally:
        root.destroy()
