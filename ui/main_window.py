"""Jendela Utama (Main Window) SecurePixel Desktop GUI.

Mengintegrasikan:
1. Sidebar navigasi kiri bergaya CommerceHQ (#4775E8) dengan active/hover state.
2. Area konten utama dinamis yang menampung 6 view modular:
   - Dashboard (dashboard_view.py)
   - Enkripsi & Sisipkan (encrypt_view.py)
   - Ekstraksi & Dekripsi (decrypt_view.py)
   - Analisis Citra (analysis_view.py)
   - Perhitungan Manual (manual_view.py)
   - Tentang Aplikasi (about_view.py)
3. Manajemen status bersama (AppState).
4. Window layout responsif (~1200 x 780).
"""

import tkinter as tk
from typing import Dict, Optional

from ui.about_view import AboutView
from ui.analysis_view import AnalysisView
from ui.components import (
    AppState,
    BG_PAGE,
    BG_SIDEBAR,
    BG_SIDEBAR_ACTIVE,
    BG_SIDEBAR_HOVER,
    COLOR_BORDER,
    COLOR_DARK_BLUE,
    COLOR_PRIMARY,
    COLOR_SUCCESS,
    FONT_FAMILY,
    TEXT_SIDEBAR_ACTIVE,
    TEXT_SIDEBAR_INACTIVE,
)
from ui.dashboard_view import DashboardView
from ui.decrypt_view import DecryptView
from ui.encrypt_view import EncryptView
from ui.manual_view import ManualView


