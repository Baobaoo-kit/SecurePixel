"""Test suite untuk validasi integrasi antarmuka Tkinter SecurePixel Desktop.

Menguji:
1. Pemuatan MainWindow dan inisialisasi seluruh view modular.
2. Navigasi antar halaman (Dashboard, Encrypt, Decrypt, Analysis, Manual, About).
3. Pembaruan AppState dan reaksinya terhadap widget Dashboard.
4. Operasi AnalysisView dengan citra nyata.
5. Operasi EncryptView dan DecryptView secara integratif.
"""

import os
import tempfile
import tkinter as tk
import numpy as np
from PIL import Image
import pytest

from ui.main_window import MainWindow
from ui.components import AppState
from ui.dashboard_view import DashboardView
from ui.encrypt_view import EncryptView
from ui.decrypt_view import DecryptView
from ui.analysis_view import AnalysisView
from ui.manual_view import ManualView
from ui.about_view import AboutView
from core.crypto import encrypt_message, decrypt_message
from core.steganography import embed_lsb, extract_lsb
from core.image_metrics import calculate_metrics


@pytest.fixture(scope="module")
def sample_test_images():
    """Membuat citra dummy sementara untuk pengujian GUI."""
    temp_dir = tempfile.mkdtemp()
    orig_path = os.path.join(temp_dir, "test_orig.png")
    stego_path = os.path.join(temp_dir, "test_stego.png")

    # Buat cover 80x80 RGB
    np.random.seed(42)
    img_data = np.random.randint(50, 200, (80, 80, 3), dtype=np.uint8)
    Image.fromarray(img_data).save(orig_path, format="PNG")

    # Buat stego berisi payload terenkripsi
    payload = encrypt_message("Pesan Rahasia GUI Testing", "PasswordAman123!")
    embed_lsb(orig_path, payload, stego_path)

    yield orig_path, stego_path, temp_dir

    # Cleanup
    for f in [orig_path, stego_path]:
        if os.path.exists(f):
            os.remove(f)
    if os.path.exists(temp_dir):
        try:
            os.rmdir(temp_dir)
        except Exception:
            pass


def test_main_window_initialization():
    """Menguji inisialisasi MainWindow dan keberadaan seluruh 6 view."""
    root = tk.Tk()
    root.withdraw()  # Sembunyikan window dari layar selama test

    try:
        app = MainWindow(root)

        # Pastikan 6 rute view terdaftar
        assert "dashboard" in app.views
        assert "encrypt" in app.views
        assert "decrypt" in app.views
        assert "analysis" in app.views
        assert "manual" in app.views
        assert "about" in app.views

        # Pastikan tipe kelas tiap view sesuai
        assert isinstance(app.views["dashboard"], DashboardView)
        assert isinstance(app.views["encrypt"], EncryptView)
        assert isinstance(app.views["decrypt"], DecryptView)
        assert isinstance(app.views["analysis"], AnalysisView)
        assert isinstance(app.views["manual"], ManualView)
        assert isinstance(app.views["about"], AboutView)

        # Uji navigasi ke setiap halaman
        for route in ["dashboard", "encrypt", "decrypt", "analysis", "manual", "about"]:
            app.navigate_to(route)
            assert app.current_route == route

        root.update()
    finally:
        root.destroy()


def test_dashboard_state_sync():
    """Menguji sinkronisasi AppState ke widget kartu di DashboardView."""
    root = tk.Tk()
    root.withdraw()

    try:
        app = MainWindow(root)
        dashboard: DashboardView = app.views["dashboard"]

        # Catat nilai awal (yang mungkin termuat dari JSON lokal)
        initial_enc = app.app_state.total_encrypted
        initial_dec = app.app_state.total_decrypted
        initial_act_count = len(app.app_state.activities)

        assert dashboard.card_encrypt.val_label.cget("text") == str(initial_enc)
        assert dashboard.card_decrypt.val_label.cget("text") == str(initial_dec)

        # Simulasikan catatan aktivitas enkripsi
        app.app_state.record_encryption("cover.png", 100, 2400, 0.05, 61.15)
        root.update()

        assert dashboard.card_encrypt.val_label.cget("text") == str(initial_enc + 1)
        assert len(app.app_state.activities) == initial_act_count + 1

        # Simulasikan catatan aktivitas dekripsi
        app.app_state.record_decryption("stego.png", 25)
        root.update()

        assert dashboard.card_decrypt.val_label.cget("text") == str(initial_dec + 1)
        assert len(app.app_state.activities) == initial_act_count + 2

    finally:
        root.destroy()


