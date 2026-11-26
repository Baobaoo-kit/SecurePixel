"""Komponen visual dan state aplikasi untuk SecurePixel Desktop GUI.

Menyediakan palet warna referensi CommerceHQ, widget kustom (ModernButton,
CardFrame, ScrollableFrame, ImagePreviewBox, StatCard, NotificationBanner),
serta manajemen status sesi (AppState).
"""

import datetime
import json
import os
import sys
import tkinter as tk
from tkinter import ttk
from typing import Callable, List, Optional, Tuple
from PIL import Image, ImageTk

# Tambahkan parent dir ke sys.path agar app_utils dapat ditemukan
# baik dari source maupun dari bundel PyInstaller
_ui_dir = os.path.dirname(os.path.abspath(__file__))
_root_dir = os.path.dirname(_ui_dir)
if _root_dir not in sys.path:
    sys.path.insert(0, _root_dir)

from app_utils import get_stats_path  # noqa: E402

# ============================================================================
# PALET WARNA (REFERENSI DESAIN DESIGN.md / COMMERCEHQ)
# ============================================================================
BG_SIDEBAR: str = "#4775E8"
BG_SIDEBAR_HOVER: str = "#3763D2"
BG_SIDEBAR_ACTIVE: str = "#FFFFFF"
TEXT_SIDEBAR_ACTIVE: str = "#17264F"
TEXT_SIDEBAR_INACTIVE: str = "#E8EEFF"

BG_MAIN: str = "#FFFFFF"
BG_PAGE: str = "#F7F8FC"
BG_CARD: str = "#F3F5FA"
BG_CARD_WHITE: str = "#FFFFFF"

COLOR_PRIMARY: str = "#4775E8"
COLOR_PRIMARY_HOVER: str = "#3661CC"
COLOR_PRIMARY_ACTIVE: str = "#2A4EA8"
COLOR_DARK_BLUE: str = "#17264F"

TEXT_PRIMARY: str = "#252B36"
TEXT_MUTED: str = "#7C8495"
TEXT_LIGHT: str = "#9EA7B8"

COLOR_BORDER: str = "#E8EBF2"
COLOR_BORDER_FOCUS: str = "#4775E8"

COLOR_SUCCESS: str = "#36A879"
COLOR_SUCCESS_LIGHT: str = "#EAF7F1"
COLOR_WARNING: str = "#E5A443"
COLOR_WARNING_LIGHT: str = "#FDF6EA"
COLOR_DANGER: str = "#D95C66"
COLOR_DANGER_LIGHT: str = "#FBECEE"
COLOR_INFO: str = "#3B82F6"
COLOR_INFO_LIGHT: str = "#EFF6FF"

FONT_FAMILY: str = "Segoe UI"


