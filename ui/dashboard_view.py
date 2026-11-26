"""Halaman Dashboard SecurePixel Desktop.

Menampilkan metrik ringkasan sesi, status algoritma AES-256-GCM, kapasitas
citra terakhir, daftar aktivitas terkini (atau empty state jika belum ada),
petunjuk keamanan singkat, serta tombol navigasi cepat.
"""

import tkinter as tk
from typing import Callable, List, Tuple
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
    COLOR_SUCCESS,
    FONT_FAMILY,
    CardFrame,
    ModernButton,
    ScrollableFrame,
    StatCard,
    TEXT_MUTED,
    TEXT_PRIMARY,
)


class DashboardView(tk.Frame):
    """Tampilan halaman Dashboard utama aplikasi dengan tata letak responsif."""

    def __init__(self, parent, state: AppState, navigate_to: Callable[[str], None], **kwargs):
        super().__init__(parent, bg=BG_PAGE, **kwargs)

        self.state = state
        self.navigate_to = navigate_to
        self._tip_body_labels: List[Tuple[tk.Label, tk.Frame]] = []
        self._activity_labels: List[Tuple[tk.Label, tk.Label]] = []
        self._last_tips_width: Optional[int] = None
        self._last_act_width: Optional[int] = None

        # Kontainer bergulir
        self.scroll = ScrollableFrame(self, bg=BG_PAGE)
        self.scroll.pack(fill="both", expand=True)
        container = self.scroll.scrollable_content

        # --------------------------------------------------------------------
        # 1. HEADER HALAMAN
        # --------------------------------------------------------------------
        header_frame = tk.Frame(container, bg=BG_PAGE)
        header_frame.pack(fill="x", padx=28, pady=(22, 14))

        title_lbl = tk.Label(
            header_frame,
            text="Dashboard Pengamanan Pesan",
            font=(FONT_FAMILY, 18, "bold"),
            bg=BG_PAGE,
            fg=COLOR_DARK_BLUE,
            anchor="w",
        )
        title_lbl.pack(fill="x")

        sub_lbl = tk.Label(
            header_frame,
            text="SecurePixel Desktop — Pengamanan pesan teks menggunakan AES-256-GCM dan Steganografi LSB",
            font=(FONT_FAMILY, 9),
            bg=BG_PAGE,
            fg=TEXT_MUTED,
            anchor="w",
        )
        sub_lbl.pack(fill="x", pady=(3, 0))

        # --------------------------------------------------------------------
        # 2. EMPAT KARTU RINGKASAN METRIK (STAT CARDS)
        # --------------------------------------------------------------------
        stats_frame = tk.Frame(container, bg=BG_PAGE)
        stats_frame.pack(fill="x", padx=22, pady=(0, 18))
        for i in range(4):
            stats_frame.columnconfigure(i, weight=1, uniform="stat_cards")

        self.card_encrypt = StatCard(
            stats_frame,
            title="Total Enkripsi",
            value=str(self.state.total_encrypted),
            subtitle="Proses berhasil pada sesi ini",
            icon="🔒",
            accent_color=COLOR_PRIMARY,
        )
        self.card_encrypt.grid(row=0, column=0, sticky="nsew", padx=6)

        self.card_decrypt = StatCard(
            stats_frame,
            title="Total Ekstraksi",
            value=str(self.state.total_decrypted),
            subtitle="Pesan dipulihkan & diverifikasi",
            icon="🔓",
            accent_color=COLOR_SUCCESS,
        )
        self.card_decrypt.grid(row=0, column=1, sticky="nsew", padx=6)

        self.card_failed = StatCard(
            stats_frame,
            title="Proses Gagal",
            value=str(self.state.total_failed),
            subtitle="Password salah / otentikasi gagal",
            icon="⚠️",
            accent_color=COLOR_DANGER,
        )
        self.card_failed.grid(row=0, column=2, sticky="nsew", padx=6)

        cap_text = f"{self.state.last_capacity_bytes:,} B" if self.state.last_capacity_bytes is not None else "0 B"
        cover_info = "Berdasarkan cover terakhir"
        if self.state.last_cover_name:
            name = self.state.last_cover_name
            if len(name) > 20:
                name = name[:9] + "..." + name[-8:]
            cover_info = f"Cover: {name}"

        self.card_capacity = StatCard(
            stats_frame,
            title="Kapasitas Terakhir",
            value=cap_text,
            subtitle=cover_info,
            icon="🖼️",
            accent_color=TEXT_MUTED,
        )
        self.card_capacity.grid(row=0, column=3, sticky="nsew", padx=6)

        # --------------------------------------------------------------------
        # 3. KONTEN TENGAH (DUA KOLOM: RIWAYAT AKTIVITAS + PETUNJUK & SHORTCUTS)
        # --------------------------------------------------------------------
        middle_frame = tk.Frame(container, bg=BG_PAGE)
        middle_frame.pack(fill="both", expand=True, padx=28, pady=(0, 24))
        middle_frame.columnconfigure(0, weight=6, minsize=480)
        middle_frame.columnconfigure(1, weight=4, minsize=320)

        # Kolom Kiri: Riwayat Aktivitas Sesi
        self.history_card = CardFrame(
            middle_frame,
            title="Riwayat Aktivitas Sesi",
            subtitle="Daftar aktivitas enkripsi, ekstraksi, dan analisis citra terkini",
            bg=BG_CARD_WHITE,
        )
        self.history_card.grid(row=0, column=0, sticky="nsew", padx=(0, 16))

        self.activity_container = tk.Frame(self.history_card.content, bg=BG_CARD_WHITE)
        self.activity_container.pack(fill="both", expand=True)
        self.activity_container.bind("<Configure>", self._on_activity_container_configure)
        self._refresh_activity_list()

        # Kolom Kanan: Aksi Cepat & Petunjuk Keamanan
        right_panel = tk.Frame(middle_frame, bg=BG_PAGE)
        right_panel.grid(row=0, column=1, sticky="nsew")

        # Kartu Aksi Cepat
        actions_card = CardFrame(
            right_panel,
            title="Aksi Cepat",
            subtitle="Mulai alur pengamanan atau pemulihan pesan",
            bg=BG_CARD_WHITE,
        )
        actions_card.pack(fill="x", pady=(0, 16))

        btn_enc = ModernButton(
            actions_card.content,
            text="Enkripsi & Sisipkan Pesan",
            icon="🔒",
            bg=COLOR_PRIMARY,
            fg="#FFFFFF",
            anchor="w",
            padx=14,
            pady=9,
            command=lambda: self.navigate_to("encrypt"),
        )
        btn_enc.pack(fill="x", pady=(0, 8))

        btn_dec = ModernButton(
            actions_card.content,
            text="Ekstraksi & Dekripsi Pesan",
            icon="🔓",
            bg=BG_CARD,
            fg=COLOR_DARK_BLUE,
            border_color=COLOR_BORDER,
            hover_bg="#E8EDF8",
            anchor="w",
            padx=14,
            pady=9,
            command=lambda: self.navigate_to("decrypt"),
        )
        btn_dec.pack(fill="x", pady=(0, 8))

        btn_ana = ModernButton(
            actions_card.content,
            text="Analisis Kualitas Citra (MSE/PSNR)",
            icon="📊",
            bg=BG_CARD,
            fg=COLOR_DARK_BLUE,
            border_color=COLOR_BORDER,
            hover_bg="#E8EDF8",
            anchor="w",
            padx=14,
            pady=9,
            command=lambda: self.navigate_to("analysis"),
        )
        btn_ana.pack(fill="x")

        # Kartu Petunjuk Keamanan
        tips_card = CardFrame(
            right_panel,
            title="Petunjuk Keamanan",
            subtitle="Praktik terbaik penggunaan steganografi",
            bg=BG_CARD,
        )
        tips_card.pack(fill="x")

        tips = [
            ("💾", "Simpan Selalu Sebagai PNG", "Kompresi lossy JPEG akan merusak bit LSB payload terenkripsi."),
            ("🛡️", "Autentikasi AES-GCM", "Tag 16-byte menjamin pesan tidak dapat dimanipulasi tanpa terdeteksi."),
            ("🔑", "Kunci PBKDF2 Kuat", "Kunci diturunkan dengan 200.000 iterasi SHA-256 untuk ketahanan brute-force."),
        ]

        self._tip_body_labels.clear()
        initial_tips_wrap = max(160, (self._last_tips_width or 320) - 45)
        for i, (icon, h_text, b_text) in enumerate(tips):
            tip_row = tk.Frame(tips_card.content, bg=BG_CARD)
            tip_row.pack(fill="x", pady=(0, 10 if i < len(tips) - 1 else 0))

            t_ico = tk.Label(tip_row, text=icon, font=(FONT_FAMILY, 12), bg=BG_CARD)
            t_ico.pack(side="left", anchor="n", padx=(0, 10), pady=(1, 0))

            t_txt_frame = tk.Frame(tip_row, bg=BG_CARD)
            t_txt_frame.pack(side="left", fill="x", expand=True)

            t_h = tk.Label(
                t_txt_frame,
                text=h_text,
                font=(FONT_FAMILY, 9, "bold"),
                bg=BG_CARD,
                fg=COLOR_DARK_BLUE,
                anchor="w",
            )
            t_h.pack(fill="x")

            t_b = tk.Label(
                t_txt_frame,
                text=b_text,
                font=(FONT_FAMILY, 8),
                bg=BG_CARD,
                fg=TEXT_MUTED,
                anchor="w",
                justify="left",
                wraplength=initial_tips_wrap,
            )
            t_b.pack(fill="x", pady=(1, 0))
            self._tip_body_labels.append((t_b, t_txt_frame))

        # Responsif: wrapping otomatis teks tips ketika ukuran panel berubah
        tips_card.content.bind("<Configure>", self._on_tips_configure)

        # Daftarkan listener pada state aplikasi
        self.state.add_listener(self.refresh_dashboard)

    def _on_tips_configure(self, event) -> None:
        """Menyesuaikan panjang wrap teks petunjuk keamanan secara dinamis tanpa feedback loop."""
        new_w = event.width
        if new_w < 50:
            return
        if self._last_tips_width is not None and abs(new_w - self._last_tips_width) < 6:
            return
        self._last_tips_width = new_w
        target_wrap = max(160, new_w - 45)
        for lbl, _ in self._tip_body_labels:
            if lbl.winfo_exists():
                lbl.config(wraplength=target_wrap)

    def _on_activity_container_configure(self, event) -> None:
        """Menyesuaikan panjang wrap teks aktivitas pada event resize kontainer utama."""
        w = event.width
        if w < 50:
            return
        if self._last_act_width is not None and abs(w - self._last_act_width) < 6:
            return
        self._last_act_width = w
        target_wrap = max(160, w - 170)
        for lbl_t, lbl_d in self._activity_labels:
            if lbl_t.winfo_exists():
                lbl_t.config(wraplength=target_wrap)
            if lbl_d.winfo_exists():
                lbl_d.config(wraplength=target_wrap)

    def refresh_dashboard(self) -> None:
        """Memperbarui tampilan angka metrik dan daftar riwayat."""
        self.card_encrypt.update_value(str(self.state.total_encrypted))
        self.card_decrypt.update_value(str(self.state.total_decrypted))
        self.card_failed.update_value(str(self.state.total_failed))

        cap_text = f"{self.state.last_capacity_bytes:,} B" if self.state.last_capacity_bytes is not None else "0 B"
        cover_info = "Berdasarkan cover terakhir"
        if self.state.last_cover_name:
            name = self.state.last_cover_name
            if len(name) > 20:
                name = name[:9] + "..." + name[-8:]
            cover_info = f"Cover: {name}"

        self.card_capacity.update_value(cap_text, subtitle=cover_info)
        self._refresh_activity_list()

    def _refresh_activity_list(self) -> None:
        """Membuat ulang baris aktivitas dengan pembagian kolom grid yang rapi dan responsif."""
        for child in self.activity_container.winfo_children():
            child.destroy()
        self._activity_labels.clear()

        if not self.state.activities:
            # Empty State informatif
            empty_frame = tk.Frame(self.activity_container, bg=BG_CARD_WHITE)
            empty_frame.pack(fill="both", expand=True, pady=44)

            ico = tk.Label(empty_frame, text="📋", font=(FONT_FAMILY, 32), bg=BG_CARD_WHITE)
            ico.pack(pady=(0, 8))

            lbl1 = tk.Label(
                empty_frame,
                text="Belum ada aktivitas pada sesi ini",
                font=(FONT_FAMILY, 11, "bold"),
                bg=BG_CARD_WHITE,
                fg=COLOR_DARK_BLUE,
            )
            lbl1.pack()

            lbl2 = tk.Label(
                empty_frame,
                text="Mulai dengan mengenkripsi pesan dan menyisipkannya ke gambar cover,\natau pilih menu Ekstraksi untuk memulihkan pesan stego.",
                font=(FONT_FAMILY, 9),
                bg=BG_CARD_WHITE,
                fg=TEXT_MUTED,
                justify="center",
            )
            lbl2.pack(pady=(4, 0))
            return

        # Hitung panjang pembungkusan awal berdasarkan lebar kontainer aktivitas
        target_wrap = max(160, (self._last_act_width or 500) - 170)

        # Render daftar aktivitas aktual (maksimal 6 item terbaru)
        total_acts = min(len(self.state.activities), 6)
        for i, act in enumerate(self.state.activities[:total_acts]):
            row = tk.Frame(self.activity_container, bg=BG_CARD_WHITE)
            row.pack(fill="x", pady=(0, 2))

            row.columnconfigure(0, weight=0)  # Badge
            row.columnconfigure(1, weight=1)  # Judul & Deskripsi
            row.columnconfigure(2, weight=0)  # Timestamp (Pinned ke kanan)

            # 1. Badge Status / Tipe Aktivitas
            act_type = act.get("type", "INFO").upper()
            if "GAGAL" in act_type:
                badge_bg = "#FDECEE"
                badge_fg = COLOR_DANGER
            elif "ENKRIPSI" in act_type:
                badge_bg = "#EBF0FD"
                badge_fg = COLOR_PRIMARY
            elif "DEKRIPSI" in act_type:
                badge_bg = "#EAF7F1"
                badge_fg = COLOR_SUCCESS
            else:
                badge_bg = "#EFF6FF"
                badge_fg = COLOR_INFO

            badge = tk.Label(
                row,
                text=act_type,
                font=(FONT_FAMILY, 7, "bold"),
                bg=badge_bg,
                fg=badge_fg,
                padx=8,
                pady=3,
            )
            badge.grid(row=0, column=0, rowspan=2, sticky="nw", padx=(0, 12), pady=(1, 0))

            # 2. Kolom Tengah: Judul & Deskripsi
            text_frame = tk.Frame(row, bg=BG_CARD_WHITE)
            text_frame.grid(row=0, column=1, rowspan=2, sticky="nsew", padx=(0, 10))
            text_frame.columnconfigure(0, weight=1)

            t_title = tk.Label(
                text_frame,
                text=act["title"],
                font=(FONT_FAMILY, 9, "bold"),
                bg=BG_CARD_WHITE,
                fg=TEXT_PRIMARY,
                anchor="w",
                justify="left",
                wraplength=target_wrap,
            )
            t_title.pack(fill="x", anchor="w")

            t_desc = tk.Label(
                text_frame,
                text=act["desc"],
                font=(FONT_FAMILY, 8),
                bg=BG_CARD_WHITE,
                fg=TEXT_MUTED,
                anchor="w",
                justify="left",
                wraplength=target_wrap,
            )
            t_desc.pack(fill="x", anchor="w")

            # Simpan referensi label untuk wrapping saat resize kontainer utama (bukan per-scroll event)
            self._activity_labels.append((t_title, t_desc))

            # 3. Kolom Kanan: Timestamp (Terpisah dan selalu terlihat penuh)
            time_frame = tk.Frame(row, bg=BG_CARD_WHITE)
            time_frame.grid(row=0, column=2, rowspan=2, sticky="ne", padx=(4, 0), pady=(1, 0))

            time_str = act.get("time", "")
            if " " in time_str:
                date_part, hour_part = time_str.split(" ", 1)
                lbl_time_val = tk.Label(
                    time_frame,
                    text=hour_part,
                    font=(FONT_FAMILY, 8, "bold"),
                    bg=BG_CARD_WHITE,
                    fg=COLOR_DARK_BLUE,
                    anchor="e",
                )
                lbl_time_val.pack(anchor="e")

                lbl_date_val = tk.Label(
                    time_frame,
                    text=date_part,
                    font=(FONT_FAMILY, 7),
                    bg=BG_CARD_WHITE,
                    fg=TEXT_MUTED,
                    anchor="e",
                )
                lbl_date_val.pack(anchor="e")
            else:
                time_lbl = tk.Label(
                    time_frame,
                    text=time_str,
                    font=(FONT_FAMILY, 8),
                    bg=BG_CARD_WHITE,
                    fg=TEXT_MUTED,
                    anchor="e",
                )
                time_lbl.pack(anchor="e")

            # Pemisah halus antar item
            if i < total_acts - 1:
                sep = tk.Frame(self.activity_container, height=1, bg=COLOR_BORDER)
                sep.pack(fill="x", pady=(6, 6))