def test_analysis_view_calculation(sample_test_images):
    """Menguji pemrosesan metrik citra di AnalysisView."""
    orig_path, stego_path, _ = sample_test_images

    root = tk.Tk()
    root.withdraw()

    try:
        app = MainWindow(root)
        analysis: AnalysisView = app.views["analysis"]

        # Muat gambar ke preview box secara manual
        analysis.original_path = orig_path
        analysis.preview_orig.load_image(orig_path)
        analysis.stego_path = stego_path
        analysis.preview_stego.load_image(stego_path)

        # Jalankan kalkulasi
        analysis._run_analysis()
        root.update()

        # Periksa nilai MSE dan PSNR yang dihasilkan
        mse_text = analysis.lbl_mse_val.cget("text")
        psnr_text = analysis.lbl_psnr_val.cget("text")

        assert mse_text != "-"
        assert float(mse_text) > 0.0
        assert "dB" in psnr_text
        assert analysis.lbl_dim_val.cget("text") == "80 × 80 px"
        assert "Baik" in analysis.lbl_status_val.cget("text") or "Sangat Baik" in analysis.lbl_status_val.cget("text")

    finally:
        root.destroy()


def test_encrypt_and_decrypt_view_workflow(sample_test_images):
    """Menguji alur kerja fungsi internal EncryptView dan DecryptView."""
    orig_path, _, _ = sample_test_images

    root = tk.Tk()
    root.withdraw()

    try:
        app = MainWindow(root)
        enc_view: EncryptView = app.views["encrypt"]
        dec_view: DecryptView = app.views["decrypt"]

        # 1. Simulasikan pengisian form di EncryptView
        enc_view.cover_image_path = orig_path
        enc_view.preview_cover.load_image(orig_path)
        enc_view.msg_text.insert("1.0", "Kerahasiaan Pesan SecurePixel 2026")
        enc_view.entry_pwd.insert(0, "KunciRahasia789!")
        enc_view.entry_pwd_confirm.insert(0, "KunciRahasia789!")

        # Enkripsi & sisipkan menggunakan fungsi core
        payload = encrypt_message("Kerahasiaan Pesan SecurePixel 2026", "KunciRahasia789!")
        temp_fd, temp_stego = tempfile.mkstemp(suffix=".png", prefix="test_stego_")
        os.close(temp_fd)
        embed_summary = embed_lsb(orig_path, payload, temp_stego)
        metrics = calculate_metrics(orig_path, temp_stego)

        # Trigger callback sukses UI
        enc_view._on_encryption_success(
            orig_path, temp_stego, len(payload), embed_summary["kapasitas_byte"], metrics["mse"], metrics["psnr"]
        )
        root.update()

        assert enc_view.res_payload_lbl.cget("text") != ""
        assert enc_view.res_mse_lbl.cget("text") != ""
        assert enc_view.res_psnr_lbl.cget("text") != ""
        assert enc_view.stego_temp_path == temp_stego

        # 2. Simulasikan pengisian form di DecryptView dengan stego hasil enkripsi
        dec_view.stego_image_path = temp_stego
        dec_view.preview_stego.load_image(temp_stego)
        dec_view.entry_pwd.insert(0, "KunciRahasia789!")

        # Ekstrak dan dekripsi
        extracted = extract_lsb(temp_stego)
        plaintext = decrypt_message(extracted, "KunciRahasia789!")
        assert plaintext == "Kerahasiaan Pesan SecurePixel 2026"

        # Panggil callback sukses UI
        dec_view._on_decryption_success(temp_stego, plaintext, len(extracted))
        root.update()

        displayed_text = dec_view.msg_result_text.get("1.0", "end-1c")
        assert displayed_text == "Kerahasiaan Pesan SecurePixel 2026"

        # Uji jika password salah
        with pytest.raises(ValueError, match="Dekripsi gagal: kata sandi salah atau payload rusak"):
            decrypt_message(extracted, "PasswordSalahTotal!")

        # Bersihkan temp stego
        if os.path.exists(temp_stego):
            try:
                os.remove(temp_stego)
            except Exception:
                pass

    finally:
        root.destroy()


def test_manual_and_about_views_render():
    """Menguji bahwa ManualView dan AboutView dapat dirender tanpa exception."""
    root = tk.Tk()
    root.withdraw()

    try:
        app = MainWindow(root)

        # Navigasi ke ManualView
        app.navigate_to("manual")
        root.update()
        manual_view: ManualView = app.views["manual"]
        assert len(manual_view.winfo_children()) > 0

        # Navigasi ke AboutView
        app.navigate_to("about")
        root.update()
        about_view: AboutView = app.views["about"]
        assert len(about_view.winfo_children()) > 0

    finally:
        root.destroy()