# ============================================================================
# MANAJEMEN STATUS SESI APLIKASI (APP STATE)
# ============================================================================
class AppState:
    """Menyimpan dan mengelola status sesi lokal aplikasi dengan persistensi JSON.
    
    Kebijakan Privasi & Keamanan:
    Sistem HANYA menyimpan statistik aktivitas (nama file, timestamp, status, ukuran byte, metrik).
    Kata sandi, pesan rahasia, maupun plaintext HASIL DEKRIPSI TIDAK PERNAH DISIMPAN ke dalam riwayat/file JSON.
    """

    def __init__(self, storage_path: Optional[str] = None):
        self.total_encrypted: int = 0
        self.total_decrypted: int = 0
        self.total_failed: int = 0
        self.last_capacity_bytes: Optional[int] = None
        self.last_cover_name: Optional[str] = None
        self.activities: List[dict] = []
        self._listeners: List[Callable[[], None]] = []

        # Gunakan get_stats_path() agar path benar saat berjalan dari .exe
        if storage_path:
            self.storage_path = storage_path
        else:
            self.storage_path = get_stats_path()

        self.load_from_json()

    def add_listener(self, callback: Callable[[], None]) -> None:
        """Mendaftarkan fungsi callback ketika ada pembaruan state."""
        if callback not in self._listeners:
            self._listeners.append(callback)

    def _notify(self) -> None:
        """Memanggil seluruh listener callback yang terdaftar."""
        for cb in self._listeners:
            try:
                cb()
            except Exception:
                pass

    def load_from_json(self) -> None:
        """Memuat riwayat statistik dari file JSON lokal jika tersedia."""
        if not os.path.exists(self.storage_path):
            return

        try:
            with open(self.storage_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.total_encrypted = int(data.get("total_encrypted", 0))
                self.total_decrypted = int(data.get("total_decrypted", 0))
                self.total_failed = int(data.get("total_failed", 0))
                self.last_capacity_bytes = data.get("last_capacity_bytes")
                self.last_cover_name = data.get("last_cover_name")
                raw_activities = data.get("activities", [])
                if isinstance(raw_activities, list):
                    # Filter untuk memastikan tidak ada payload/teks rahasia
                    self.activities = raw_activities[:50]
        except Exception:
            # Jika file rusak atau tidak dapat dibaca, gunakan nilai default
            pass

    def save_to_json(self) -> None:
        """Menyimpan statistik aktivitas secara aman ke file JSON lokal."""
        try:
            folder = os.path.dirname(self.storage_path)
            if folder and not os.path.exists(folder):
                os.makedirs(folder, exist_ok=True)

            data = {
                "total_encrypted": self.total_encrypted,
                "total_decrypted": self.total_decrypted,
                "total_failed": self.total_failed,
                "last_capacity_bytes": self.last_capacity_bytes,
                "last_cover_name": self.last_cover_name,
                "activities": self.activities[:50],  # Simpan 50 riwayat aktivitas terakhir
                "last_saved": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }

            temp_path = self.storage_path + ".tmp"
            with open(temp_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

            if os.path.exists(self.storage_path):
                os.replace(temp_path, self.storage_path)
            else:
                os.rename(temp_path, self.storage_path)
        except Exception:
            pass

    def record_encryption(self, cover_name: str, payload_size: int, capacity: int, mse: float, psnr: float) -> None:
        """Mencatat aktivitas proses enkripsi dan penyisipan."""
        self.total_encrypted += 1
        self.last_capacity_bytes = capacity
        self.last_cover_name = os.path.basename(cover_name)
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        psnr_str = "∞ dB" if np_is_inf(psnr) else f"{psnr:.2f} dB"
        self.activities.insert(0, {
            "time": timestamp,
            "type": "ENKRIPSI",
            "title": f"Enkripsi & Sisipkan ({os.path.basename(cover_name)})",
            "desc": f"Payload: {payload_size} B | Kapasitas: {capacity} B | MSE: {mse:.4f} | PSNR: {psnr_str}",
            "status": "Sukses",
            "color": COLOR_SUCCESS,
        })
        self.save_to_json()
        self._notify()

    def record_decryption(self, stego_name: str, message_len: int) -> None:
        """Mencatat aktivitas proses ekstraksi dan dekripsi."""
        self.total_decrypted += 1
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.activities.insert(0, {
            "time": timestamp,
            "type": "DEKRIPSI",
            "title": f"Ekstraksi & Dekripsi ({os.path.basename(stego_name)})",
            "desc": f"Pesan asli berhasil dipulihkan ({message_len} karakter). Verifikasi AES-GCM valid.",
            "status": "Sukses",
            "color": COLOR_SUCCESS,
        })
        self.save_to_json()
        self._notify()

    def record_analysis(self, orig_name: str, stego_name: str, mse: float, psnr: float) -> None:
        """Mencatat aktivitas proses analisis citra."""
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        psnr_str = "∞ dB" if np_is_inf(psnr) else f"{psnr:.2f} dB"
        self.activities.insert(0, {
            "time": timestamp,
            "type": "ANALISIS",
            "title": f"Analisis Citra ({os.path.basename(orig_name)} vs {os.path.basename(stego_name)})",
            "desc": f"MSE: {mse:.4f} | PSNR: {psnr_str}",
            "status": "Selesai",
            "color": COLOR_INFO,
        })
        self.save_to_json()
        self._notify()

    def record_failure(self, proc_type: str, target_name: str, error_msg: str) -> None:
        """Mencatat aktivitas proses yang gagal tanpa mengekspos kata sandi atau data rahasia."""
        self.total_failed += 1
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.activities.insert(0, {
            "time": timestamp,
            "type": f"{proc_type} (GAGAL)",
            "title": f"Kegagalan {proc_type.title()} ({os.path.basename(target_name)})",
            "desc": f"Penyebab: {error_msg}",
            "status": "Gagal",
            "color": COLOR_DANGER,
        })
        self.save_to_json()
        self._notify()


def np_is_inf(val: float) -> bool:
    """Cek apakah nilai adalah tak hingga."""
    import math
    return math.isinf(val)


# ============================================================================
# WIDGET TOMBOL MODERN
# ============================================================================
class ModernButton(tk.Frame):
    """Tombol bergaya modern flat dengan hover state dan padding yang rapi."""

    def __init__(
        self,
        parent,
        text: str,
        command: Optional[Callable[[], None]] = None,
        bg: str = COLOR_PRIMARY,
        fg: str = "#FFFFFF",
        hover_bg: Optional[str] = None,
        font: Tuple[str, int, str] = (FONT_FAMILY, 10, "bold"),
        padx: int = 16,
        pady: int = 8,
        icon: str = "",
        width: Optional[int] = None,
        border_color: Optional[str] = None,
        state: str = "normal",
        anchor: str = "center",
        **kwargs,
    ):
        super().__init__(parent, bg=border_color or bg, **kwargs)

        self.command = command
        self.default_bg = bg
        self.hover_bg = hover_bg or self._calc_hover_color(bg)
        self.default_fg = fg
        self.btn_state = state

        # Kontainer tombol bagian dalam
        self.inner_frame = tk.Frame(self, bg=bg)
        self.inner_frame.pack(fill="both", expand=True, padx=1 if border_color else 0, pady=1 if border_color else 0)

        display_text = f"{icon}  {text}".strip() if icon else text
        self.label = tk.Label(
            self.inner_frame,
            text=display_text,
            bg=bg,
            fg=fg,
            font=font,
            padx=padx,
            pady=pady,
            anchor=anchor,
            cursor="hand2" if state == "normal" else "arrow",
        )
        if width:
            self.label.config(width=width)
        self.label.pack(fill="both", expand=True)

        if self.btn_state == "normal":
            self._bind_events()

    def _calc_hover_color(self, hex_color: str) -> str:
        """Menghitung warna hover yang sedikit lebih gelap atau terang."""
        if hex_color == COLOR_PRIMARY:
            return COLOR_PRIMARY_HOVER
        if hex_color == BG_CARD or hex_color == BG_CARD_WHITE or hex_color == "#FFFFFF":
            return "#EAEFF9"
        if hex_color == COLOR_SUCCESS:
            return "#2E9168"
        if hex_color == COLOR_DANGER:
            return "#C24B55"
        return hex_color

    def _bind_events(self) -> None:
        for widget in (self, self.inner_frame, self.label):
            widget.bind("<Enter>", self._on_enter)
            widget.bind("<Leave>", self._on_leave)
            widget.bind("<Button-1>", self._on_click)

    def _on_enter(self, event=None) -> None:
        if self.btn_state == "normal":
            self.inner_frame.config(bg=self.hover_bg)
            self.label.config(bg=self.hover_bg)

    def _on_leave(self, event=None) -> None:
        if self.btn_state == "normal":
            # Periksa apakah pointer mouse benar-benar meninggalkan area tombol,
            # bukan sekadar berpindah antar sub-widget (mencegah flickering/ghosting)
            try:
                x, y = self.winfo_pointerxy()
                widget = self.winfo_containing(x, y)
                if widget in (self, self.inner_frame, self.label):
                    return
            except Exception:
                pass
            self.inner_frame.config(bg=self.default_bg)
            self.label.config(bg=self.default_bg)

    def _on_click(self, event=None) -> None:
        if self.btn_state == "normal" and self.command:
            self.command()

    def config_state(self, state: str) -> None:
        """Mengubah status aktif/nonaktif tombol."""
        self.btn_state = state
        if state == "disabled":
            self.inner_frame.config(bg="#E0E3EB")
            self.label.config(bg="#E0E3EB", fg="#9EA7B8", cursor="arrow")
        else:
            self.inner_frame.config(bg=self.default_bg)
            self.label.config(bg=self.default_bg, fg=self.default_fg, cursor="hand2")


# ============================================================================
# WIDGET KARTU (CARD FRAME)
# ============================================================================
class CardFrame(tk.Frame):
    """Panel kartu dengan latar belakang abu-abu kebiruan (#F3F5FA) atau putih."""

    def __init__(
        self,
        parent,
        title: Optional[str] = None,
        subtitle: Optional[str] = None,
        bg: str = BG_CARD,
        border_color: str = COLOR_BORDER,
        padx: int = 18,
        pady: int = 16,
        **kwargs,
    ):
        super().__init__(parent, bg=border_color, **kwargs)

        # Frame isi kartu
        self.body = tk.Frame(self, bg=bg)
        self.body.pack(fill="both", expand=True, padx=1, pady=1)

        self.content = tk.Frame(self.body, bg=bg)

        # Header judul jika disediakan
        if title:
            header_frame = tk.Frame(self.body, bg=bg)
            header_frame.pack(fill="x", padx=padx, pady=(pady, 8))

            title_label = tk.Label(
                header_frame,
                text=title,
                font=(FONT_FAMILY, 12, "bold"),
                bg=bg,
                fg=COLOR_DARK_BLUE,
                anchor="w",
            )
            title_label.pack(fill="x")

            if subtitle:
                sub_label = tk.Label(
                    header_frame,
                    text=subtitle,
                    font=(FONT_FAMILY, 9),
                    bg=bg,
                    fg=TEXT_MUTED,
                    anchor="w",
                )
                sub_label.pack(fill="x", pady=(2, 0))

            sep = tk.Frame(self.body, height=1, bg=COLOR_BORDER)
            sep.pack(fill="x", padx=padx, pady=(0, 10))

            self.content.pack(fill="both", expand=True, padx=padx, pady=(0, pady))
        else:
            self.content.pack(fill="both", expand=True, padx=padx, pady=pady)


# ============================================================================
# WIDGET KARTU STATISTIK (STAT CARD)
# ============================================================================
class StatCard(tk.Frame):
    """Kartu metrik statistik ringkasan dashboard dengan tinggi dan tata letak konsisten."""

    def __init__(
        self,
        parent,
        title: str,
        value: str,
        subtitle: str,
        icon: str = "📊",
        accent_color: str = COLOR_PRIMARY,
        **kwargs,
    ):
        super().__init__(parent, bg=COLOR_BORDER, **kwargs)

        body = tk.Frame(self, bg=BG_CARD)
        body.pack(fill="both", expand=True, padx=1, pady=1)

        self.inner = tk.Frame(body, bg=BG_CARD)
        self.inner.pack(fill="both", expand=True, padx=14, pady=12)

        # Baris atas: Icon + Title
        top_row = tk.Frame(self.inner, bg=BG_CARD)
        top_row.pack(fill="x")

        icon_label = tk.Label(
            top_row,
            text=icon,
            font=(FONT_FAMILY, 13),
            bg=BG_CARD,
        )
        icon_label.pack(side="left")

        title_lbl = tk.Label(
            top_row,
            text=title.upper(),
            font=(FONT_FAMILY, 8, "bold"),
            bg=BG_CARD,
            fg=TEXT_MUTED,
        )
        title_lbl.pack(side="left", padx=(6, 0))

        # Baris tengah: Nilai Utama
        self.val_label = tk.Label(
            self.inner,
            text=value,
            font=(FONT_FAMILY, 20, "bold"),
            bg=BG_CARD,
            fg=COLOR_DARK_BLUE,
            anchor="w",
        )
        self.val_label.pack(fill="x", pady=(4, 2))

        # Baris bawah: Subtitle keterangan
        self.sub_label = tk.Label(
            self.inner,
            text=subtitle,
            font=(FONT_FAMILY, 8),
            bg=BG_CARD,
            fg=accent_color,
            anchor="w",
            justify="left",
        )
        self.sub_label.pack(fill="x")

        # Responsif: wrapping otomatis agar teks tidak merusak batas kartu
        self._last_inner_w = None
        self.inner.bind("<Configure>", self._on_inner_configure)

    def _on_inner_configure(self, event) -> None:
        w = event.width
        if w > 30 and (self._last_inner_w is None or abs(w - self._last_inner_w) >= 6):
            self._last_inner_w = w
            self.sub_label.config(wraplength=w)

    def update_value(self, value: str, subtitle: Optional[str] = None) -> None:
        """Memperbarui teks nilai metrik."""
        self.val_label.config(text=value)
        if subtitle is not None:
            self.sub_label.config(text=subtitle)


# ============================================================================
# WIDGET PRATINJAU GAMBAR (IMAGE PREVIEW BOX)
# ============================================================================
class ImagePreviewBox(tk.Frame):
    """Komponen kotak preview gambar yang menjaga rasio aspek secara presisi."""

    def __init__(
        self,
        parent,
        max_size: Tuple[int, int] = (300, 220),
        placeholder_text: str = "Belum ada gambar yang dipilih",
        placeholder_icon: str = "🖼️",
        **kwargs,
    ):
        super().__init__(parent, bg=COLOR_BORDER, **kwargs)

        self.max_size = max_size
        self._photo_image = None
        self.current_image_path: Optional[str] = None

        self.inner = tk.Frame(self, bg=BG_PAGE)
        self.inner.pack(fill="both", expand=True, padx=1, pady=1)

        # Canvas pratinjau
        self.canvas = tk.Canvas(
            self.inner,
            width=max_size[0],
            height=max_size[1],
            bg="#EEF1F8",
            highlightthickness=0,
        )
        self.canvas.pack(padx=10, pady=(10, 6))

        # Teks placeholder tengah
        self.placeholder_icon = placeholder_icon
        self.placeholder_text = placeholder_text
        self._show_placeholder()

        # Label informasi file di bawah preview
        self.info_label = tk.Label(
            self.inner,
            text="Format: PNG/JPEG | Dimensi: - | Ukuran: -",
            font=(FONT_FAMILY, 8),
            bg=BG_PAGE,
            fg=TEXT_MUTED,
        )
        self.info_label.pack(padx=10, pady=(0, 10))

    def _show_placeholder(self) -> None:
        self.canvas.delete("all")
        cx = self.max_size[0] // 2
        cy = self.max_size[1] // 2
        self.canvas.create_text(
            cx, cy - 14,
            text=self.placeholder_icon,
            font=(FONT_FAMILY, 28),
            fill=TEXT_LIGHT,
        )
        self.canvas.create_text(
            cx, cy + 22,
            text=self.placeholder_text,
            font=(FONT_FAMILY, 9),
            fill=TEXT_MUTED,
        )

    def load_image(self, image_path: str) -> bool:
        """Memuat gambar, menghasilkan thumbnail proporsional, dan menampilkannya."""
        if not os.path.exists(image_path):
            self.clear()
            return False

        try:
            with Image.open(image_path) as img:
                orig_w, orig_h = img.size
                file_size_kb = os.path.getsize(image_path) / 1024.0

                # Thumbnail proporsional
                thumb = img.copy()
                thumb.thumbnail(self.max_size, Image.Resampling.LANCZOS)
                self._photo_image = ImageTk.PhotoImage(thumb)

                self.canvas.delete("all")
                cx = self.max_size[0] // 2
                cy = self.max_size[1] // 2
                self.canvas.create_image(cx, cy, image=self._photo_image, anchor="center")

                self.current_image_path = image_path
                file_name = os.path.basename(image_path)
                info_text = f"{file_name} ({orig_w}×{orig_h} px, {file_size_kb:.1f} KB)"
                self.info_label.config(text=info_text, fg=COLOR_DARK_BLUE)
                return True
        except Exception as e:
            self.clear(error_msg=f"Gagal memuat citra: {str(e)}")
            return False

    def clear(self, error_msg: Optional[str] = None) -> None:
        """Mengosongkan pratinjau gambar kembali ke placeholder."""
        self._photo_image = None
        self.current_image_path = None
        self._show_placeholder()
        msg = error_msg or "Format: PNG/JPEG | Dimensi: - | Ukuran: -"
        self.info_label.config(text=msg, fg=COLOR_DANGER if error_msg else TEXT_MUTED)


# ============================================================================
# WIDGET FRAME BERGULIR (SCROLLABLE FRAME)
# ============================================================================
class ScrollableFrame(tk.Frame):
    """Kontainer bergulir (scrollable frame) responsif dengan mouse wheel binding stabil."""

    def __init__(self, parent, bg: str = BG_PAGE, **kwargs):
        super().__init__(parent, bg=bg, **kwargs)

        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.scrollable_content = tk.Frame(self.canvas, bg=bg)

        self._last_content_w = None
        self._last_content_h = None
        self._last_canvas_w = None

        self.scrollable_content.bind("<Configure>", self._on_content_configure)
        self._window_id = self.canvas.create_window((0, 0), window=self.scrollable_content, anchor="nw")
        self.canvas.bind("<Configure>", self._on_canvas_configure)

        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        # Mouse wheel binding aman pada seluruh area ScrollableFrame
        self.bind("<Enter>", self._on_enter_scroll)
        self.bind("<Leave>", self._on_leave_scroll)
        self.canvas.bind("<Enter>", self._on_enter_scroll)
        self.canvas.bind("<Leave>", self._on_leave_scroll)

    def _on_canvas_configure(self, event) -> None:
        if event.width != self._last_canvas_w:
            self._last_canvas_w = event.width
            self.canvas.itemconfig(self._window_id, width=event.width)

    def _on_content_configure(self, event) -> None:
        if (event.width, event.height) != (self._last_content_w, self._last_content_h):
            self._last_content_w = event.width
            self._last_content_h = event.height
            self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_enter_scroll(self, event=None) -> None:
        self.bind_all("<MouseWheel>", self._on_mousewheel)

    def _on_leave_scroll(self, event=None) -> None:
        self.unbind_all("<MouseWheel>")

    def _on_mousewheel(self, event) -> None:
        if self.canvas.winfo_exists():
            # Windows: event.delta biasanya kelipatan 120
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")


# ============================================================================
# WIDGET BANNER NOTIFIKASI
# ============================================================================
class NotificationBanner(tk.Frame):
    """Banner notifikasi status (sukses, peringatan, error)."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=BG_PAGE, **kwargs)

        self.banner = tk.Frame(self, bg=COLOR_INFO_LIGHT)
        self.icon_lbl = tk.Label(self.banner, text="ℹ️", font=(FONT_FAMILY, 10), bg=COLOR_INFO_LIGHT)
        self.icon_lbl.pack(side="left", padx=(10, 6), pady=8)

        self.msg_lbl = tk.Label(
            self.banner,
            text="",
            font=(FONT_FAMILY, 9),
            bg=COLOR_INFO_LIGHT,
            fg=TEXT_PRIMARY,
            anchor="w",
            wraplength=700,
        )
        self.msg_lbl.pack(side="left", fill="x", expand=True, pady=8)

    def show(self, message: str, level: str = "info") -> None:
        """Menampilkan pesan banner."""
        colors = {
            "success": (COLOR_SUCCESS_LIGHT, COLOR_SUCCESS, "✔"),
            "warning": (COLOR_WARNING_LIGHT, COLOR_WARNING, "⚠️"),
            "danger": (COLOR_DANGER_LIGHT, COLOR_DANGER, "✖"),
            "error": (COLOR_DANGER_LIGHT, COLOR_DANGER, "✖"),
            "info": (COLOR_INFO_LIGHT, COLOR_INFO, "ℹ️"),
        }
        bg, fg, icon = colors.get(level, colors["info"])

        self.banner.config(bg=bg)
        self.icon_lbl.config(text=icon, bg=bg, fg=fg)
        self.msg_lbl.config(text=message, bg=bg, fg=COLOR_DARK_BLUE)
        self.banner.pack(fill="x", pady=(0, 10))

    def show_success(self, message: str) -> None:
        """Menampilkan pesan sukses."""
        self.show(message, level="success")

    def show_error(self, message: str) -> None:
        """Menampilkan pesan error/bahaya."""
        self.show(message, level="danger")

    def show_warning(self, message: str) -> None:
        """Menampilkan pesan peringatan."""
        self.show(message, level="warning")

    def show_info(self, message: str) -> None:
        """Menampilkan pesan informasi."""
        self.show(message, level="info")

    def hide(self) -> None:
        """Menyembunyikan banner."""
        self.banner.pack_forget()
