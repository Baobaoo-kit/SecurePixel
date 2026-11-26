"""Halaman Analisis Citra (Image Quality Analysis) untuk SecurePixel Desktop.

Menyediakan:
1. Pemilihan gambar asli (cover/original) dan gambar stego.
2. Pratinjau kedua gambar secara berdampingan (side-by-side) dengan rasio aspek terjaga.
3. Informasi dimensi resolusi kedua citra.
4. Perhitungan otomatis MSE (Mean Squared Error) dan PSNR (Peak Signal-to-Noise Ratio).
5. Interpretasi komprehensif kualitas steganografi berdasarkan standar metrik citra.
"""

import math
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Optional

from PIL import Image

from core.image_metrics import calculate_metrics
from ui.components import (
    AppState,
    BG_CARD,
    BG_CARD_WHITE,
    BG_PAGE,
    COLOR_BORDER,
    COLOR_DARK_BLUE,
    COLOR_DANGER,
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
)


class AnalysisView(tk.Frame):
    """View untuk membandingkan dan menganalisis citra asli dan citra stego."""

    def __init__(self, parent, state: Optional[AppState] = None, app_state: Optional[AppState] = None, **kwargs):
        super().__init__(parent, bg=BG_PAGE, **kwargs)
        self.state = state or app_state or AppState()
        self.app_state = self.state

        self.original_path: Optional[str] = None
        self.stego_path: Optional[str] = None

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
            text="Analisis Kualitas Citra",
            font=(FONT_FAMILY, 18, "bold"),
            bg=BG_PAGE,
            fg=COLOR_DARK_BLUE,
        )
        title_lbl.pack(anchor="w")

        desc_lbl = tk.Label(
            header_frame,
            text="Bandingkan citra asli dengan citra stego untuk mengukur distorsi visual menggunakan metrik MSE dan PSNR.",
            font=(FONT_FAMILY, 9),
            bg=BG_PAGE,
            fg="#7C8495",
        )
        desc_lbl.pack(anchor="w", pady=(4, 0))

        # Banner Notifikasi
        self.banner = NotificationBanner(content)

        # Kontainer Utama Berdampingan (Side by Side)
        comparison_frame = tk.Frame(content, bg=BG_PAGE)
        comparison_frame.pack(fill="x", padx=28, pady=(0, 16))
        comparison_frame.columnconfigure(0, weight=1)
        comparison_frame.columnconfigure(1, weight=1)

        # ----------------------------------------------------
        # Kolom Kiri: Citra Asli (Original / Cover)
        # ----------------------------------------------------
        card_orig = CardFrame(
            comparison_frame,
            title="1. Citra Asli (Original / Cover)",
            subtitle="Citra masukan sebelum proses penyisipan pesan",
        )
        card_orig.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        self.preview_orig = ImagePreviewBox(
            card_orig.content,
            max_size=(380, 240),
            placeholder_text="Pilih citra asli (PNG/JPG/BMP)",
            placeholder_icon="🖼️",
        )
        self.preview_orig.pack(fill="x", pady=(0, 12))

        btn_select_orig = ModernButton(
            card_orig.content,
            text="Pilih Citra Asli",
            icon="📂",
            command=self._select_original_image,
            bg=COLOR_PRIMARY,
        )
        btn_select_orig.pack(fill="x")

        # ----------------------------------------------------
        # Kolom Kanan: Citra Stego (Stego Image)
        # ----------------------------------------------------
        card_stego = CardFrame(
            comparison_frame,
            title="2. Citra Stego (Hasil Penyisipan)",
            subtitle="Citra berformat PNG yang telah disisipi payload LSB",
        )
        card_stego.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        self.preview_stego = ImagePreviewBox(
            card_stego.content,
            max_size=(380, 240),
            placeholder_text="Pilih citra stego (PNG)",
            placeholder_icon="🔐",
        )
        self.preview_stego.pack(fill="x", pady=(0, 12))

        btn_select_stego = ModernButton(
            card_stego.content,
            text="Pilih Citra Stego",
            icon="📂",
            command=self._select_stego_image,
            bg=COLOR_PRIMARY,
        )
        btn_select_stego.pack(fill="x")

        # ----------------------------------------------------
        # Tombol Aksi Hitung Metrik
        # ----------------------------------------------------
        action_frame = tk.Frame(content, bg=BG_PAGE)
        action_frame.pack(fill="x", padx=28, pady=(0, 16))

        self.btn_calculate = ModernButton(
            action_frame,
            text="Jalankan Analisis Perbandingan",
            icon="⚡",
            command=self._run_analysis,
            bg=COLOR_PRIMARY,
            pady=10,
        )
        self.btn_calculate.pack(side="left", padx=(0, 12))

        btn_reset = ModernButton(
            action_frame,
            text="Reset Pilihan",
            icon="🔄",
            command=self._reset_all,
            bg="#9EA7B8",
            hover_bg="#808B9F",
            pady=10,
        )
        btn_reset.pack(side="left")

        # ----------------------------------------------------
        # Bagian Hasil Analisis
        # ----------------------------------------------------
        self.card_results = CardFrame(
            content,
            title="Hasil Pengukuran Kualitas Citra",
            subtitle="Metrik matematis perbandingan piksel citra asli terhadap citra stego",
        )
        self.card_results.pack(fill="x", padx=28, pady=(0, 16))

        # Grid Metrik: MSE, PSNR, Dimensi, Status
        metrics_grid = tk.Frame(self.card_results.content, bg=BG_CARD_WHITE)
        metrics_grid.pack(fill="x", pady=(0, 14))
        for col_idx in range(4):
            metrics_grid.columnconfigure(col_idx, weight=1)

        # Kotak 1: MSE
        box_mse = tk.Frame(metrics_grid, bg=BG_CARD, highlightthickness=1, highlightbackground=COLOR_BORDER)
        box_mse.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=4)
        tk.Label(box_mse, text="MEAN SQUARED ERROR (MSE)", font=(FONT_FAMILY, 8, "bold"), bg=BG_CARD, fg="#7C8495").pack(anchor="w", padx=12, pady=(10, 2))
        self.lbl_mse_val = tk.Label(box_mse, text="-", font=(FONT_FAMILY, 16, "bold"), bg=BG_CARD, fg=COLOR_DARK_BLUE)
        self.lbl_mse_val.pack(anchor="w", padx=12, pady=(0, 2))
        self.lbl_mse_sub = tk.Label(box_mse, text="Rata-rata kuadrat selisih", font=(FONT_FAMILY, 8), bg=BG_CARD, fg="#7C8495")
        self.lbl_mse_sub.pack(anchor="w", padx=12, pady=(0, 10))

        # Kotak 2: PSNR
        box_psnr = tk.Frame(metrics_grid, bg=BG_CARD, highlightthickness=1, highlightbackground=COLOR_BORDER)
        box_psnr.grid(row=0, column=1, sticky="nsew", padx=4, pady=4)
        tk.Label(box_psnr, text="PSNR (dB)", font=(FONT_FAMILY, 8, "bold"), bg=BG_CARD, fg="#7C8495").pack(anchor="w", padx=12, pady=(10, 2))
        self.lbl_psnr_val = tk.Label(box_psnr, text="-", font=(FONT_FAMILY, 16, "bold"), bg=BG_CARD, fg=COLOR_PRIMARY)
        self.lbl_psnr_val.pack(anchor="w", padx=12, pady=(0, 2))
        self.lbl_psnr_sub = tk.Label(box_psnr, text="Peak Signal-to-Noise Ratio", font=(FONT_FAMILY, 8), bg=BG_CARD, fg="#7C8495")
        self.lbl_psnr_sub.pack(anchor="w", padx=12, pady=(0, 10))

        # Kotak 3: Dimensi
        box_dim = tk.Frame(metrics_grid, bg=BG_CARD, highlightthickness=1, highlightbackground=COLOR_BORDER)
        box_dim.grid(row=0, column=2, sticky="nsew", padx=4, pady=4)
        tk.Label(box_dim, text="RESOLUSI CITRA", font=(FONT_FAMILY, 8, "bold"), bg=BG_CARD, fg="#7C8495").pack(anchor="w", padx=12, pady=(10, 2))
        self.lbl_dim_val = tk.Label(box_dim, text="-", font=(FONT_FAMILY, 15, "bold"), bg=BG_CARD, fg=COLOR_DARK_BLUE)
        self.lbl_dim_val.pack(anchor="w", padx=12, pady=(0, 2))
        self.lbl_dim_sub = tk.Label(box_dim, text="Lebar × Tinggi (RGB 3 kanal)", font=(FONT_FAMILY, 8), bg=BG_CARD, fg="#7C8495")
        self.lbl_dim_sub.pack(anchor="w", padx=12, pady=(0, 10))

        # Kotak 4: Status Kesesuaian
        box_status = tk.Frame(metrics_grid, bg=BG_CARD, highlightthickness=1, highlightbackground=COLOR_BORDER)
        box_status.grid(row=0, column=3, sticky="nsew", padx=(8, 0), pady=4)
        tk.Label(box_status, text="KUALITAS KETAMPAKAN", font=(FONT_FAMILY, 8, "bold"), bg=BG_CARD, fg="#7C8495").pack(anchor="w", padx=12, pady=(10, 2))
        self.lbl_status_val = tk.Label(box_status, text="-", font=(FONT_FAMILY, 15, "bold"), bg=BG_CARD, fg=COLOR_SUCCESS)
        self.lbl_status_val.pack(anchor="w", padx=12, pady=(0, 2))
        self.lbl_status_sub = tk.Label(box_status, text="Berdasarkan standar PSNR", font=(FONT_FAMILY, 8), bg=BG_CARD, fg="#7C8495")
        self.lbl_status_sub.pack(anchor="w", padx=12, pady=(0, 10))

        # Interpretasi Naratif
        interp_box = tk.Frame(self.card_results.content, bg="#F7F9FD", highlightthickness=1, highlightbackground=COLOR_BORDER)
        interp_box.pack(fill="x", pady=(4, 0))

        tk.Label(
            interp_box,
            text="💡 Interpretasi Ilmiah:",
            font=(FONT_FAMILY, 10, "bold"),
            bg="#F7F9FD",
            fg=COLOR_DARK_BLUE,
        ).pack(anchor="w", padx=14, pady=(10, 4))

        self.lbl_interpretation = tk.Label(
            interp_box,
            text="Silakan pilih kedua citra dan klik 'Jalankan Analisis Perbandingan' untuk melihat interpretasi kualitas steganografi.",
            font=(FONT_FAMILY, 9),
            bg="#F7F9FD",
            fg="#4A5568",
            wraplength=880,
            justify="left",
        )
        self.lbl_interpretation.pack(anchor="w", padx=14, pady=(0, 12))

        # ----------------------------------------------------
        # Standar Acuan Kualitas Citra (Panduan Referensi)
        # ----------------------------------------------------
        card_ref = CardFrame(
            content,
            title="Standar Acuan Ambang Batas PSNR (Peak Signal-to-Noise Ratio)",
            subtitle="Pedoman interpretasi degradasi visual menurut literatur steganografi & pengolahan citra",
        )
        card_ref.pack(fill="x", padx=28, pady=(0, 24))

        standards = [
            ("PSNR = ∞ dB (MSE = 0.0)", "Citra identik 100%, tidak ada satupun bit piksel yang berubah."),
            ("PSNR ≥ 50.0 dB", "Sangat Tinggi (Excellent) — Perubahan bit LSB sama sekali tidak dapat dideteksi mata telanjang manusia (imperceptible). Kualitas steganografi ideal."),
            ("40.0 dB ≤ PSNR < 50.0 dB", "Bagus (Good) — Distorsi piksel amat minimal dan sangat sulit dibedakan dari citra asli."),
            ("30.0 dB ≤ PSNR < 40.0 dB", "Sedang (Moderate) — Mulai terdapat degradasi noise halus pada area citra dengan warna seragam."),
            ("PSNR < 30.0 dB", "Rendah (Poor) — Terjadi distorsi visual nyata yang terlihat oleh mata telanjang."),
        ]

        for idx, (crit, desc) in enumerate(standards):
            row_frame = tk.Frame(card_ref.content, bg=BG_CARD_WHITE)
            row_frame.pack(fill="x", pady=2)

            bullet_lbl = tk.Label(row_frame, text="•", font=(FONT_FAMILY, 11, "bold"), bg=BG_CARD_WHITE, fg=COLOR_PRIMARY)
            bullet_lbl.pack(side="left", padx=(0, 6))

            crit_lbl = tk.Label(row_frame, text=crit, font=(FONT_FAMILY, 9, "bold"), bg=BG_CARD_WHITE, fg=COLOR_DARK_BLUE, width=28, anchor="w")
            crit_lbl.pack(side="left")

            desc_lbl_item = tk.Label(row_frame, text=desc, font=(FONT_FAMILY, 9), bg=BG_CARD_WHITE, fg="#525B6C", anchor="w")
            desc_lbl_item.pack(side="left", fill="x", expand=True)

    def _select_original_image(self) -> None:
        """Membuka dialog pemilihan citra asli."""
        file_path = filedialog.askopenfilename(
            title="Pilih Citra Asli (Cover Image)",
            filetypes=[
                ("File Citra", "*.png *.jpg *.jpeg *.bmp"),
                ("PNG Image", "*.png"),
                ("JPEG Image", "*.jpg *.jpeg"),
                ("Semua File", "*.*"),
            ],
        )
        if not file_path:
            return

        if self.preview_orig.load_image(file_path):
            self.original_path = file_path
            self.banner.hide()
        else:
            messagebox.showerror("Error", "Gagal memuat citra asli. Format tidak didukung atau file rusak.")

    def _select_stego_image(self) -> None:
        """Membuka dialog pemilihan citra stego."""
        file_path = filedialog.askopenfilename(
            title="Pilih Citra Stego (Stego Image)",
            filetypes=[
                ("File Citra", "*.png *.jpg *.jpeg *.bmp"),
                ("PNG Image", "*.png"),
                ("Semua File", "*.*"),
            ],
        )
        if not file_path:
            return

        if self.preview_stego.load_image(file_path):
            self.stego_path = file_path
            self.banner.hide()
        else:
            messagebox.showerror("Error", "Gagal memuat citra stego. Format tidak didukung atau file rusak.")

    def _run_analysis(self) -> None:
        """Menghitung metrik perbandingan dan menampilkan interpretasi ilmiah."""
        if not self.original_path:
            self.banner.show_error("Silakan pilih Citra Asli terlebih dahulu.")
            return

        if not self.stego_path:
            self.banner.show_error("Silakan pilih Citra Stego terlebih dahulu.")
            return

        try:
            results = calculate_metrics(self.original_path, self.stego_path)
            mse = float(results["mse"])
            psnr = float(results["psnr"])
            dim = results["dimensions"]  # (width, height)

            # Update Label MSE
            self.lbl_mse_val.config(text=f"{mse:.5f}")

            # Update Label PSNR & Status
            if math.isinf(psnr):
                self.lbl_psnr_val.config(text="∞ dB (Identik)")
                self.lbl_status_val.config(text="Identik 100%", fg=COLOR_SUCCESS)
                interp_text = (
                    "Nilai MSE bernilai 0.00000 dan PSNR tak terhingga (∞ dB). Kedua citra adalah persis identik "
                    "pada tingkat byte piksel. Hal ini membuktikan tidak ada data yang disisipkan atau citra yang "
                    "dipilih adalah file yang sama persis."
                )
            else:
                self.lbl_psnr_val.config(text=f"{psnr:.2f} dB")

                if psnr >= 50.0:
                    status_text = "Sangat Baik (Imperceptible)"
                    status_color = COLOR_SUCCESS
                    interp_text = (
                        f"Nilai PSNR = {psnr:.2f} dB (> 50 dB) dan MSE = {mse:.5f}. "
                        "Artinya tingkat distorsi akibat penyisipan bit LSB sangat rendah sehingga tidak "
                        "dapat dideteksi oleh mata manusia. Steganografi LSB memenuhi standar keamanan visual tinggi."
                    )
                elif psnr >= 40.0:
                    status_text = "Baik (High Quality)"
                    status_color = COLOR_SUCCESS
                    interp_text = (
                        f"Nilai PSNR = {psnr:.2f} dB (antara 40 - 50 dB) dan MSE = {mse:.5f}. "
                        "Kualitas citra stego dinilai tinggi dengan perubahan visual yang sangat samar. "
                        "Hanya dapat dideteksi melalui analisis statistik piksel tingkat lanjut."
                    )
                elif psnr >= 30.0:
                    status_text = "Cukup (Acceptable)"
                    status_color = COLOR_WARNING
                    interp_text = (
                        f"Nilai PSNR = {psnr:.2f} dB (antara 30 - 40 dB) dan MSE = {mse:.5f}. "
                        "Terdapat sedikit noise visual pada area dengan gradien halus atau warna datar. "
                        "Disarankan menyisipkan payload yang lebih kecil atau menggunakan citra bertekstur tinggi."
                    )
                else:
                    status_text = "Rendah (Degraded)"
                    status_color = COLOR_DANGER
                    interp_text = (
                        f"Nilai PSNR = {psnr:.2f} dB (< 30 dB) dan MSE = {mse:.5f}. "
                        "Terjadi distorsi visual yang signifikan dan kemungkinan dapat teramati secara visual. "
                        "Kapasitas muatan mungkin terlalu padat untuk dimensi citra cover ini."
                    )

                self.lbl_status_val.config(text=status_text, fg=status_color)

            # Update Dimensi
            self.lbl_dim_val.config(text=f"{dim[0]} × {dim[1]} px")

            # Update Interpretasi
            self.lbl_interpretation.config(text=interp_text)

            # Catat aktivitas ke AppState
            self.app_state.record_analysis(self.original_path, self.stego_path, mse, psnr)
            self.banner.show_success("Analisis perbandingan citra berhasil diselesaikan.")

        except ValueError as e:
            self.lbl_mse_val.config(text="-")
            self.lbl_psnr_val.config(text="-")
            self.lbl_dim_val.config(text="-")
            self.lbl_status_val.config(text="Gagal", fg=COLOR_DANGER)
            self.lbl_interpretation.config(text=f"Analisis ditolak: {e}")
            self.banner.show_error(f"Gagal melakukan analisis: {e}")
        except Exception as e:
            self.lbl_mse_val.config(text="-")
            self.lbl_psnr_val.config(text="-")
            self.lbl_dim_val.config(text="-")
            self.lbl_status_val.config(text="Error", fg=COLOR_DANGER)
            self.lbl_interpretation.config(text=f"Kesalahan sistem: {e}")
            self.banner.show_error(f"Terjadi kesalahan tidak terduga: {e}")

    def _reset_all(self) -> None:
        """Mereset seluruh input dan hasil analisis."""
        self.original_path = None
        self.stego_path = None
        self.preview_orig.clear()
        self.preview_stego.clear()
        self.lbl_mse_val.config(text="-")
        self.lbl_psnr_val.config(text="-")
        self.lbl_dim_val.config(text="-")
        self.lbl_status_val.config(text="-", fg=COLOR_SUCCESS)
        self.lbl_interpretation.config(
            text="Silakan pilih kedua citra dan klik 'Jalankan Analisis Perbandingan' untuk melihat interpretasi kualitas steganografi."
        )
        self.banner.hide()