class MainWindow:
    """Kontroler dan jendela utama aplikasi SecurePixel Desktop."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("SecurePixel Desktop — Pengamanan Ganda AES-256-GCM & LSB Steganografi")
        self.root.geometry("1200x780")
        self.root.minsize(1050, 680)

        # Inisialisasi AppState bersama
        self.app_state = AppState()

        # Pelacak rute aktif dan tombol navigasi
        self.current_route: Optional[str] = None
        self.nav_buttons: Dict[str, dict] = {}
        self.views: Dict[str, tk.Frame] = {}

        self._setup_layout()
        self._init_views()
        self.navigate_to("dashboard")

    def _setup_layout(self) -> None:
        """Menyiapkan struktur tata letak: Sidebar (kiri) dan Content Frame (kanan)."""
        # Kontainer utama full window
        self.main_container = tk.Frame(self.root, bg=BG_PAGE)
        self.main_container.pack(fill="both", expand=True)

        # --------------------------------------------------------------------
        # SIDEBAR (Lebar ~216px, Latar Belakang Biru #4775E8)
        # --------------------------------------------------------------------
        self.sidebar = tk.Frame(self.main_container, bg=BG_SIDEBAR, width=216)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # 1. Header Sidebar (tanpa ikon logo)
        brand_frame = tk.Frame(self.sidebar, bg="#3963CE")
        brand_frame.pack(fill="x", padx=0, pady=(0, 0))

        # Accent top-border
        top_accent = tk.Frame(brand_frame, height=3, bg="#7DA5F5")
        top_accent.pack(fill="x")

        inner_brand = tk.Frame(brand_frame, bg="#3963CE")
        inner_brand.pack(fill="x", padx=18, pady=(16, 15))

        title_lbl = tk.Label(
            inner_brand,
            text="SecurePixel",
            font=(FONT_FAMILY, 15, "bold"),
            bg="#3963CE",
            fg="#FFFFFF",
            anchor="w",
        )
        title_lbl.pack(anchor="w")

        sub_brand = tk.Label(
            inner_brand,
            text="AES-256-GCM + LSB Stego",
            font=(FONT_FAMILY, 8),
            bg="#3963CE",
            fg="#A8C4F8",
            anchor="w",
        )
        sub_brand.pack(anchor="w", pady=(3, 0))

        # Garis pemisah
        sep = tk.Frame(self.sidebar, height=1, bg="#4A6FD4")
        sep.pack(fill="x", pady=(0, 10))

        # Label Kategori Navigasi
        nav_label = tk.Label(
            self.sidebar,
            text="NAVIGASI UTAMA",
            font=(FONT_FAMILY, 7, "bold"),
            bg=BG_SIDEBAR,
            fg="#8AABF0",
            anchor="w",
        )
        nav_label.pack(fill="x", padx=18, pady=(4, 6))

        # 2. Daftar Menu Navigasi
        nav_items = [
            ("dashboard", "🏠", "Dashboard"),
            ("encrypt", "🔒", "Enkripsi & Sisipkan"),
            ("decrypt", "🔓", "Ekstraksi & Dekripsi"),
            ("analysis", "📊", "Analisis Citra"),
            ("manual", "📐", "Perhitungan Manual"),
            ("about", "ℹ️", "Tentang Aplikasi"),
        ]

        self.nav_list_frame = tk.Frame(self.sidebar, bg=BG_SIDEBAR)
        self.nav_list_frame.pack(fill="x", padx=10)

        for route_id, icon, label in nav_items:
            self._create_nav_button(route_id, icon, label)

        # 3. Footer Sidebar (Informasi Status Keamanan & Versi)
        footer_frame = tk.Frame(self.sidebar, bg=BG_SIDEBAR)
        footer_frame.pack(side="bottom", fill="x", padx=12, pady=16)

        badge_frame = tk.Frame(footer_frame, bg="#3963CE", highlightthickness=1, highlightbackground="#5C85EC")
        badge_frame.pack(fill="x")

        status_top = tk.Frame(badge_frame, bg="#3963CE")
        status_top.pack(fill="x", padx=10, pady=(8, 2))

        dot_lbl = tk.Label(status_top, text="●", font=(FONT_FAMILY, 8), bg="#3963CE", fg="#48E59C")
        dot_lbl.pack(side="left")

        engine_lbl = tk.Label(status_top, text="Engine Kripto Siap", font=(FONT_FAMILY, 8, "bold"), bg="#3963CE", fg="#FFFFFF")
        engine_lbl.pack(side="left", padx=(4, 0))

        spec_lbl = tk.Label(
            badge_frame,
            text="PBKDF2 200k • GCM 128-bit\nNumPy LSB Lossless PNG",
            font=(FONT_FAMILY, 7),
            bg="#3963CE",
            fg="#C4D5FC",
            justify="left",
        )
        spec_lbl.pack(anchor="w", padx=10, pady=(0, 8))

        ver_lbl = tk.Label(
            footer_frame,
            text="SecurePixel Desktop v1.0.0",
            font=(FONT_FAMILY, 7),
            bg=BG_SIDEBAR,
            fg="#C4D5FC",
        )
        ver_lbl.pack(anchor="center", pady=(8, 0))

        # --------------------------------------------------------------------
        # CONTENT CONTAINER (Kanan, Latar Belakang #F7F8FC)
        # --------------------------------------------------------------------
        self.content_container = tk.Frame(self.main_container, bg=BG_PAGE)
        self.content_container.pack(side="right", fill="both", expand=True)

    def _create_nav_button(self, route_id: str, icon: str, text: str) -> None:
        """Membuat item navigasi sidebar dengan interaktivitas hover dan active state."""
        btn_container = tk.Frame(self.nav_list_frame, bg=BG_SIDEBAR, cursor="hand2")
        btn_container.pack(fill="x", pady=2)

        # Indikator aktif di sisi kiri (accent bar)
        indicator = tk.Frame(btn_container, width=4, bg=BG_SIDEBAR)
        indicator.pack(side="left", fill="y")

        inner = tk.Frame(btn_container, bg=BG_SIDEBAR, padx=10, pady=7)
        inner.pack(side="left", fill="x", expand=True)

        ico_lbl = tk.Label(inner, text=icon, font=(FONT_FAMILY, 11), bg=BG_SIDEBAR, fg=TEXT_SIDEBAR_INACTIVE)
        ico_lbl.pack(side="left", padx=(0, 10))

        text_lbl = tk.Label(
            inner,
            text=text,
            font=(FONT_FAMILY, 9),
            bg=BG_SIDEBAR,
            fg=TEXT_SIDEBAR_INACTIVE,
            anchor="w",
        )
        text_lbl.pack(side="left", fill="x", expand=True)

        widget_group = [btn_container, indicator, inner, ico_lbl, text_lbl]

        for w in widget_group:
            w.bind("<Button-1>", lambda e, r=route_id: self.navigate_to(r))
            w.bind("<Enter>", lambda e, r=route_id: self._on_nav_enter(r))
            w.bind("<Leave>", lambda e, r=route_id: self._on_nav_leave(r))

        self.nav_buttons[route_id] = {
            "container": btn_container,
            "indicator": indicator,
            "inner": inner,
            "icon": ico_lbl,
            "text": text_lbl,
        }

    def _on_nav_enter(self, route_id: str) -> None:
        """Efek hover mouse ketika melewati item menu navigasi."""
        if self.current_route == route_id:
            return
        btn_data = self.nav_buttons[route_id]
        btn_data["container"].config(bg=BG_SIDEBAR_HOVER)
        btn_data["indicator"].config(bg=BG_SIDEBAR_HOVER)
        btn_data["inner"].config(bg=BG_SIDEBAR_HOVER)
        btn_data["icon"].config(bg=BG_SIDEBAR_HOVER, fg="#FFFFFF")
        btn_data["text"].config(bg=BG_SIDEBAR_HOVER, fg="#FFFFFF")

    def _on_nav_leave(self, route_id: str) -> None:
        """Kembali ke warna normal saat mouse meninggalkan item menu navigasi tanpa flicker."""
        if self.current_route == route_id:
            return
        btn_data = self.nav_buttons[route_id]
        try:
            x, y = self.winfo_pointerxy()
            widget = self.winfo_containing(x, y)
            group = (
                btn_data["container"],
                btn_data["indicator"],
                btn_data["inner"],
                btn_data["icon"],
                btn_data["text"],
            )
            if widget in group:
                return
        except Exception:
            pass
        btn_data["container"].config(bg=BG_SIDEBAR)
        btn_data["indicator"].config(bg=BG_SIDEBAR)
        btn_data["inner"].config(bg=BG_SIDEBAR)
        btn_data["icon"].config(bg=BG_SIDEBAR, fg=TEXT_SIDEBAR_INACTIVE)
        btn_data["text"].config(bg=BG_SIDEBAR, fg=TEXT_SIDEBAR_INACTIVE)

    def _init_views(self) -> None:
        """Inisialisasi seluruh halaman aplikasi dalam memori."""
        self.views["dashboard"] = DashboardView(
            self.content_container,
            state=self.app_state,
            navigate_to=self.navigate_to,
        )
        self.views["encrypt"] = EncryptView(
            self.content_container,
            state=self.app_state,
        )
        self.views["decrypt"] = DecryptView(
            self.content_container,
            state=self.app_state,
        )
        self.views["analysis"] = AnalysisView(
            self.content_container,
            state=self.app_state,
        )
        self.views["manual"] = ManualView(
            self.content_container,
            state=self.app_state,
        )
        self.views["about"] = AboutView(
            self.content_container,
            state=self.app_state,
        )

    def navigate_to(self, route_id: str) -> None:
        """Berpindah tampilan halaman aktif secara mulus."""
        if route_id not in self.views:
            return

        # Sembunyikan view saat ini
        if self.current_route and self.current_route in self.views:
            self.views[self.current_route].pack_forget()

        # Update style tombol menu navigasi aktif
        for r_id, btn_data in self.nav_buttons.items():
            if r_id == route_id:
                # Active style: Putih solid bersih dengan indikator kiri tegas & teks biru tua
                btn_data["container"].config(bg=BG_SIDEBAR_ACTIVE)
                if "indicator" in btn_data:
                    btn_data["indicator"].config(bg=COLOR_PRIMARY)
                btn_data["inner"].config(bg=BG_SIDEBAR_ACTIVE)
                btn_data["icon"].config(bg=BG_SIDEBAR_ACTIVE, fg=TEXT_SIDEBAR_ACTIVE)
                btn_data["text"].config(
                    bg=BG_SIDEBAR_ACTIVE,
                    fg=TEXT_SIDEBAR_ACTIVE,
                    font=(FONT_FAMILY, 9, "bold"),
                )
            else:
                # Inactive style: Biru serasi dengan background sidebar
                btn_data["container"].config(bg=BG_SIDEBAR)
                if "indicator" in btn_data:
                    btn_data["indicator"].config(bg=BG_SIDEBAR)
                btn_data["inner"].config(bg=BG_SIDEBAR)
                btn_data["icon"].config(bg=BG_SIDEBAR, fg=TEXT_SIDEBAR_INACTIVE)
                btn_data["text"].config(
                    bg=BG_SIDEBAR,
                    fg=TEXT_SIDEBAR_INACTIVE,
                    font=(FONT_FAMILY, 9, "normal"),
                )

        # Tampilkan view yang dipilih
        self.current_route = route_id
        target_view = self.views[route_id]
        target_view.pack(fill="both", expand=True)

        # Refresh dashboard jika beralih ke halaman dashboard
        if route_id == "dashboard" and hasattr(target_view, "refresh_dashboard"):
            target_view.refresh_dashboard()
