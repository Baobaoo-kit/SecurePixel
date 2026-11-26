"""Halaman Tentang Aplikasi (About View) untuk SecurePixel Desktop.

Menyajikan informasi:
1. Identitas aplikasi SecurePixel Desktop & Versi.
2. Tujuan dan latar belakang pengembangan aplikasi.
3. Deskripsi mendalam mengenai Kriptografi AES-256-GCM.
4. Deskripsi mendalam mengenai Steganografi Citra LSB.
5. Arsitektur teknologi dan pustaka yang digunakan.
6. Panduan alur kerja keamanan berlapis (Defense-in-depth).
"""

from typing import Optional
import tkinter as tk
from ui.components import (
    AppState,
    BG_CARD,
    BG_CARD_WHITE,
    BG_PAGE,
    COLOR_BORDER,
    COLOR_DARK_BLUE,
    COLOR_PRIMARY,
    COLOR_SUCCESS,
    FONT_FAMILY,
    CardFrame,
    ModernButton,
    ScrollableFrame,
)


class AboutView(tk.Frame):
    """View informasi mengenai aplikasi SecurePixel Desktop."""

    def __init__(self, parent, state: Optional[AppState] = None, app_state: Optional[AppState] = None, **kwargs):
        super().__init__(parent, bg=BG_PAGE, **kwargs)
        self.state = state or app_state or AppState()
        self.app_state = self.state
        self._build_ui()

    def _build_ui(self) -> None:
        scrollable = ScrollableFrame(self)
        scrollable.pack(fill="both", expand=True)
        content = scrollable.scrollable_content

        # Header Halaman
        header_frame = tk.Frame(content, bg=BG_PAGE)
        header_frame.pack(fill="x", padx=28, pady=(24, 16))

        title_lbl = tk.Label(
            header_frame,
            text="Tentang SecurePixel Desktop",
            font=(FONT_FAMILY, 18, "bold"),
            bg=BG_PAGE,
            fg=COLOR_DARK_BLUE,
        )
        title_lbl.pack(anchor="w")

        desc_lbl = tk.Label(
            header_frame,
            text="Sistem Pengamanan Ganda Pesan Rahasia Menggunakan Kriptografi Terautentikasi AES-256-GCM dan Steganografi Citra Digital LSB.",
            font=(FONT_FAMILY, 9),
            bg=BG_PAGE,
            fg="#7C8495",
        )
        desc_lbl.pack(anchor="w", pady=(4, 0))

        # ====================================================================
        # KARTU 1: IDENTITAS & TUJUAN UTAMA
        # ====================================================================
        card_identity = CardFrame(
            content,
            title="Identitas & Visi Aplikasi",
            subtitle="SecurePixel Desktop v1.0.0 — Kriptografi & Steganografi Hibrida",
        )
        card_identity.pack(fill="x", padx=28, pady=(0, 16))

        identity_banner = tk.Frame(card_identity.content, bg="#EFF4FE", highlightthickness=1, highlightbackground="#D2E0FB")
        identity_banner.pack(fill="x", pady=(0, 12))

        logo_lbl = tk.Label(identity_banner, text="🛡️", font=(FONT_FAMILY, 32), bg="#EFF4FE")
        logo_lbl.pack(side="left", padx=16, pady=12)

        meta_frame = tk.Frame(identity_banner, bg="#EFF4FE")
        meta_frame.pack(side="left", fill="both", expand=True, pady=12)

        tk.Label(meta_frame, text="SecurePixel Desktop", font=(FONT_FAMILY, 15, "bold"), bg="#EFF4FE", fg=COLOR_PRIMARY).pack(anchor="w")
        tk.Label(meta_frame, text="Versi: 1.0.0 (Release Build) | Lisensi: Educational / Academic", font=(FONT_FAMILY, 9), bg="#EFF4FE", fg="#4B5563").pack(anchor="w")
        tk.Label(meta_frame, text="Arsitektur: Desktop Standalone (Python Tkinter UI + Core NumPy & PyCryptodome)", font=(FONT_FAMILY, 9), bg="#EFF4FE", fg="#6B7280").pack(anchor="w")

        purpose_text = (
            "SecurePixel Desktop dibangun dengan tujuan mengimplementasikan konsep pertahanan berlapis (Defense-in-Depth) "
            "untuk komunikasi rahasia. Dengan menggabungkan Kriptografi Modern (AES-256-GCM) dan Steganografi Digital "
            "(Least Significant Bit), aplikasi ini memberikan dua lapis perlindungan mutlak:\n\n"
            "1. Perlindungan Keberadaan (Steganografi): Pihak ketiga atau perantara jaringan tidak akan menyadari bahwa citra cover "
            "membawa pesan tersembunyi, karena perubahan visual bernilai imperceptible (PSNR tinggi > 50 dB).\n"
            "2. Perlindungan Kerahasiaan & Integritas (Kriptografi): Bahkan jika pihak ketiga mencurigai dan berhasil mengekstrak payload, "
            "mereka tidak dapat membaca isi pesan tanpa kunci kata sandi, serta tidak dapat memalsukan pesan karena dilindungi tag autentikasi 128-bit."
        )
        tk.Label(card_identity.content, text=purpose_text, font=(FONT_FAMILY, 9), bg=BG_CARD_WHITE, fg="#374151", justify="left").pack(anchor="w", padx=4, pady=(0, 4))

        # ====================================================================
        # KARTU 2: METODE & ALGORITMA
        # ====================================================================
        card_methods = CardFrame(
            content,
            title="Deskripsi Fondasi Algoritma",
            subtitle="Spesifikasi teknis kriptografi dan penyisipan steganografi",
        )
        card_methods.pack(fill="x", padx=28, pady=(0, 16))

        # Sub-bagian AES
        aes_box = tk.Frame(card_methods.content, bg="#F9FAFB", highlightthickness=1, highlightbackground=COLOR_BORDER)
        aes_box.pack(fill="x", pady=(0, 10))

        tk.Label(aes_box, text="🔐 Kriptografi AES-256-GCM & PBKDF2:", font=(FONT_FAMILY, 10, "bold"), bg="#F9FAFB", fg=COLOR_DARK_BLUE).pack(anchor="w", padx=12, pady=(10, 4))
        aes_desc = (
            "• AES-256 dalam mode Galois/Counter Mode (GCM) dipilih karena merupakan cipher AEAD (Authenticated Encryption with Associated Data).\n"
            "• Menyediakan kerahasiaan sekaligus integritas dan autentisitas data secara simultan tanpa overhead HMAC eksternal.\n"
            "• Kunci 256-bit diturunkan secara deterministik dari password pengguna menggunakan PBKDF2-HMAC-SHA256 dengan 200.000 putaran iterasi.\n"
            "• Menggunakan Salt 16 byte acak kriptografis untuk mencegah serangan pra-komputasi (Rainbow Table) dan Nonce 12 byte unik per proses enkripsi.\n"
            "• Menghasilkan Tag Autentikasi 16 byte (128 bit) yang memvalidasi bahwa payload tidak diubah atau dirusak selama transmisi."
        )
        tk.Label(aes_box, text=aes_desc, font=(FONT_FAMILY, 9), bg="#F9FAFB", fg="#4B5563", justify="left").pack(anchor="w", padx=12, pady=(0, 10))

        # Sub-bagian LSB
        lsb_box = tk.Frame(card_methods.content, bg="#F9FAFB", highlightthickness=1, highlightbackground=COLOR_BORDER)
        lsb_box.pack(fill="x", pady=(0, 4))

        tk.Label(lsb_box, text="🖼️ Steganografi Citra Least Significant Bit (LSB):", font=(FONT_FAMILY, 10, "bold"), bg="#F9FAFB", fg=COLOR_DARK_BLUE).pack(anchor="w", padx=12, pady=(10, 4))
        lsb_desc = (
            "• Bekerja pada ranah spasial (spatial domain) pada citra digital RGB (3 kanal warna: Red, Green, Blue).\n"
            "• Setiap piksel 8-bit memiliki bit ke-0 (Least Significant Bit) yang hanya mewakili nilai intensitas 1 (dari skala 0 hingga 255).\n"
            "• Bit data payload disubstitusikan ke dalam bit LSB menggunakan operasi bitwise masking (& 0xFE) dan OR (| bit).\n"
            "• Header 4-byte (32-bit unsigned integer big-endian) disisipkan pada awal citra untuk merekam ukuran pasti payload.\n"
            "• Citra stego wajib disimpan dalam format PNG (lossless compression) guna mencegah hilangnya data akibat artefak kompresi lossy (seperti JPEG)."
        )
        tk.Label(lsb_box, text=lsb_desc, font=(FONT_FAMILY, 9), bg="#F9FAFB", fg="#4B5563", justify="left").pack(anchor="w", padx=12, pady=(0, 10))

        # ====================================================================
        # KARTU 3: TEKNOLOGI & PUSTAKA
        # ====================================================================
        card_tech = CardFrame(
            content,
            title="Arsitektur Teknologi yang Digunakan",
            subtitle="Daftar pustaka Python yang mendasari aplikasi SecurePixel Desktop",
        )
        card_tech.pack(fill="x", padx=28, pady=(0, 24))

        tech_list = [
            ("Python 3.10+", "Bahasa pemrograman utama dengan kode modular dan pengetikan tipe (type annotations).", "Language"),
            ("PyCryptodome", "Implementasi primitif kriptografis resmi untuk AES-256-GCM dan PBKDF2-HMAC-SHA256.", "Security"),
            ("NumPy", "Manipulasi array multidimensi cepat uint8 dan float64 untuk LSB bit-level dan kalkulasi MSE/PSNR.", "Computation"),
            ("Pillow (PIL)", "Pemuatan, konversi RGB, pembacaan resolusi, dan penyimpanan lossless citra PNG.", "Imaging"),
            ("Tkinter & ttk", "Kerangka kerja graphical user interface desktop native responsif tanpa dependensi web berat.", "UI Framework"),
            ("Pytest", "Suite pengujian unit terotomasi yang memvalidasi integritas kriptografi dan steganografi.", "Quality Assurance"),
        ]

        table_frame = tk.Frame(card_tech.content, bg=BG_CARD_WHITE)
        table_frame.pack(fill="x", pady=4)

        for name, desc, tag in tech_list:
            row = tk.Frame(table_frame, bg="#F9FAFC", highlightthickness=1, highlightbackground=COLOR_BORDER)
            row.pack(fill="x", pady=3)

            tag_lbl = tk.Label(row, text=tag.upper(), font=(FONT_FAMILY, 7, "bold"), bg="#EEF2F6", fg="#475569", width=12, padx=4, pady=4)
            tag_lbl.pack(side="left", padx=8, pady=6)

            name_lbl = tk.Label(row, text=name, font=(FONT_FAMILY, 9, "bold"), bg="#F9FAFC", fg=COLOR_PRIMARY, width=16, anchor="w")
            name_lbl.pack(side="left", padx=6)

            desc_lbl_item = tk.Label(row, text=desc, font=(FONT_FAMILY, 9), bg="#F9FAFC", fg="#475569", anchor="w")
            desc_lbl_item.pack(side="left", fill="x", expand=True, padx=6)
