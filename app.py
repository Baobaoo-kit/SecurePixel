"""Entry point utama untuk aplikasi SecurePixel Desktop.

Menginisialisasi pengaturan DPI scaling Windows, runtime Tkinter,
jendela utama aplikasi MainWindow, dan siklus event loop.
"""

import sys
import tkinter as tk
from ui.main_window import MainWindow


def enable_windows_dpi_awareness() -> None:
    """Mengaktifkan dukungan High-DPI pada Windows agar tampilan tajam dan tidak kabur."""
    if sys.platform == "win32":
        try:
            import ctypes
            # Shcore SetProcessDpiAwareness: 1 = PROCESS_SYSTEM_DPI_AWARE, 2 = PROCESS_PER_MONITOR_DPI_AWARE
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            try:
                import ctypes
                ctypes.windll.user32.SetProcessDPIAware()
            except Exception:
                pass


def main() -> None:
    """Fungsi inisialisasi dan eksekusi utama SecurePixel Desktop."""
    enable_windows_dpi_awareness()

    root = tk.Tk()

    # Konfigurasi dasar jendela root
    root.title("SecurePixel Desktop")

    # Inisialisasi jendela antarmuka utama
    app = MainWindow(root)

    # Jalankan event loop GUI
    root.mainloop()


if __name__ == "__main__":
    main()
