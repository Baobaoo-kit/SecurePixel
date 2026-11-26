"""Halaman Enkripsi & Penyisipan Pesan SecurePixel Desktop.

Mengenkripsi pesan teks dengan AES-256-GCM (PBKDF2 200.000 iterasi)
dan menyisipkan payload ke dalam bit LSB citra cover (PNG/JPEG) secara threading
agar antarmuka tetap responsif, serta menghitung metrik citra MSE dan PSNR.
"""

import math
import os
import tempfile
import threading
import tkinter as tk
from tkinter import filedialog, messagebox
from typing import Optional

from core.crypto import encrypt_message
from core.image_metrics import calculate_metrics
from core.steganography import embed_lsb, get_image_capacity
from ui.components import (
    AppState,
    BG_CARD,
    BG_CARD_WHITE,
    BG_PAGE,
    COLOR_BORDER,
    COLOR_BORDER_FOCUS,
    COLOR_DANGER,
    COLOR_DARK_BLUE,
    COLOR_INFO,
    COLOR_PRIMARY,
    COLOR_SUCCESS,
    COLOR_WARNING,
    FONT_FAMILY,
    CardFrame,
    ImagePreviewBox,
    ModernButton,
    NotificationBanner,
    ScrollableFrame,
    TEXT_MUTED,
    TEXT_PRIMARY,
)


