"""Halaman Perhitungan Manual & Simulasi Interaktif untuk SecurePixel Desktop.

Menyediakan modul pembelajaran dan simulasi interaktif matematis:
1. Simulasi Penyisipan & Perubahan Bit LSB (Least Significant Bit).
2. Simulasi Perhitungan Manual MSE (Mean Squared Error).
3. Simulasi Perhitungan Manual PSNR (Peak Signal-to-Noise Ratio).
4. Simulasi Kriptografi AES-256-GCM dan Derivasi Kunci PBKDF2.

Setiap modul dilengkapi penjelasan teori, rumus matematis, kontrol input mandiri,
tombol aksi (Hitung, Reset, Gunakan Contoh), serta visualisasi langkah demi langkah
berdasarkan data nyata yang dimasukkan pengguna.
"""

import hashlib
import math
import re
import tkinter as tk
from typing import List, Optional
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes

from ui.components import (
    AppState,
    BG_CARD,
    BG_CARD_WHITE,
    BG_PAGE,
    COLOR_BORDER,
    COLOR_DANGER,
    COLOR_DARK_BLUE,
    COLOR_INFO,
    COLOR_PRIMARY,
    COLOR_PRIMARY_HOVER,
    COLOR_SUCCESS,
    FONT_FAMILY,
    CardFrame,
    ModernButton,
    ScrollableFrame,
    TEXT_MUTED,
    TEXT_PRIMARY,
)


