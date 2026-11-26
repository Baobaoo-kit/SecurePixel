"""Halaman Ekstraksi & Dekripsi Pesan SecurePixel Desktop.

Mengekstrak payload LSB dari citra stego PNG dan mendekripsinya
menggunakan AES-256-GCM. Pesan hanya ditampilkan setelah verifikasi
authentication tag berhasil 100%.
"""

import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox
from typing import Optional

from core.crypto import decrypt_message
from core.steganography import extract_lsb
from ui.components import (
    AppState,
    BG_CARD,
    BG_CARD_WHITE,
    BG_PAGE,
    COLOR_BORDER,
    COLOR_DARK_BLUE,
    COLOR_INFO,
    COLOR_PRIMARY,
    COLOR_SUCCESS,
    FONT_FAMILY,
    CardFrame,
    ImagePreviewBox,
    ModernButton,
    NotificationBanner,
    ScrollableFrame,
    TEXT_MUTED,
    TEXT_PRIMARY,
)


class DecryptView(tk.Frame):
    """Tampilan halaman Ekstraksi dan Dekripsi Pesan."""

    def __init__(self, parent, state: Optional[AppState] = None, app_state: Optional[AppState] = None, **kwargs):
        super().__init__(parent, bg=BG_PAGE, **kwargs)

        self.state = state or app_state or AppState()
        self.app_state = self.state
        self.stego_image_path: Optional[str] = None
        self.show_password: bool = False
        self.decrypted_text: str = ""

        self.scroll = ScrollableFrame(self, bg=BG_PAGE)
        self.scroll.pack(fill="both", expand=True)
        container = self.scroll.scrollable_content

        # --------------------------------------------------------------------
        # 1. HEADER HALAMAN
        # --------------------------------------------------------------------
        header_frame = tk.Frame(container, bg=BG_PAGE)
        header_frame.pack(fill="x", padx=28, pady=(24, 12))

        title_lbl = tk.Label(
            header_frame,
            text="Ekstraksi & Dekripsi Pesan",
            font=(FONT_FAMILY, 18, "bold"),
            bg=BG_PAGE,
            fg=COLOR_DARK_BLUE,
            anchor="w",
        )
        title_lbl.pack(fill="x")

        sub_lbl = tk.Label(
            header_frame,
            text="Ekstrak payload biner tersembunyi dari bit LSB citra PNG, lalu dekripsi dengan kata sandi AES-GCM.",
            font=(FONT_FAMILY, 10),
            bg=BG_PAGE,
            fg=TEXT_MUTED,
            anchor="w",
        )
        sub_lbl.pack(fill="x", pady=(2, 0))

        # Banner Notifikasi
        self.banner = NotificationBanner(container)
        self.banner.pack(fill="x", padx=28, pady=(0, 10))

        # --------------------------------------------------------------------
        # 2. FORM DUA KOLOM
        # --------------------------------------------------------------------
        cols_frame = tk.Frame(container, bg=BG_PAGE)
        cols_frame.pack(fill="both", expand=True, padx=28, pady=(0, 16))
        cols_frame.columnconfigure(0, weight=1)
        cols_frame.columnconfigure(1, weight=1)

        # ====================================================================
        # KOLOM KIRI: PILIH CITRA STEGO PNG
        # ====================================================================
        left_col = tk.Frame(cols_frame, bg=BG_PAGE)
        left_col.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        card_stego = CardFrame(
            left_col,
            title="1. Pilih Citra Stego",
            subtitle="Pilih file citra stego format PNG yang berisi pesan",
            bg=BG_CARD_WHITE,
        )
        card_stego.pack(fill="both", expand=True)

        self.preview_stego = ImagePreviewBox(
            card_stego.content,
            max_size=(340, 210),
            placeholder_text="Klik tombol di bawah untuk memilih gambar stego PNG",
            placeholder_icon="🔍",
        )
        self.preview_stego.pack(fill="x", pady=(0, 12))

        btn_select_stego = ModernButton(
            card_stego.content,
            text="Pilih Gambar Stego (.PNG)...",
            icon="📁",
            bg=BG_CARD,
            fg=COLOR_DARK_BLUE,
            border_color=COLOR_BORDER,
            hover_bg="#E8EDF8",
            command=self._on_select_stego,
        )
        btn_select_stego.pack(fill="x", pady=(0, 10))

        # Petunjuk format
        info_box = tk.Frame(card_stego.content, bg=BG_CARD, padx=12, pady=10)
        info_box.pack(fill="x")

        ib_lbl = tk.Label(
            info_box,
            text="Pastikan citra stego adalah file PNG yang belum dikompresi ulang oleh aplikasi chatting "
                 "atau diedit, agar integritas bit LSB tetap utuh.",
            font=(FONT_FAMILY, 8),
            bg=BG_CARD,
            fg=TEXT_MUTED,
            anchor="w",
            wraplength=320,
            justify="left",
        )
        ib_lbl.pack(fill="x")

        # ====================================================================
        # KOLOM KANAN: INPUT KATA SANDI & PROSES
        # ====================================================================
        right_col = tk.Frame(cols_frame, bg=BG_PAGE)
        right_col.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        card_auth = CardFrame(
            right_col,
            title="2. Masukkan Kata Sandi Dekripsi",
            subtitle="Kata sandi yang sama persis seperti saat proses enkripsi",
            bg=BG_CARD_WHITE,
        )
        card_auth.pack(fill="both", expand=True)

        pwd_lbl = tk.Label(
            card_auth.content,
            text="Kata Sandi Dekripsi AES:",
            font=(FONT_FAMILY, 9, "bold"),
            bg=BG_CARD_WHITE,
            fg=TEXT_PRIMARY,
            anchor="w",
        )
        pwd_lbl.pack(fill="x", pady=(0, 4))

        pwd_frame = tk.Frame(card_auth.content, bg=COLOR_BORDER)
        pwd_frame.pack(fill="x", pady=(0, 6))

        self.entry_pwd = tk.Entry(
            pwd_frame,
            font=(FONT_FAMILY, 10),
            bg="#FFFFFF",
            fg=TEXT_PRIMARY,
            relief="flat",
            bd=0,
            show="•",
        )
        self.entry_pwd.pack(fill="x", padx=8, pady=6)

        # Toggle Tampilkan Password
        self.btn_toggle_pwd = tk.Button(
            card_auth.content,
            text="👁️ Tampilkan Kata Sandi",
            font=(FONT_FAMILY, 8),
            bg=BG_CARD_WHITE,
            fg=COLOR_PRIMARY,
            relief="flat",
            bd=0,
            cursor="hand2",
            command=self._on_toggle_password,
            anchor="w",
        )
        self.btn_toggle_pwd.pack(fill="x", pady=(0, 16))

        # Info Keamanan Autentikasi
        auth_note = tk.Frame(card_auth.content, bg=BG_CARD, padx=12, pady=10)
        auth_note.pack(fill="x", pady=(0, 16))

        an_title = tk.Label(
            auth_note,
            text="PROTEKSI KEAMANAN INTEGRITAS (AES-GCM)",
            font=(FONT_FAMILY, 8, "bold"),
            bg=BG_CARD,
            fg=COLOR_DARK_BLUE,
            anchor="w",
        )
        an_title.pack(fill="x")

        an_desc = tk.Label(
            auth_note,
            text="Pesan rahasia tidak akan pernah ditampilkan jika kata sandi salah "
                 "atau jika autentikasi tag mendeteksi perubahan sekecil apa pun pada data stego.",
            font=(FONT_FAMILY, 8),
            bg=BG_CARD,
            fg=TEXT_MUTED,
            anchor="w",
            wraplength=320,
            justify="left",
        )
        an_desc.pack(fill="x", pady=(2, 0))

        # Tombol Utama: Ekstrak dan Dekripsi
        self.btn_decrypt = ModernButton(
            card_auth.content,
            text="Ekstrak dan Dekripsi Pesan",
            icon="🔓",
            bg=COLOR_PRIMARY,
            command=self._on_start_decrypt,
        )
        self.btn_decrypt.pack(fill="x")

        # --------------------------------------------------------------------
        # 3. KARTU HASIL DEKRIPSI (TERSEMBUNYI SAAT AWAL)
        # --------------------------------------------------------------------
        self.result_card = CardFrame(
            container,
            title="3. Pesan Asli Berhasil Dipulihkan",
            subtitle="Verifikasi authentication tag AES-256-GCM valid 100%. Data otentik dan utuh.",
            bg=BG_CARD_WHITE,
        )
        # Disembunyikan sampai proses berhasil

        res_inner = self.result_card.content

        # Header status sukses
        status_bar = tk.Frame(res_inner, bg="#EAF7F1", padx=12, pady=8)
        status_bar.pack(fill="x", pady=(0, 12))

        self.status_detail_lbl = tk.Label(
            status_bar,
            text="✔ Terverifikasi Otentik: AES-256-GCM authentication tag valid. Integritas data terjamin.",
            font=(FONT_FAMILY, 9, "bold"),
            bg="#EAF7F1",
            fg=COLOR_SUCCESS,
            anchor="w",
        )
        self.status_detail_lbl.pack(fill="x")

        # Textarea Pesan Hasil Dekripsi
        text_container = tk.Frame(res_inner, bg=COLOR_BORDER)
        text_container.pack(fill="both", expand=True, pady=(0, 12))

        self.msg_result_text = tk.Text(
            text_container,
            font=(FONT_FAMILY, 10),
            bg="#FFFFFF",
            fg=TEXT_PRIMARY,
            relief="flat",
            bd=0,
            height=6,
            wrap="word",
        )
        self.msg_result_text.pack(fill="both", expand=True, padx=1, pady=1)

        # Baris Bawah: Info karakter + Tombol Salin
        action_row = tk.Frame(res_inner, bg=BG_CARD_WHITE)
        action_row.pack(fill="x")

        self.res_char_lbl = tk.Label(
            action_row,
            text="Panjang pesan: 0 karakter",
            font=(FONT_FAMILY, 9),
            bg=BG_CARD_WHITE,
            fg=TEXT_MUTED,
        )
        self.res_char_lbl.pack(side="left")

        btn_copy = ModernButton(
            action_row,
            text="Salin Pesan ke Clipboard",
            icon="📋",
            bg=COLOR_PRIMARY,
            command=self._on_copy_message,
        )
        btn_copy.pack(side="right")

    def _on_select_stego(self) -> None:
        """Membuka dialog file untuk memilih citra stego PNG."""
        filetypes = [
            ("Citra PNG (*.png)", "*.png"),
            ("Semua File", "*.*"),
        ]
        path = filedialog.askopenfilename(title="Pilih Citra Stego PNG", filetypes=filetypes)
        if not path:
            return

        success = self.preview_stego.load_image(path)
        if not success:
            self.banner.show("Gagal memuat file citra stego. Pastikan file valid.", "danger")
            return

        self.stego_image_path = path
        self.banner.hide()
        # Sembunyikan hasil dekripsi sebelumnya jika berganti gambar
        self.result_card.pack_forget()

    def _on_toggle_password(self) -> None:
        """Mengubah visibilitas karakter kata sandi."""
        self.show_password = not self.show_password
        show_char = "" if self.show_password else "•"
        self.entry_pwd.config(show=show_char)
        btn_text = "🙈 Sembunyikan Kata Sandi" if self.show_password else "👁️ Tampilkan Kata Sandi"
        self.btn_toggle_pwd.config(text=btn_text)

    def _on_start_decrypt(self) -> None:
        """Memvalidasi input dan menjalankan ekstraksi & dekripsi di background thread."""
        self.banner.hide()
        self.result_card.pack_forget()

        if not self.stego_image_path or not os.path.exists(self.stego_image_path):
            self.banner.show("Silakan pilih file citra stego PNG terlebih dahulu.", "warning")
            return

        password = self.entry_pwd.get()
        if not password:
            self.banner.show("Kata sandi dekripsi tidak boleh kosong.", "warning")
            return

        self.btn_decrypt.config_state("disabled")
        self.banner.show("Sedang mengekstrak payload LSB & memverifikasi AES-256-GCM...", "info")

        # Jalankan di background thread agar UI tetap responsif
        thread = threading.Thread(
            target=self._run_decryption_worker,
            args=(self.stego_image_path, password),
            daemon=True,
        )
        thread.start()

    def _run_decryption_worker(self, stego_path: str, password: str) -> None:
        """Pekerja ekstraksi dan dekripsi pada background thread."""
        try:
            # 1. Ekstrak payload dari bit LSB
            payload = extract_lsb(stego_path)

            # 2. Dekripsi dan verifikasi autentikasi AES-GCM
            plaintext = decrypt_message(payload, password)

            self.after(0, self._on_decryption_success, stego_path, plaintext, len(payload))
        except Exception as e:
            self.after(0, self._on_decryption_error, stego_path, str(e))

    def _on_decryption_success(self, stego_path: str, plaintext: str, payload_size: int) -> None:
        """Callback ketika proses dekripsi berhasil."""
        self.btn_decrypt.config_state("normal")
        self.decrypted_text = plaintext

        # Tampilkan kartu hasil
        self.result_card.pack(fill="x", padx=28, pady=(0, 24))

        # Tampilkan pesan asli pada textarea
        self.msg_result_text.delete("1.0", "end")
        self.msg_result_text.insert("1.0", plaintext)
        self.res_char_lbl.config(
            text=f"Panjang pesan: {len(plaintext):,} karakter | Ukuran payload biner: {payload_size:,} byte"
        )

        # Catat aktivitas ke AppState
        stego_name = os.path.basename(stego_path)
        self.state.record_decryption(stego_name, len(plaintext))

        self.banner.show(
            f"Ekstraksi dan dekripsi berhasil! Pesan asli dipulihkan ({len(plaintext):,} karakter). "
            f"Verifikasi authentication tag AES-256-GCM valid.",
            "success",
        )

    def _on_decryption_error(self, stego_path: str, error_message: str) -> None:
        """Callback ketika proses dekripsi gagal."""
        self.btn_decrypt.config_state("normal")
        self.result_card.pack_forget()
        self.decrypted_text = ""
        self.msg_result_text.delete("1.0", "end")

        # Catat kegagalan ke AppState (tanpa menyimpan kata sandi)
        stego_name = os.path.basename(stego_path or "stego")
        self.state.record_failure("DEKRIPSI", stego_name, error_message)

        friendly_msg = (
            "Dekripsi gagal! Periksa kembali kata sandi Anda dan pastikan gambar stego PNG "
            "tidak diubah, dikompresi, atau rusak.\n\n"
            f"Detail sistem: {error_message}"
        )
        self.banner.show("Dekripsi gagal: kata sandi salah atau data stego rusak/dimanipulasi.", "danger")
        messagebox.showerror("Dekripsi Gagal", friendly_msg)

    def _on_copy_message(self) -> None:
        """Menyalin pesan teks terpulihkan ke clipboard sistem."""
        if not self.decrypted_text:
            return

        self.clipboard_clear()
        self.clipboard_append(self.decrypted_text)
        self.banner.show("Pesan rahasia berhasil disalin ke clipboard!", "info")