class EncryptView(tk.Frame):
    """Tampilan halaman Enkripsi dan Penyisipan Pesan."""

    def __init__(self, parent, state: Optional[AppState] = None, app_state: Optional[AppState] = None, **kwargs):
        super().__init__(parent, bg=BG_PAGE, **kwargs)

        self.state = state or app_state or AppState()
        self.app_state = self.state
        self.cover_image_path: Optional[str] = None
        self.stego_temp_path: Optional[str] = None
        self.capacity_bytes: int = 0
        self.show_password: bool = False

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
            text="Enkripsi & Sisipkan Pesan",
            font=(FONT_FAMILY, 18, "bold"),
            bg=BG_PAGE,
            fg=COLOR_DARK_BLUE,
            anchor="w",
        )
        title_lbl.pack(fill="x")

        sub_lbl = tk.Label(
            header_frame,
            text="Enkripsi pesan teks dengan AES-256-GCM, lalu sisipkan ke dalam bit LSB citra RGB.",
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
        # 2. AREA FORM (DUA KOLOM BERDAMPINGAN)
        # --------------------------------------------------------------------
        cols_frame = tk.Frame(container, bg=BG_PAGE)
        cols_frame.pack(fill="both", expand=True, padx=28, pady=(0, 16))
        cols_frame.columnconfigure(0, weight=1)
        cols_frame.columnconfigure(1, weight=1)

        # ====================================================================
        # KOLOM KIRI: PEMILIHAN CITRA COVER & KAPASITAS
        # ====================================================================
        left_col = tk.Frame(cols_frame, bg=BG_PAGE)
        left_col.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        card_cover = CardFrame(
            left_col,
            title="1. Pilih Citra Cover",
            subtitle="Mendukung format PNG atau JPEG (RGB)",
            bg=BG_CARD_WHITE,
        )
        card_cover.pack(fill="both", expand=True)

        self.preview_cover = ImagePreviewBox(
            card_cover.content,
            max_size=(340, 210),
            placeholder_text="Klik tombol di bawah untuk memilih gambar cover",
            placeholder_icon="🖼️",
        )
        self.preview_cover.pack(fill="x", pady=(0, 12))

        btn_select_cover = ModernButton(
            card_cover.content,
            text="Pilih Gambar Cover...",
            icon="📁",
            bg=BG_CARD,
            fg=COLOR_DARK_BLUE,
            border_color=COLOR_BORDER,
            hover_bg="#E8EDF8",
            command=self._on_select_cover,
        )
        btn_select_cover.pack(fill="x", pady=(0, 14))

        # Kartu informasi kapasitas citra
        cap_box = tk.Frame(card_cover.content, bg=BG_CARD, padx=12, pady=10)
        cap_box.pack(fill="x")

        cap_title = tk.Label(
            cap_box,
            text="INFORMASI KAPASITAS PENYIMPANAN CITRA",
            font=(FONT_FAMILY, 8, "bold"),
            bg=BG_CARD,
            fg=TEXT_MUTED,
            anchor="w",
        )
        cap_title.pack(fill="x")

        self.cap_value_lbl = tk.Label(
            cap_box,
            text="0 Byte Maksimum",
            font=(FONT_FAMILY, 14, "bold"),
            bg=BG_CARD,
            fg=COLOR_DARK_BLUE,
            anchor="w",
        )
        self.cap_value_lbl.pack(fill="x", pady=(2, 2))

        self.cap_desc_lbl = tk.Label(
            cap_box,
            text="Pilih gambar cover untuk mengetahui batas maksimal ukuran payload terenkripsi.",
            font=(FONT_FAMILY, 8),
            bg=BG_CARD,
            fg=TEXT_MUTED,
            anchor="w",
            wraplength=320,
            justify="left",
        )
        self.cap_desc_lbl.pack(fill="x")

        # ====================================================================
        # KOLOM KANAN: INPUT PESAN & KATA SANDI
        # ====================================================================
        right_col = tk.Frame(cols_frame, bg=BG_PAGE)
        right_col.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        card_secret = CardFrame(
            right_col,
            title="2. Masukkan Pesan Rahasia & Kata Sandi",
            subtitle="Pesan dienkripsi AES-256-GCM sebelum disisipkan ke LSB",
            bg=BG_CARD_WHITE,
        )
        card_secret.pack(fill="both", expand=True)

        # Textarea Pesan Rahasia
        msg_title_lbl = tk.Label(
            card_secret.content,
            text="Pesan Teks Rahasia:",
            font=(FONT_FAMILY, 9, "bold"),
            bg=BG_CARD_WHITE,
            fg=TEXT_PRIMARY,
            anchor="w",
        )
        msg_title_lbl.pack(fill="x", pady=(0, 4))

        text_container = tk.Frame(card_secret.content, bg=COLOR_BORDER)
        text_container.pack(fill="both", expand=True, pady=(0, 10))

        self.msg_text = tk.Text(
            text_container,
            font=(FONT_FAMILY, 10),
            bg="#FFFFFF",
            fg=TEXT_PRIMARY,
            relief="flat",
            bd=0,
            height=6,
            wrap="word",
        )
        self.msg_text.pack(fill="both", expand=True, padx=1, pady=1)
        self.msg_text.bind("<KeyRelease>", self._on_message_changed)

        self.char_count_lbl = tk.Label(
            card_secret.content,
            text="Jumlah karakter: 0 | Perkiraan ukuran payload: ~52 byte",
            font=(FONT_FAMILY, 8),
            bg=BG_CARD_WHITE,
            fg=TEXT_MUTED,
            anchor="w",
        )
        self.char_count_lbl.pack(fill="x", pady=(0, 12))

        # Input Kata Sandi
        pwd_lbl = tk.Label(
            card_secret.content,
            text="Kata Sandi AES-GCM:",
            font=(FONT_FAMILY, 9, "bold"),
            bg=BG_CARD_WHITE,
            fg=TEXT_PRIMARY,
            anchor="w",
        )
        pwd_lbl.pack(fill="x", pady=(0, 4))

        pwd_frame = tk.Frame(card_secret.content, bg=COLOR_BORDER)
        pwd_frame.pack(fill="x", pady=(0, 8))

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

        # Input Konfirmasi Kata Sandi
        pwd_confirm_lbl = tk.Label(
            card_secret.content,
            text="Konfirmasi Kata Sandi:",
            font=(FONT_FAMILY, 9, "bold"),
            bg=BG_CARD_WHITE,
            fg=TEXT_PRIMARY,
            anchor="w",
        )
        pwd_confirm_lbl.pack(fill="x", pady=(0, 4))

        pwd_cf_frame = tk.Frame(card_secret.content, bg=COLOR_BORDER)
        pwd_cf_frame.pack(fill="x", pady=(0, 6))

        self.entry_pwd_confirm = tk.Entry(
            pwd_cf_frame,
            font=(FONT_FAMILY, 10),
            bg="#FFFFFF",
            fg=TEXT_PRIMARY,
            relief="flat",
            bd=0,
            show="•",
        )
        self.entry_pwd_confirm.pack(fill="x", padx=8, pady=6)

        # Toggle Tampilkan Password
        self.btn_toggle_pwd = tk.Button(
            card_secret.content,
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
        self.btn_toggle_pwd.pack(fill="x", pady=(0, 14))

        # Tombol Utama: Enkripsi dan Sisipkan
        self.btn_encrypt = ModernButton(
            card_secret.content,
            text="Enkripsi dan Sisipkan ke Gambar",
            icon="🔒",
            bg=COLOR_PRIMARY,
            command=self._on_start_encrypt,
        )
        self.btn_encrypt.pack(fill="x")

        # --------------------------------------------------------------------
        # 3. KARTU HASIL ENKRIPSI & SIMPAN PNG (TERSEMBUNYI SAAT AWAL)
        # --------------------------------------------------------------------
        self.result_card = CardFrame(
            container,
            title="3. Hasil Enkripsi & Steganografi LSB",
            subtitle="Citra stego berhasil diproduksi. Tinjau metrik kualitas dan simpan sebagai PNG.",
            bg=BG_CARD_WHITE,
        )
        # Disembunyikan saat inisialisasi awal

        res_grid = tk.Frame(self.result_card.content, bg=BG_CARD_WHITE)
        res_grid.pack(fill="both", expand=True)
        res_grid.columnconfigure(0, weight=1)
        res_grid.columnconfigure(1, weight=1)

        # Preview Citra Stego
        self.preview_stego = ImagePreviewBox(
            res_grid,
            max_size=(340, 210),
            placeholder_text="Hasil citra stego akan muncul di sini",
            placeholder_icon="🖼️",
        )
        self.preview_stego.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        # Panel Metrik & Tombol Simpan
        metrics_panel = tk.Frame(res_grid, bg=BG_CARD_WHITE)
        metrics_panel.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        # Kartu Ringkasan Metrik
        metrics_box = tk.Frame(metrics_panel, bg=BG_CARD, padx=14, pady=12)
        metrics_box.pack(fill="both", expand=True, pady=(0, 14))

        mb_title = tk.Label(
            metrics_box,
            text="METRIK KUALITAS & PAYLOAD CITRA",
            font=(FONT_FAMILY, 8, "bold"),
            bg=BG_CARD,
            fg=TEXT_MUTED,
            anchor="w",
        )
        mb_title.pack(fill="x")

        self.res_payload_lbl = tk.Label(
            metrics_box,
            text="Ukuran Payload: -",
            font=(FONT_FAMILY, 10, "bold"),
            bg=BG_CARD,
            fg=COLOR_DARK_BLUE,
            anchor="w",
        )
        self.res_payload_lbl.pack(fill="x", pady=(6, 2))

        self.res_mse_lbl = tk.Label(
            metrics_box,
            text="Mean Squared Error (MSE): -",
            font=(FONT_FAMILY, 10),
            bg=BG_CARD,
            fg=TEXT_PRIMARY,
            anchor="w",
        )
        self.res_mse_lbl.pack(fill="x", pady=2)

        self.res_psnr_lbl = tk.Label(
            metrics_box,
            text="Peak Signal-to-Noise Ratio (PSNR): -",
            font=(FONT_FAMILY, 10),
            bg=BG_CARD,
            fg=COLOR_SUCCESS,
            anchor="w",
        )
        self.res_psnr_lbl.pack(fill="x", pady=2)

        self.res_desc_lbl = tk.Label(
            metrics_box,
            text="Perhitungan dihitung pada seluruh kanal RGB citra tipe float64 sesuai rumus notebook.",
            font=(FONT_FAMILY, 8),
            bg=BG_CARD,
            fg=TEXT_MUTED,
            anchor="w",
            wraplength=340,
            justify="left",
        )
        self.res_desc_lbl.pack(fill="x", pady=(6, 0))

        # Tombol Simpan File PNG
        self.btn_save_png = ModernButton(
            metrics_panel,
            text="Simpan Gambar Stego (.PNG)...",
            icon="💾",
            bg=COLOR_SUCCESS,
            command=self._on_save_png,
        )
        self.btn_save_png.pack(fill="x")

    def _on_select_cover(self) -> None:
        """Membuka dialog file untuk memilih citra cover."""
        filetypes = [
            ("Citra (PNG, JPEG)", "*.png;*.jpg;*.jpeg"),
            ("PNG Image", "*.png"),
            ("JPEG Image", "*.jpg;*.jpeg"),
            ("Semua File", "*.*"),
        ]
        path = filedialog.askopenfilename(title="Pilih Gambar Cover", filetypes=filetypes)
        if not path:
            return

        success = self.preview_cover.load_image(path)
        if not success:
            self.banner.show("Gagal memuat file gambar cover. Pastikan file valid.", "danger")
            return

        self.cover_image_path = path
        try:
            self.capacity_bytes = get_image_capacity(path)
            self.cap_value_lbl.config(text=f"{self.capacity_bytes:,} Byte Maksimum")
            file_name = os.path.basename(path)
            self.cap_desc_lbl.config(
                text=f"Cover: {file_name}. Citra dapat menampung hingga {self.capacity_bytes:,} byte payload terenkripsi."
            )
            self.banner.hide()
            self._on_message_changed()
        except Exception as e:
            self.banner.show(f"Gagal memeriksa kapasitas gambar: {str(e)}", "danger")

    def _on_toggle_password(self) -> None:
        """Mengubah visibilitas karakter kata sandi."""
        self.show_password = not self.show_password
        show_char = "" if self.show_password else "•"
        self.entry_pwd.config(show=show_char)
        self.entry_pwd_confirm.config(show=show_char)
        btn_text = "🙈 Sembunyikan Kata Sandi" if self.show_password else "👁️ Tampilkan Kata Sandi"
        self.btn_toggle_pwd.config(text=btn_text)

    def _on_message_changed(self, event=None) -> None:
        """Memperbarui estimasi ukuran payload saat pesan diketik."""
        text = self.msg_text.get("1.0", "end-1c")
        char_count = len(text)
        # Estimasi payload: 52 byte header + panjang byte UTF-8
        estimated_payload_bytes = 52 + len(text.encode("utf-8"))

        if self.cover_image_path and self.capacity_bytes > 0:
            if estimated_payload_bytes > self.capacity_bytes:
                info_text = (
                    f"Karakter: {char_count} | Estimasi Payload: {estimated_payload_bytes} B "
                    f"(MELEBIHI KAPASITAS: {self.capacity_bytes} B!)"
                )
                self.char_count_lbl.config(text=info_text, fg=COLOR_DANGER)
            else:
                sisa = self.capacity_bytes - estimated_payload_bytes
                info_text = (
                    f"Karakter: {char_count} | Estimasi Payload: {estimated_payload_bytes} B "
                    f"| Sisa Kapasitas: {sisa:,} B"
                )
                self.char_count_lbl.config(text=info_text, fg=TEXT_MUTED)
        else:
            self.char_count_lbl.config(
                text=f"Jumlah karakter: {char_count} | Estimasi payload: {estimated_payload_bytes} byte",
                fg=TEXT_MUTED,
            )

    def _on_start_encrypt(self) -> None:
        """Memvalidasi input dan memulai proses enkripsi & penyisipan di background thread."""
        self.banner.hide()

        # Validasi Gambar Cover
        if not self.cover_image_path or not os.path.exists(self.cover_image_path):
            self.banner.show("Gambar cover wajib dipilih terlebih dahulu.", "warning")
            return

        # Validasi Pesan
        message = self.msg_text.get("1.0", "end-1c")
        if not message.strip():
            self.banner.show("Pesan rahasia tidak boleh kosong.", "warning")
            return

        # Validasi Password
        password = self.entry_pwd.get()
        password_confirm = self.entry_pwd_confirm.get()
        if not password:
            self.banner.show("Kata sandi tidak boleh kosong.", "warning")
            return
        if password != password_confirm:
            self.banner.show("Konfirmasi kata sandi tidak cocok. Silakan periksa kembali.", "warning")
            return

        # Nonaktifkan tombol saat proses berlangsung
        self.btn_encrypt.config_state("disabled")
        self.banner.show("Sedang mengenkripsi pesan (PBKDF2 200.000 iterasi) & menyisipkan ke citra LSB...", "info")

        # Jalankan di thread latar belakang agar GUI tidak membeku (unresponsive)
        thread = threading.Thread(
            target=self._run_encryption_worker,
            args=(self.cover_image_path, message, password),
            daemon=True,
        )
        thread.start()

    def _run_encryption_worker(self, cover_path: str, message: str, password: str) -> None:
        """Fungsi pekerja enkripsi di background thread."""
        try:
            # Bersihkan file stego sementara sebelumnya jika ada
            if self.stego_temp_path and os.path.exists(self.stego_temp_path):
                try:
                    os.remove(self.stego_temp_path)
                except Exception:
                    pass

            # 1. Enkripsi pesan
            payload = encrypt_message(message, password)

            # 2. Buat file sementara stego PNG
            temp_fd, temp_stego_path = tempfile.mkstemp(suffix=".png", prefix="securepixel_stego_")
            os.close(temp_fd)

            # 3. Sisipkan payload ke LSB
            embed_summary = embed_lsb(cover_path, payload, temp_stego_path)

            # 4. Hitung MSE dan PSNR
            metrics = calculate_metrics(cover_path, temp_stego_path)

            # Kirim hasil kembali ke thread GUI utama
            self.after(
                0,
                self._on_encryption_success,
                cover_path,
                temp_stego_path,
                len(payload),
                embed_summary["kapasitas_byte"],
                metrics["mse"],
                metrics["psnr"],
            )
        except Exception as e:
            self.after(0, self._on_encryption_error, cover_path, str(e))

    def _on_encryption_success(
        self,
        cover_path: str,
        stego_path: str,
        payload_size: int,
        capacity: int,
        mse: float,
        psnr: float,
    ) -> None:
        """Callback ketika proses enkripsi & penyisipan berhasil."""
        self.btn_encrypt.config_state("normal")
        self.stego_temp_path = stego_path

        # Tampilkan kartu hasil
        self.result_card.pack(fill="x", padx=28, pady=(0, 24))

        # Muat preview citra stego
        self.preview_stego.load_image(stego_path)

        # Update teks metrik
        self.res_payload_lbl.config(
            text=f"Ukuran Payload Terenkripsi: {payload_size:,} Byte (Kapasitas: {capacity:,} Byte)"
        )
        self.res_mse_lbl.config(
            text=f"Mean Squared Error (MSE): {mse:.6f}"
        )
        psnr_text = "Tak terhingga (∞ dB)" if math.isinf(psnr) else f"{psnr:.4f} dB"
        self.res_psnr_lbl.config(
            text=f"Peak Signal-to-Noise Ratio (PSNR): {psnr_text}"
        )

        # Catat ke AppState
        cover_name = os.path.basename(cover_path)
        self.state.record_encryption(cover_name, payload_size, capacity, mse, psnr)

        self.banner.show(
            f"Pesan berhasil dienkripsi dan disisipkan ke citra stego ({payload_size} byte). "
            f"Kualitas citra sangat baik (PSNR: {psnr_text}). Silakan simpan file PNG.",
            "success",
        )

    def _on_encryption_error(self, cover_path: str, error_message: str) -> None:
        """Callback ketika proses enkripsi gagal."""
        self.btn_encrypt.config_state("normal")
        self.banner.show(f"Proses enkripsi dan penyisipan gagal: {error_message}", "danger")
        self.state.record_failure("ENKRIPSI", os.path.basename(cover_path or "cover"), error_message)
        messagebox.showerror("Enkripsi Gagal", f"Terjadi kesalahan saat enkripsi/penyisipan:\n{error_message}")

    def _on_save_png(self) -> None:
        """Menyimpan file stego PNG sementara ke lokasi permanen pilihan pengguna."""
        if not self.stego_temp_path or not os.path.exists(self.stego_temp_path):
            messagebox.showwarning("Belum Ada Hasil", "Belum ada citra stego yang dihasilkan untuk disimpan.")
            return

        default_name = "stego_output.png"
        if self.cover_image_path:
            base, _ = os.path.splitext(os.path.basename(self.cover_image_path))
            default_name = f"stego_{base}.png"

        save_path = filedialog.asksaveasfilename(
            title="Simpan Citra Stego PNG",
            initialfile=default_name,
            defaultextension=".png",
            filetypes=[("PNG Image", "*.png")],
        )
        if not save_path:
            return

        # Jangan menimpa citra sumber asli secara otomatis
        if self.cover_image_path and os.path.abspath(save_path) == os.path.abspath(self.cover_image_path):
            messagebox.showwarning(
                "Peringatan Timpa File",
                "Lokasi simpan tidak boleh menimpa file citra cover asli. Pilih nama file lain.",
            )
            return

        try:
            import shutil
            shutil.copyfile(self.stego_temp_path, save_path)
            self.banner.show(f"Citra stego berhasil disimpan ke: {save_path}", "success")
            messagebox.showinfo(
                "Berhasil Disimpan",
                f"Citra stego berhasil disimpan dalam format PNG:\n{save_path}\n\n"
                "Catatan Keamanan: Jangan mengompresi atau mengubah ukuran file stego tersebut "
                "karena kompresi lossy JPEG dapat merusak bit LSB.",
            )
        except Exception as e:
            messagebox.showerror("Gagal Menyimpan", f"Gagal menyimpan citra stego:\n{str(e)}")