class ManualView(tk.Frame):
    """View penjelasan matematis dan modul simulasi interaktif algoritma."""

    def __init__(self, parent, state: Optional[AppState] = None, app_state: Optional[AppState] = None, **kwargs):
        super().__init__(parent, bg=BG_PAGE, **kwargs)
        self.state = state or app_state or AppState()
        self.app_state = self.state

        self._build_ui()

    def _build_ui(self) -> None:
        scrollable = ScrollableFrame(self)
        scrollable.pack(fill="both", expand=True)
        content = scrollable.scrollable_content

        # --------------------------------------------------------------------
        # HEADER HALAMAN
        # --------------------------------------------------------------------
        header_frame = tk.Frame(content, bg=BG_PAGE)
        header_frame.pack(fill="x", padx=28, pady=(22, 14))

        title_lbl = tk.Label(
            header_frame,
            text="Simulasi & Perhitungan Manual Algoritma",
            font=(FONT_FAMILY, 18, "bold"),
            bg=BG_PAGE,
            fg=COLOR_DARK_BLUE,
        )
        title_lbl.pack(anchor="w")

        desc_lbl = tk.Label(
            header_frame,
            text="Modul pembelajaran dan simulasi interaktif matematis. Anda dapat memasukkan nilai mandiri, menjalankan eksperimen bitwise, metrik citra (MSE/PSNR), serta tahapan kriptografi AES-256-GCM & PBKDF2.",
            font=(FONT_FAMILY, 9),
            bg=BG_PAGE,
            fg=TEXT_MUTED,
            wraplength=950,
            justify="left",
        )
        desc_lbl.pack(anchor="w", pady=(3, 0))

        # ====================================================================
        # MODUL 1: SIMULASI LSB INTERAKTIF
        # ====================================================================
        card_lsb = CardFrame(
            content,
            title="1. Simulasi Interaktif & Proses Perubahan Bit LSB (Least Significant Bit)",
            subtitle="Prinsip substitusi bit ke-0 pada kanal warna piksel citra digital",
        )
        card_lsb.pack(fill="x", padx=28, pady=(0, 16))
        self._build_lsb_section(card_lsb.content)

        # ====================================================================
        # MODUL 2: SIMULASI MSE INTERAKTIF
        # ====================================================================
        card_mse = CardFrame(
            content,
            title="2. Simulasi Interaktif & Perhitungan Manual MSE (Mean Squared Error)",
            subtitle="Menghitung rata-rata kuadrat selisih intensitas piksel asli terhadap stego",
        )
        card_mse.pack(fill="x", padx=28, pady=(0, 16))
        self._build_mse_section(card_mse.content)

        # ====================================================================
        # MODUL 3: SIMULASI PSNR INTERAKTIF
        # ====================================================================
        card_psnr = CardFrame(
            content,
            title="3. Simulasi Interaktif & Perhitungan Manual PSNR (Peak Signal-to-Noise Ratio)",
            subtitle="Kalkulasi rasio sinyal terhadap derau dalam satuan desibel (dB)",
        )
        card_psnr.pack(fill="x", padx=28, pady=(0, 16))
        self._build_psnr_section(card_psnr.content)

        # ====================================================================
        # MODUL 4: SIMULASI AES-256-GCM & PBKDF2 INTERAKTIF
        # ====================================================================
        card_aes = CardFrame(
            content,
            title="4. Simulasi Interaktif Kriptografi AES-256-GCM & Derivasi Kunci PBKDF2",
            subtitle="Eksperimen pembentukan payload autentikasi, enkripsi cipher, dan verifikasi tag",
        )
        card_aes.pack(fill="x", padx=28, pady=(0, 24))
        self._build_aes_section(card_aes.content)

    # ========================================================================
    # 1. MODUL LSB INTERAKTIF
    # ========================================================================
    def _build_lsb_section(self, parent: tk.Frame) -> None:
        """Membangun modul teori dan simulasi interaktif LSB."""
        # Penjelasan Teori & Rumus
        self._create_formula_box(
            parent,
            "Rumus Operasi Bitwise LSB:",
            "Piksel_Stego = (Piksel_Asli & 0xFE) | Bit_Pesan\n"
            "di mana 0xFE = 254 (11111110 dalam biner). Operasi bitwise AND menolkan bit ke-0,\n"
            "kemudian operasi bitwise OR memasukkan bit rahasia (0 atau 1) ke posisi tersebut."
        )

        # Area Kontrol Input
        ctrl_frame = tk.LabelFrame(
            parent,
            text=" Panel Simulasi Mandiri ",
            font=(FONT_FAMILY, 9, "bold"),
            bg=BG_CARD_WHITE,
            fg=COLOR_DARK_BLUE,
            padx=14,
            pady=12,
            relief="solid",
            bd=1,
        )
        ctrl_frame.pack(fill="x", pady=(4, 10))

        input_row = tk.Frame(ctrl_frame, bg=BG_CARD_WHITE)
        input_row.pack(fill="x")

        # Input Nilai Piksel Asli
        tk.Label(input_row, text="Nilai Piksel Asli (0–255):", font=(FONT_FAMILY, 9), bg=BG_CARD_WHITE, fg=TEXT_PRIMARY).pack(side="left")
        self.entry_lsb_pixel = tk.Spinbox(input_row, from_=0, to=255, width=6, font=(FONT_FAMILY, 10, "bold"), justify="center")
        self.entry_lsb_pixel.pack(side="left", padx=(8, 20))
        self.entry_lsb_pixel.delete(0, "end")
        self.entry_lsb_pixel.insert(0, "180")

        # Input Bit Pesan
        tk.Label(input_row, text="Bit Pesan Rahasia:", font=(FONT_FAMILY, 9), bg=BG_CARD_WHITE, fg=TEXT_PRIMARY).pack(side="left")
        self.var_lsb_bit = tk.IntVar(value=1)
        rb0 = tk.Radiobutton(input_row, text="Bit 0", variable=self.var_lsb_bit, value=0, bg=BG_CARD_WHITE, font=(FONT_FAMILY, 9), command=self._calculate_lsb)
        rb0.pack(side="left", padx=(6, 4))
        rb1 = tk.Radiobutton(input_row, text="Bit 1", variable=self.var_lsb_bit, value=1, bg=BG_CARD_WHITE, font=(FONT_FAMILY, 9), command=self._calculate_lsb)
        rb1.pack(side="left", padx=(0, 20))

        # Tombol Aksi
        btn_calc = ModernButton(input_row, text="Hitung LSB", icon="⚡", padx=12, pady=5, command=self._calculate_lsb)
        btn_calc.pack(side="left", padx=(0, 6))

        btn_sample = ModernButton(input_row, text="Gunakan Contoh", bg=BG_CARD, fg=COLOR_DARK_BLUE, border_color=COLOR_BORDER, hover_bg="#E8EDF8", padx=12, pady=5, command=self._sample_lsb)
        btn_sample.pack(side="left", padx=(0, 6))

        btn_reset = ModernButton(input_row, text="Reset", bg=BG_CARD, fg=COLOR_DARK_BLUE, border_color=COLOR_BORDER, hover_bg="#E8EDF8", padx=12, pady=5, command=self._reset_lsb)
        btn_reset.pack(side="left")

        # Live update on typing in Spinbox
        self.entry_lsb_pixel.bind("<KeyRelease>", lambda e: self._calculate_lsb())

        # Area Hasil Tabel Visualisasi
        self.table_lsb_container = tk.Frame(parent, bg=BG_CARD_WHITE)
        self.table_lsb_container.pack(fill="x", pady=(4, 8))

        # Banner Kesimpulan
        self.lsb_result_banner = tk.Frame(parent, bg="#EAF7F1", highlightthickness=1, highlightbackground=COLOR_SUCCESS)
        self.lsb_result_banner.pack(fill="x", pady=(4, 0))
        self.lbl_lsb_result = tk.Label(
            self.lsb_result_banner,
            text="",
            font=(FONT_FAMILY, 9, "bold"),
            bg="#EAF7F1",
            fg="#15803D",
            padx=12,
            pady=8,
            anchor="w",
        )
        self.lbl_lsb_result.pack(fill="x")

        # Catatan Header 4 Byte
        note_box = tk.Frame(parent, bg="#EEF2F6", highlightthickness=1, highlightbackground=COLOR_BORDER)
        note_box.pack(fill="x", pady=(10, 0))
        note_text = (
            "📌 Struktur Header Panjang (32 Bit / 4 Byte Big-Endian):\n"
            "Sebelum payload aktual disisipkan, 32 bit pertama citra dialokasikan untuk menyimpan panjang total payload (N byte).\n"
            "Contoh: Jika panjang payload = 120 byte, maka 32 bit pertama = 00000000 00000000 00000000 01111000."
        )
        tk.Label(note_box, text=note_text, font=(FONT_FAMILY, 8), bg="#EEF2F6", fg="#2D3748", justify="left").pack(anchor="w", padx=12, pady=8)

        # Jalankan perhitungan awal
        self._calculate_lsb()

    def _sample_lsb(self) -> None:
        """Mengisi nilai contoh pada modul LSB."""
        self.entry_lsb_pixel.delete(0, "end")
        self.entry_lsb_pixel.insert(0, "180")
        self.var_lsb_bit.set(1)
        self._calculate_lsb()

    def _reset_lsb(self) -> None:
        """Mereset nilai input modul LSB."""
        self.entry_lsb_pixel.delete(0, "end")
        self.entry_lsb_pixel.insert(0, "0")
        self.var_lsb_bit.set(0)
        self._calculate_lsb()

    def _calculate_lsb(self) -> None:
        """Menghitung dan memvisualisasikan operasi LSB secara interaktif."""
        val_str = self.entry_lsb_pixel.get().strip()
        try:
            p_val = int(val_str)
            if not (0 <= p_val <= 255):
                raise ValueError("Di luar rentang 0–255")
        except Exception:
            self._render_lsb_error("Nilai piksel asli harus berupa bilangan bulat antara 0 dan 255.")
            return

        b_val = 1 if self.var_lsb_bit.get() == 1 else 0

        # Perhitungan matematis
        masked = p_val & 254
        stego = masked | b_val
        diff = stego - p_val
        abs_diff = abs(diff)

        # Format biner 8-bit berjarak dengan penanda LSB
        def bin8(n: int, mark_lsb: bool = True) -> str:
            b = format(n, "08b")
            bits = list(b)
            if mark_lsb:
                return f"{' '.join(bits[:-1])} [{bits[-1]}]"
            return " ".join(bits)

        rows = [
            ("Piksel Asli (Cover)", str(p_val), bin8(p_val), f"Bit LSB awal = {p_val & 1}"),
            ("Bit Pesan Disisipkan", str(b_val), f"0 0 0 0 0 0 0 [{b_val}]", "Bit rahasia masukan"),
            ("Masking Bitwise (& 0xFE)", f"{p_val} & 254 = {masked}", bin8(masked), "Bit LSB dinolkan"),
            ("Substitusi LSB (| bit)", f"{masked} | {b_val} = {stego}", bin8(stego), "Bit pesan disematkan ke LSB"),
            ("Hasil Piksel Stego", str(stego), bin8(stego), f"Selisih |{p_val} - {stego}| = {abs_diff}"),
        ]

        # Buat ulang tabel
        for child in self.table_lsb_container.winfo_children():
            child.destroy()

        headers = ["Tahap Operasi", "Representasi Desimal", "Representasi Biner (8 Bit)", "Keterangan"]
        col_widths = [18, 20, 24, 38]

        header_row = tk.Frame(self.table_lsb_container, bg=COLOR_PRIMARY)
        header_row.pack(fill="x")
        for h, w in zip(headers, col_widths):
            tk.Label(header_row, text=h, font=(FONT_FAMILY, 9, "bold"), bg=COLOR_PRIMARY, fg="#FFFFFF", width=w, anchor="w", padx=8, pady=6).pack(side="left")

        for idx, row in enumerate(rows):
            bg_col = "#F9FAFC" if idx % 2 == 0 else "#FFFFFF"
            r_frame = tk.Frame(self.table_lsb_container, bg=bg_col)
            r_frame.pack(fill="x")
            for val, w in zip(row, col_widths):
                is_result = (idx == 4)
                fg_col = COLOR_SUCCESS if (is_result and "[" in val) else (COLOR_DARK_BLUE if is_result else "#374151")
                font_weight = "bold" if is_result else "normal"
                tk.Label(r_frame, text=val, font=(FONT_FAMILY, 9, font_weight), bg=bg_col, fg=fg_col, width=w, anchor="w", padx=8, pady=5).pack(side="left")

        # Update banner
        if diff == 0:
            msg = f"✔ Hasil Simulasi: Piksel Stego = {stego}. Bit LSB asli sudah sesuai (Selisih = 0, tidak ada perubahan nilai)."
            banner_bg = "#EAF7F1"
            banner_fg = "#15803D"
        else:
            direction = f"{diff:+d}"
            msg = f"✔ Hasil Simulasi: Piksel Stego = {stego}. Nilai piksel berubah sebesar {direction} (Selisih absolut: {abs_diff}). Sangat imperceptible."
            banner_bg = "#EAF7F1"
            banner_fg = "#15803D"

        self.lsb_result_banner.config(bg=banner_bg, highlightbackground=banner_fg)
        self.lbl_lsb_result.config(text=msg, bg=banner_bg, fg=banner_fg)

    def _render_lsb_error(self, err_msg: str) -> None:
        """Menampilkan pesan error validasi input LSB."""
        self.lsb_result_banner.config(bg="#FDF2F2", highlightbackground=COLOR_DANGER)
        self.lbl_lsb_result.config(text=f"✖ Error Validasi: {err_msg}", bg="#FDF2F2", fg=COLOR_DANGER)

    # ========================================================================
    # 2. MODUL MSE INTERAKTIF
    # ========================================================================
    def _build_mse_section(self, parent: tk.Frame) -> None:
        """Membangun modul simulasi dan perhitungan manual MSE."""
        # Rumus
        self._create_formula_box(
            parent,
            "Rumus Matematis MSE (Mean Squared Error):",
            "MSE = (1 / N) × ∑_{i=1}^{N} ( I_i - K_i )²\n"
            "di mana I = Deret piksel citra asli, K = Deret piksel citra stego, N = Total sampel piksel."
        )

        # Panel Input
        ctrl_frame = tk.LabelFrame(
            parent,
            text=" Panel Simulasi Matriks Piksel ",
            font=(FONT_FAMILY, 9, "bold"),
            bg=BG_CARD_WHITE,
            fg=COLOR_DARK_BLUE,
            padx=14,
            pady=12,
            relief="solid",
            bd=1,
        )
        ctrl_frame.pack(fill="x", pady=(4, 10))

        # Baris Input 1: Citra Asli
        row1 = tk.Frame(ctrl_frame, bg=BG_CARD_WHITE)
        row1.pack(fill="x", pady=(0, 8))
        tk.Label(row1, text="Piksel Citra Asli (I):", font=(FONT_FAMILY, 9, "bold"), bg=BG_CARD_WHITE, fg=TEXT_PRIMARY, width=22, anchor="w").pack(side="left")
        self.entry_mse_orig = tk.Entry(row1, font=(FONT_FAMILY, 9), width=50)
        self.entry_mse_orig.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.entry_mse_orig.insert(0, "100, 102, 104, 106")

        # Baris Input 2: Citra Stego
        row2 = tk.Frame(ctrl_frame, bg=BG_CARD_WHITE)
        row2.pack(fill="x", pady=(0, 8))
        tk.Label(row2, text="Piksel Citra Stego (K):", font=(FONT_FAMILY, 9, "bold"), bg=BG_CARD_WHITE, fg=TEXT_PRIMARY, width=22, anchor="w").pack(side="left")
        self.entry_mse_stego = tk.Entry(row2, font=(FONT_FAMILY, 9), width=50)
        self.entry_mse_stego.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.entry_mse_stego.insert(0, "101, 102, 103, 106")

        hint_lbl = tk.Label(
            ctrl_frame,
            text="* Format: Masukkan deret angka piksel (0–255) dipisahkan koma atau spasi. Jumlah elemen I dan K harus sama.",
            font=(FONT_FAMILY, 8),
            bg=BG_CARD_WHITE,
            fg=TEXT_MUTED,
            anchor="w",
        )
        hint_lbl.pack(fill="x", pady=(0, 8))

        # Tombol Aksi
        btn_row = tk.Frame(ctrl_frame, bg=BG_CARD_WHITE)
        btn_row.pack(fill="x")

        btn_calc = ModernButton(btn_row, text="Hitung MSE", icon="📊", padx=12, pady=5, command=self._calculate_mse)
        btn_calc.pack(side="left", padx=(0, 6))

        btn_sample = ModernButton(btn_row, text="Gunakan Contoh", bg=BG_CARD, fg=COLOR_DARK_BLUE, border_color=COLOR_BORDER, hover_bg="#E8EDF8", padx=12, pady=5, command=self._sample_mse)
        btn_sample.pack(side="left", padx=(0, 6))

        btn_send_psnr = ModernButton(btn_row, text="➔ Kirim ke Simulasi PSNR", bg=BG_CARD, fg=COLOR_PRIMARY, border_color=COLOR_BORDER, hover_bg="#E8EDF8", padx=12, pady=5, command=self._send_mse_to_psnr)
        btn_send_psnr.pack(side="left", padx=(0, 6))

        btn_reset = ModernButton(btn_row, text="Reset", bg=BG_CARD, fg=COLOR_DARK_BLUE, border_color=COLOR_BORDER, hover_bg="#E8EDF8", padx=12, pady=5, command=self._reset_mse)
        btn_reset.pack(side="left")

        # Area Langkah Perhitungan
        self.mse_steps_box = tk.Frame(parent, bg=BG_CARD_WHITE)
        self.mse_steps_box.pack(fill="x", pady=(4, 8))

        # Banner Hasil MSE
        self.mse_result_banner = tk.Frame(parent, bg="#EAF7F1", highlightthickness=1, highlightbackground=COLOR_SUCCESS)
        self.mse_result_banner.pack(fill="x", pady=(4, 0))
        self.lbl_mse_result = tk.Label(
            self.mse_result_banner,
            text="",
            font=(FONT_FAMILY, 9, "bold"),
            bg="#EAF7F1",
            fg="#15803D",
            padx=12,
            pady=8,
            anchor="w",
        )
        self.lbl_mse_result.pack(fill="x")

        self.last_calculated_mse: Optional[float] = 0.50000

        # Jalankan kalkulasi awal
        self._calculate_mse()

    def _parse_pixel_string(self, text: str) -> List[float]:
        """Mengurai string angka dipisahkan spasi/koma menjadi list float."""
        tokens = [t.strip() for t in re.split(r"[\s,;]+", text.strip()) if t.strip()]
        if not tokens:
            raise ValueError("Input piksel tidak boleh kosong.")
        values = []
        for tok in tokens:
            try:
                v = float(tok)
                if not (0.0 <= v <= 255.0):
                    raise ValueError(f"Nilai piksel '{tok}' di luar rentang valid 0–255.")
                values.append(v)
            except ValueError as e:
                raise ValueError(f"Nilai tidak valid '{tok}': harus berupa angka 0–255.") from e
        return values

    def _sample_mse(self) -> None:
        """Mengisi contoh nilai MSE."""
        self.entry_mse_orig.delete(0, "end")
        self.entry_mse_orig.insert(0, "100, 102, 104, 106")
        self.entry_mse_stego.delete(0, "end")
        self.entry_mse_stego.insert(0, "101, 102, 103, 106")
        self._calculate_mse()

    def _reset_mse(self) -> None:
        """Mereset input MSE."""
        self.entry_mse_orig.delete(0, "end")
        self.entry_mse_orig.insert(0, "0, 0, 0, 0")
        self.entry_mse_stego.delete(0, "end")
        self.entry_mse_stego.insert(0, "0, 0, 0, 0")
        self._calculate_mse()

    def _send_mse_to_psnr(self) -> None:
        """Meneruskan hasil MSE terakhir ke input simulasi PSNR."""
        if self.last_calculated_mse is not None:
            self.entry_psnr_mse.delete(0, "end")
            self.entry_psnr_mse.insert(0, f"{self.last_calculated_mse:.5f}")
            self._calculate_psnr()

    def _calculate_mse(self) -> None:
        """Menghitung MSE dari data input pengguna dan merender langkah-langkahnya."""
        for child in self.mse_steps_box.winfo_children():
            child.destroy()

        try:
            arr_orig = self._parse_pixel_string(self.entry_mse_orig.get())
            arr_stego = self._parse_pixel_string(self.entry_mse_stego.get())
        except ValueError as err:
            self._render_mse_error(str(err))
            return

        if len(arr_orig) != len(arr_stego):
            self._render_mse_error(f"Jumlah elemen citra asli ({len(arr_orig)}) dan citra stego ({len(arr_stego)}) tidak sama!")
            return

        n = len(arr_orig)
        diffs = [orig - stego for orig, stego in zip(arr_orig, arr_stego)]
        squared_diffs = [d ** 2 for d in diffs]
        sum_sq = sum(squared_diffs)
        mse_val = sum_sq / n
        self.last_calculated_mse = mse_val

        # Susun teks langkah perhitungan
        def fmt_list(lst: List[float], max_items: int = 8) -> str:
            if len(lst) <= max_items:
                return "[" + ", ".join(f"{x:g}" for x in lst) + "]"
            sub = [f"{x:g}" for x in lst[:max_items]]
            return "[" + ", ".join(sub) + f", ... (+{len(lst) - max_items} elemen)]"

        calc_text = (
            f"Langkah 1: Parsing Data Masukan\n"
            f"   • Total Sampel Piksel (N) = {n}\n"
            f"   • Citra Asli (I)  = {fmt_list(arr_orig)}\n"
            f"   • Citra Stego (K) = {fmt_list(arr_stego)}\n\n"
            f"Langkah 2: Hitung Selisih Tiap Piksel (I - K)\n"
            f"   Δ  = {fmt_list(diffs)}\n\n"
            f"Langkah 3: Kuadratkan Masing-Masing Selisih (I - K)²\n"
            f"   Δ² = {fmt_list(squared_diffs)}\n\n"
            f"Langkah 4: Hitung Jumlah Total Kuadrat Selisih (∑ Δ²)\n"
            f"   ∑  = {' + '.join(f'{x:g}' for x in squared_diffs[:6])}"
            f"{' + ...' if len(squared_diffs) > 6 else ''} = {sum_sq:g}\n\n"
            f"Langkah 5: Bagi dengan Total Sampel N\n"
            f"   MSE = {sum_sq:g} / {n} = {mse_val:.5f}"
        )

        calc_lbl = tk.Label(
            self.mse_steps_box,
            text=calc_text,
            font=("Consolas", 9),
            bg="#F1F5F9",
            fg="#0F172A",
            justify="left",
            padx=12,
            pady=10,
        )
        calc_lbl.pack(fill="x", pady=4)

        msg = f"✔ Hasil Simulasi: MSE = {mse_val:.5f} (Semakin mendekati 0, semakin identik citra stego dengan citra asli)"
        self.mse_result_banner.config(bg="#EAF7F1", highlightbackground=COLOR_SUCCESS)
        self.lbl_mse_result.config(text=msg, bg="#EAF7F1", fg="#15803D")

    def _render_mse_error(self, err_msg: str) -> None:
        """Menampilkan error validasi MSE."""
        for child in self.mse_steps_box.winfo_children():
            child.destroy()
        self.last_calculated_mse = None
        self.mse_result_banner.config(bg="#FDF2F2", highlightbackground=COLOR_DANGER)
        self.lbl_mse_result.config(text=f"✖ Error Validasi: {err_msg}", bg="#FDF2F2", fg=COLOR_DANGER)

    # ========================================================================
    # 3. MODUL PSNR INTERAKTIF
    # ========================================================================
    def _build_psnr_section(self, parent: tk.Frame) -> None:
        """Membangun modul simulasi dan perhitungan manual PSNR."""
        self._create_formula_box(
            parent,
            "Rumus Matematis PSNR (Peak Signal-to-Noise Ratio):",
            "PSNR = 10 × log₁₀ ( MAX_I² / MSE )  [dalam satuan decibel (dB)]\n"
            "di mana MAX_I = 255 (intensitas piksel maksimum citra 8-bit per kanal).\n"
            "Jika MSE = 0.0 (citra identik), maka nilai PSNR = ∞ (tak terhingga)."
        )

        # Panel Input
        ctrl_frame = tk.LabelFrame(
            parent,
            text=" Panel Simulasi Nilai MSE & PSNR ",
            font=(FONT_FAMILY, 9, "bold"),
            bg=BG_CARD_WHITE,
            fg=COLOR_DARK_BLUE,
            padx=14,
            pady=12,
            relief="solid",
            bd=1,
        )
        ctrl_frame.pack(fill="x", pady=(4, 10))

        row = tk.Frame(ctrl_frame, bg=BG_CARD_WHITE)
        row.pack(fill="x", pady=(0, 8))

        tk.Label(row, text="Nilai MSE:", font=(FONT_FAMILY, 9, "bold"), bg=BG_CARD_WHITE, fg=TEXT_PRIMARY).pack(side="left")
        self.entry_psnr_mse = tk.Entry(row, font=(FONT_FAMILY, 9, "bold"), width=12, justify="center")
        self.entry_psnr_mse.pack(side="left", padx=(8, 16))
        self.entry_psnr_mse.insert(0, "0.50000")

        tk.Label(row, text="MAX_I:", font=(FONT_FAMILY, 9), bg=BG_CARD_WHITE, fg=TEXT_PRIMARY).pack(side="left")
        self.entry_psnr_maxi = tk.Entry(row, font=(FONT_FAMILY, 9), width=6, justify="center")
        self.entry_psnr_maxi.pack(side="left", padx=(8, 20))
        self.entry_psnr_maxi.insert(0, "255")

        btn_calc = ModernButton(row, text="Hitung PSNR", icon="📐", padx=12, pady=5, command=self._calculate_psnr)
        btn_calc.pack(side="left", padx=(0, 6))

        btn_sample = ModernButton(row, text="Gunakan Contoh", bg=BG_CARD, fg=COLOR_DARK_BLUE, border_color=COLOR_BORDER, hover_bg="#E8EDF8", padx=12, pady=5, command=self._sample_psnr)
        btn_sample.pack(side="left", padx=(0, 6))

        btn_zero = ModernButton(row, text="Uji MSE = 0 (Identik)", bg=BG_CARD, fg=COLOR_DARK_BLUE, border_color=COLOR_BORDER, hover_bg="#E8EDF8", padx=12, pady=5, command=self._test_zero_mse)
        btn_zero.pack(side="left", padx=(0, 6))

        btn_reset = ModernButton(row, text="Reset", bg=BG_CARD, fg=COLOR_DARK_BLUE, border_color=COLOR_BORDER, hover_bg="#E8EDF8", padx=12, pady=5, command=self._reset_psnr)
        btn_reset.pack(side="left")

        # Live auto-calculate
        self.entry_psnr_mse.bind("<KeyRelease>", lambda e: self._calculate_psnr())

        # Area Langkah Perhitungan
        self.psnr_steps_box = tk.Frame(parent, bg=BG_CARD_WHITE)
        self.psnr_steps_box.pack(fill="x", pady=(4, 8))

        # Banner Hasil PSNR
        self.psnr_result_banner = tk.Frame(parent, bg="#EAF7F1", highlightthickness=1, highlightbackground=COLOR_SUCCESS)
        self.psnr_result_banner.pack(fill="x", pady=(4, 0))
        self.lbl_psnr_result = tk.Label(
            self.psnr_result_banner,
            text="",
            font=(FONT_FAMILY, 9, "bold"),
            bg="#EAF7F1",
            fg="#15803D",
            padx=12,
            pady=8,
            anchor="w",
        )
        self.lbl_psnr_result.pack(fill="x")

        # Jalankan kalkulasi awal
        self._calculate_psnr()

    def _sample_psnr(self) -> None:
        """Mengisi contoh nilai standar PSNR."""
        self.entry_psnr_mse.delete(0, "end")
        self.entry_psnr_mse.insert(0, "0.50000")
        self.entry_psnr_maxi.delete(0, "end")
        self.entry_psnr_maxi.insert(0, "255")
        self._calculate_psnr()

    def _test_zero_mse(self) -> None:
        """Menguji kondisi batas MSE = 0."""
        self.entry_psnr_mse.delete(0, "end")
        self.entry_psnr_mse.insert(0, "0.0")
        self._calculate_psnr()

    def _reset_psnr(self) -> None:
        """Mereset input PSNR."""
        self.entry_psnr_mse.delete(0, "end")
        self.entry_psnr_mse.insert(0, "1.0")
        self._calculate_psnr()

    def _calculate_psnr(self) -> None:
        """Menghitung nilai PSNR dari input pengguna dan merender langkah-langkahnya."""
        for child in self.psnr_steps_box.winfo_children():
            child.destroy()

        mse_str = self.entry_psnr_mse.get().strip()
        maxi_str = self.entry_psnr_maxi.get().strip()

        try:
            mse_val = float(mse_str)
            if mse_val < 0.0:
                raise ValueError("MSE tidak boleh bernilai negatif.")
        except Exception:
            self._render_psnr_error("Nilai MSE harus berupa angka desimal positif (>= 0).")
            return

        try:
            maxi_val = float(maxi_str)
            if maxi_val <= 0:
                raise ValueError("MAX_I harus lebih besar dari 0.")
        except Exception:
            self._render_psnr_error("Nilai MAX_I harus berupa bilangan positif (default: 255).")
            return

        max_sq = maxi_val ** 2

        if mse_val == 0.0:
            calc_text = (
                f"Langkah 1: Hitung Kuadrat Intensitas Maksimum (MAX_I²)\n"
                f"   MAX_I² = {maxi_val:g}² = {max_sq:g}\n\n"
                f"Langkah 2: Evaluasi Kondisi Khusus MSE = 0.0\n"
                f"   Karena MSE = 0, tidak ada satupun piksel yang mengalami perubahan (citra 100% identik).\n"
                f"   Rasio (MAX_I² / MSE) = ({max_sq:g} / 0) mendekati tak terhingga (∞).\n\n"
                f"Langkah 3: Substitusi ke Rumus PSNR\n"
                f"   PSNR = 10 × log₁₀(∞) = ∞ dB (Tak Terhingga / Identik Sempurna)"
            )
            calc_lbl = tk.Label(
                self.psnr_steps_box,
                text=calc_text,
                font=("Consolas", 9),
                bg="#F1F5F9",
                fg="#0F172A",
                justify="left",
                padx=12,
                pady=10,
            )
            calc_lbl.pack(fill="x", pady=4)

            msg = "✔ Hasil Simulasi: PSNR = ∞ dB (Citra Asli dan Stego 100% Identik Sempurna, MSE = 0)"
            self.psnr_result_banner.config(bg="#EAF7F1", highlightbackground=COLOR_SUCCESS)
            self.lbl_psnr_result.config(text=msg, bg="#EAF7F1", fg="#15803D")
            return

        ratio = max_sq / mse_val
        log_val = math.log10(ratio)
        psnr_val = 10.0 * log_val

        # Kategori kualitas
        if psnr_val >= 50.0:
            category = "Sangat Baik (Imperceptible / Tidak Kasat Mata oleh Manusia)"
            banner_bg = "#EAF7F1"
            banner_fg = "#15803D"
        elif psnr_val >= 40.0:
            category = "Baik (Kualitas Citra Sangat Tinggi)"
            banner_bg = "#EBF0FD"
            banner_fg = COLOR_PRIMARY
        elif psnr_val >= 30.0:
            category = "Cukup (Dapat Diterima untuk Distribusi)"
            banner_bg = "#FEF9C3"
            banner_fg = "#A16207"
        else:
            category = "Rendah (Terdapat Distorsi Visual Kasat Mata)"
            banner_bg = "#FDF2F2"
            banner_fg = COLOR_DANGER

        calc_text = (
            f"Langkah 1: Hitung Kuadrat Intensitas Maksimum (MAX_I²)\n"
            f"   MAX_I² = {maxi_val:g}² = {max_sq:g}\n\n"
            f"Langkah 2: Hitung Rasio Signal-to-Noise (MAX_I² / MSE)\n"
            f"   Rasio  = {max_sq:g} / {mse_val:g} = {ratio:.5f}\n\n"
            f"Langkah 3: Hitung Logaritma Basis 10 dari Rasio\n"
            f"   log₁₀({ratio:.5f}) ≈ {log_val:.8f}\n\n"
            f"Langkah 4: Kalikan dengan Konstanta 10 (Skala Desibel)\n"
            f"   PSNR   = 10 × {log_val:.8f} = {psnr_val:.4f} dB"
        )

        calc_lbl = tk.Label(
            self.psnr_steps_box,
            text=calc_text,
            font=("Consolas", 9),
            bg="#F1F5F9",
            fg="#0F172A",
            justify="left",
            padx=12,
            pady=10,
        )
        calc_lbl.pack(fill="x", pady=4)

        msg = f"✔ Hasil Simulasi: PSNR ≈ {psnr_val:.2f} dB (Kategori: {category})"
        self.psnr_result_banner.config(bg=banner_bg, highlightbackground=banner_fg)
        self.lbl_psnr_result.config(text=msg, bg=banner_bg, fg=banner_fg)

    def _render_psnr_error(self, err_msg: str) -> None:
        """Menampilkan error validasi PSNR."""
        for child in self.psnr_steps_box.winfo_children():
            child.destroy()
        self.psnr_result_banner.config(bg="#FDF2F2", highlightbackground=COLOR_DANGER)
        self.lbl_psnr_result.config(text=f"✖ Error Validasi: {err_msg}", bg="#FDF2F2", fg=COLOR_DANGER)

    # ========================================================================
    # 4. MODUL AES-256-GCM & PBKDF2 INTERAKTIF
    # ========================================================================
    def _build_aes_section(self, parent: tk.Frame) -> None:
        """Membangun modul simulasi kriptografi AES-256-GCM dan PBKDF2."""
        # Penjelasan Teori & Struktur
        self._create_formula_box(
            parent,
            "Konsep Keamanan Autentikasi AES-256-GCM (AEAD):",
            "AES-GCM mengombinasikan Counter Mode (CTR) untuk enkripsi simetris cepat dengan\n"
            "Galois Authentication Tag (GMAC) 128-bit (16-byte). Tag ini mengautentikasi keutuhan ciphertext.\n"
            "Struktur Payload: MAGIC (8B) + SALT (16B) + NONCE (12B) + TAG (16B) + CIPHERTEXT"
        )

        # Bagan Struktur Visual Segmen Payload
        struct_frame = tk.Frame(parent, bg=BG_CARD_WHITE)
        struct_frame.pack(fill="x", pady=(2, 10))

        diagram_frame = tk.Frame(struct_frame, bg=COLOR_BORDER)
        diagram_frame.pack(fill="x")

        segments = [
            ("MAGIC HEADER", "8 Byte (AESLSB1!)", "#4775E8"),
            ("SALT KRIPTOGRAFIS", "16 Byte Acak", "#36A879"),
            ("NONCE / IV", "12 Byte GCM", "#E5A443"),
            ("AUTH TAG", "16 Byte MAC", "#8B5CF6"),
            ("CIPHERTEXT", "Variabel (Sesuai Pesan)", "#4B5563"),
        ]

        for title, sub, color in segments:
            box = tk.Frame(diagram_frame, bg=color, padx=6, pady=8)
            box.pack(side="left", fill="both", expand=True, padx=1, pady=1)
            tk.Label(box, text=title, font=(FONT_FAMILY, 8, "bold"), bg=color, fg="#FFFFFF").pack()
            tk.Label(box, text=sub, font=(FONT_FAMILY, 7), bg=color, fg="#F3F4F6").pack()

        # Panel Input Simulasi Enkripsi
        ctrl_frame = tk.LabelFrame(
            parent,
            text=" Panel Simulasi Enkripsi AES-GCM & PBKDF2 ",
            font=(FONT_FAMILY, 9, "bold"),
            bg=BG_CARD_WHITE,
            fg=COLOR_DARK_BLUE,
            padx=14,
            pady=12,
            relief="solid",
            bd=1,
        )
        ctrl_frame.pack(fill="x", pady=(4, 10))

        row1 = tk.Frame(ctrl_frame, bg=BG_CARD_WHITE)
        row1.pack(fill="x", pady=(0, 8))
        tk.Label(row1, text="Pesan Teks (Plaintext):", font=(FONT_FAMILY, 9, "bold"), bg=BG_CARD_WHITE, fg=TEXT_PRIMARY, width=22, anchor="w").pack(side="left")
        self.entry_aes_msg = tk.Entry(row1, font=(FONT_FAMILY, 9), width=50)
        self.entry_aes_msg.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.entry_aes_msg.insert(0, "Kerahasiaan Pesan SecurePixel 2026")

        row2 = tk.Frame(ctrl_frame, bg=BG_CARD_WHITE)
        row2.pack(fill="x", pady=(0, 8))
        tk.Label(row2, text="Kata Sandi (Password):", font=(FONT_FAMILY, 9, "bold"), bg=BG_CARD_WHITE, fg=TEXT_PRIMARY, width=22, anchor="w").pack(side="left")
        self.entry_aes_pwd = tk.Entry(row2, font=(FONT_FAMILY, 9), width=30)
        self.entry_aes_pwd.pack(side="left", padx=(0, 16))
        self.entry_aes_pwd.insert(0, "KunciAman#2026")

        tk.Label(row2, text="Iterasi PBKDF2:", font=(FONT_FAMILY, 9), bg=BG_CARD_WHITE, fg=TEXT_PRIMARY).pack(side="left")
        self.var_pbkdf2_iters = tk.IntVar(value=10000)
        rb_iters1 = tk.Radiobutton(row2, text="10.000 (Cepat)", variable=self.var_pbkdf2_iters, value=10000, bg=BG_CARD_WHITE, font=(FONT_FAMILY, 8))
        rb_iters1.pack(side="left", padx=(4, 4))
        rb_iters2 = tk.Radiobutton(row2, text="200.000 (Standar)", variable=self.var_pbkdf2_iters, value=200000, bg=BG_CARD_WHITE, font=(FONT_FAMILY, 8))
        rb_iters2.pack(side="left", padx=(0, 10))

        btn_row = tk.Frame(ctrl_frame, bg=BG_CARD_WHITE)
        btn_row.pack(fill="x")

        btn_run = ModernButton(btn_row, text="Jalankan Simulasi Enkripsi", icon="🔒", padx=12, pady=5, command=self._run_aes_simulation)
        btn_run.pack(side="left", padx=(0, 6))

        btn_sample = ModernButton(btn_row, text="Gunakan Contoh", bg=BG_CARD, fg=COLOR_DARK_BLUE, border_color=COLOR_BORDER, hover_bg="#E8EDF8", padx=12, pady=5, command=self._sample_aes)
        btn_sample.pack(side="left", padx=(0, 6))

        btn_reset = ModernButton(btn_row, text="Reset", bg=BG_CARD, fg=COLOR_DARK_BLUE, border_color=COLOR_BORDER, hover_bg="#E8EDF8", padx=12, pady=5, command=self._reset_aes)
        btn_reset.pack(side="left")

        # Area Hasil Tahapan Edukatif
        self.aes_steps_box = tk.Frame(parent, bg=BG_CARD_WHITE)
        self.aes_steps_box.pack(fill="x", pady=(4, 10))

        # Panel Uji Verifikasi Dekripsi Interaktif
        test_frame = tk.LabelFrame(
            parent,
            text=" Uji Integritas & Dekripsi Terhadap Payload di Atas ",
            font=(FONT_FAMILY, 9, "bold"),
            bg=BG_CARD_WHITE,
            fg=COLOR_DARK_BLUE,
            padx=14,
            pady=12,
            relief="solid",
            bd=1,
        )
        test_frame.pack(fill="x", pady=(0, 10))

        test_row = tk.Frame(test_frame, bg=BG_CARD_WHITE)
        test_row.pack(fill="x", pady=(0, 6))

        tk.Label(test_row, text="Ketik Password Uji:", font=(FONT_FAMILY, 9, "bold"), bg=BG_CARD_WHITE, fg=TEXT_PRIMARY).pack(side="left")
        self.entry_test_pwd = tk.Entry(test_row, font=(FONT_FAMILY, 9), width=24)
        self.entry_test_pwd.pack(side="left", padx=(8, 12))
        self.entry_test_pwd.insert(0, "KunciAman#2026")

        btn_verify = ModernButton(test_row, text="Verifikasi & Dekripsi Tag", icon="🔓", bg=COLOR_PRIMARY, padx=12, pady=5, command=self._test_decrypt_simulation)
        btn_verify.pack(side="left", padx=(0, 6))

        btn_test_wrong = ModernButton(test_row, text="Coba Password Salah", bg=BG_CARD, fg=COLOR_DANGER, border_color=COLOR_BORDER, hover_bg="#FEE2E2", padx=12, pady=5, command=self._set_wrong_test_password)
        btn_test_wrong.pack(side="left")

        # Banner Hasil Verifikasi
        self.aes_verify_banner = tk.Frame(test_frame, bg="#EAF7F1", highlightthickness=1, highlightbackground=COLOR_SUCCESS)
        self.aes_verify_banner.pack(fill="x", pady=(6, 0))
        self.lbl_aes_verify = tk.Label(
            self.aes_verify_banner,
            text="",
            font=(FONT_FAMILY, 9, "bold"),
            bg="#EAF7F1",
            fg="#15803D",
            padx=12,
            pady=8,
            anchor="w",
        )
        self.lbl_aes_verify.pack(fill="x")

        # Cache payload hasil simulasi terakhir
        self.current_sim_payload: Optional[bytes] = None

        # Jalankan simulasi awal
        self._run_aes_simulation()

    def _sample_aes(self) -> None:
        """Mengisi contoh pesan dan password."""
        self.entry_aes_msg.delete(0, "end")
        self.entry_aes_msg.insert(0, "Kerahasiaan Pesan SecurePixel 2026")
        self.entry_aes_pwd.delete(0, "end")
        self.entry_aes_pwd.insert(0, "KunciAman#2026")
        self.entry_test_pwd.delete(0, "end")
        self.entry_test_pwd.insert(0, "KunciAman#2026")
        self._run_aes_simulation()

    def _reset_aes(self) -> None:
        """Mereset input simulasi AES."""
        self.entry_aes_msg.delete(0, "end")
        self.entry_aes_msg.insert(0, "Pesan Uji")
        self.entry_aes_pwd.delete(0, "end")
        self.entry_aes_pwd.insert(0, "Password123")
        self.entry_test_pwd.delete(0, "end")
        self.entry_test_pwd.insert(0, "Password123")
        self._run_aes_simulation()

    def _set_wrong_test_password(self) -> None:
        """Mengisi kata sandi yang sengaja salah untuk mendemonstrasikan penolakan GCM tag."""
        self.entry_test_pwd.delete(0, "end")
        self.entry_test_pwd.insert(0, "PasswordSalahTotal!")
        self._test_decrypt_simulation()

    def _run_aes_simulation(self) -> None:
        """Menjalankan enkripsi AES-GCM & PBKDF2 nyata dan menampilkan rincian edukatif."""
        for child in self.aes_steps_box.winfo_children():
            child.destroy()

        msg = self.entry_aes_msg.get()
        pwd = self.entry_aes_pwd.get()
        iters = self.var_pbkdf2_iters.get()

        if not msg:
            self._render_aes_error("Pesan teks (plaintext) tidak boleh kosong.")
            return
        if not pwd:
            self._render_aes_error("Kata sandi (password) tidak boleh kosong.")
            return

        # 1. Salt acak 16 byte
        salt = get_random_bytes(16)

        # 2. Derivasi kunci PBKDF2 HMAC-SHA256
        key = hashlib.pbkdf2_hmac("sha256", pwd.encode("utf-8"), salt, iters, 32)

        # 3. Nonce acak 12 byte
        nonce = get_random_bytes(12)

        # 4. Enkripsi AES-256-GCM
        cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
        ciphertext, tag = cipher.encrypt_and_digest(msg.encode("utf-8"))

        # 5. Rangkai payload lengkap
        magic = b"AESLSB1!"
        payload = magic + salt + nonce + tag + ciphertext
        self.current_sim_payload = payload

        # Sinkronkan password uji dengan password enkripsi baru
        self.entry_test_pwd.delete(0, "end")
        self.entry_test_pwd.insert(0, pwd)

        # Tampilkan tahapan
        steps_text = (
            f"Tahap 1: Derivasi Kunci PBKDF2-HMAC-SHA256\n"
            f"   • Password Masukan   : '{pwd}'\n"
            f"   • Salt Acak (16 Byte): {salt.hex()}\n"
            f"   • Jumlah Iterasi     : {iters:,} putaran hash\n"
            f"   • Kunci AES 256-Bit  : {key.hex()}\n\n"
            f"Tahap 2: Pembentukan Nonce / Initialization Vector (IV)\n"
            f"   • Nonce Acak (12 Byte): {nonce.hex()} (menjamin ciphertext unik tiap enkripsi)\n\n"
            f"Tahap 3: Enkripsi Simetris AES-256-GCM\n"
            f"   • Plaintext Teks     : '{msg}' ({len(msg.encode('utf-8'))} Byte UTF-8)\n"
            f"   • Ciphertext Hex     : {ciphertext.hex()} ({len(ciphertext)} Byte)\n\n"
            f"Tahap 4: Pembentukan Authentication Tag (GMAC 128-Bit)\n"
            f"   • Auth Tag (16 Byte) : {tag.hex()} (segel kriptografis anti-tampering)\n\n"
            f"Tahap 5: Rangkaian Format Payload Lengkap Byte\n"
            f"   • Magic Marker (8B)  : {magic.decode('latin1')} ({magic.hex()})\n"
            f"   • Total Header Tetap : 8B (Magic) + 16B (Salt) + 12B (Nonce) + 16B (Tag) = 52 Byte\n"
            f"   • Total Ukuran Payload: 52 B (Header) + {len(ciphertext)} B (Ciphertext) = {len(payload)} Byte\n"
            f"   • Payload Hex Parsial: {payload[:28].hex()} ... {payload[-16:].hex()}"
        )

        steps_lbl = tk.Label(
            self.aes_steps_box,
            text=steps_text,
            font=("Consolas", 9),
            bg="#F1F5F9",
            fg="#0F172A",
            justify="left",
            padx=12,
            pady=10,
        )
        steps_lbl.pack(fill="x", pady=4)

        # Jalankan verifikasi otomatis dengan password uji saat ini
        self._test_decrypt_simulation()

    def _render_aes_error(self, err_msg: str) -> None:
        """Menampilkan error validasi enkripsi AES."""
        for child in self.aes_steps_box.winfo_children():
            child.destroy()
        self.current_sim_payload = None
        self.aes_verify_banner.config(bg="#FDF2F2", highlightbackground=COLOR_DANGER)
        self.lbl_aes_verify.config(text=f"✖ Error Validasi: {err_msg}", bg="#FDF2F2", fg=COLOR_DANGER)

    def _test_decrypt_simulation(self) -> None:
        """Menguji dekripsi payload simulasi dengan password uji pengguna."""
        if not self.current_sim_payload:
            self.aes_verify_banner.config(bg="#FDF2F2", highlightbackground=COLOR_DANGER)
            self.lbl_aes_verify.config(text="✖ Belum ada payload aktif. Klik 'Jalankan Simulasi Enkripsi' terlebih dahulu.", bg="#FDF2F2", fg=COLOR_DANGER)
            return

        test_pwd = self.entry_test_pwd.get()
        if not test_pwd:
            self.aes_verify_banner.config(bg="#FDF2F2", highlightbackground=COLOR_DANGER)
            self.lbl_aes_verify.config(text="✖ Masukkan password uji terlebih dahulu.", bg="#FDF2F2", fg=COLOR_DANGER)
            return

        payload = self.current_sim_payload
        salt = payload[8:24]
        nonce = payload[24:36]
        tag = payload[36:52]
        ciphertext = payload[52:]
        iters = self.var_pbkdf2_iters.get()

        # Regenerasi kunci dari password uji
        key = hashlib.pbkdf2_hmac("sha256", test_pwd.encode("utf-8"), salt, iters, 32)
        cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)

        try:
            decrypted_bytes = cipher.decrypt_and_verify(ciphertext, tag)
            plain = decrypted_bytes.decode("utf-8")
            msg = f"✔ Verifikasi Berhasil! Authentication Tag Cocok. Plaintext Asli: '{plain}'"
            self.aes_verify_banner.config(bg="#EAF7F1", highlightbackground=COLOR_SUCCESS)
            self.lbl_aes_verify.config(text=msg, bg="#EAF7F1", fg="#15803D")
        except (ValueError, KeyError):
            msg = "✖ Autentikasi Tag Gagal! Password salah atau ciphertext telah dimodifikasi. Plaintext ditolak secara aman."
            self.aes_verify_banner.config(bg="#FDF2F2", highlightbackground=COLOR_DANGER)
            self.lbl_aes_verify.config(text=msg, bg="#FDF2F2", fg=COLOR_DANGER)
        except Exception as e:
            msg = f"✖ Dekripsi Gagal: {str(e)}"
            self.aes_verify_banner.config(bg="#FDF2F2", highlightbackground=COLOR_DANGER)
            self.lbl_aes_verify.config(text=msg, bg="#FDF2F2", fg=COLOR_DANGER)

    # ========================================================================
    # HELPER WIDGETS
    # ========================================================================
    def _create_info_box(self, parent: tk.Frame) -> tk.Frame:
        """Helper untuk membuat kotak informasi latar abu-abu/biru."""
        box = tk.Frame(parent, bg="#F8FAFC", highlightthickness=1, highlightbackground=COLOR_BORDER)
        box.pack(fill="x", pady=(0, 8))
        return box

    def _create_formula_box(self, parent: tk.Frame, title: str, formula: str) -> tk.Frame:
        """Helper untuk menampilkan rumus dalam kotak rapi."""
        box = tk.Frame(parent, bg="#F0F4FE", highlightthickness=1, highlightbackground="#D2E0FB")
        box.pack(fill="x", pady=(0, 8))

        tk.Label(box, text=title, font=(FONT_FAMILY, 9, "bold"), bg="#F0F4FE", fg=COLOR_PRIMARY).pack(anchor="w", padx=12, pady=(8, 2))
        tk.Label(box, text=formula, font=("Consolas", 9), bg="#F0F4FE", fg=COLOR_DARK_BLUE, justify="left").pack(anchor="w", padx=12, pady=(0, 8))
        return box
