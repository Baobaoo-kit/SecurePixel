"""Utilitas path resolusi untuk SecurePixel Desktop.

Modul ini menyediakan fungsi get_app_dir() yang mengembalikan direktori
aplikasi yang dapat ditulis, baik saat berjalan dari source maupun dari
executable PyInstaller.

Aturan:
- Saat berjalan dari source  : direktori yang berisi app.py (project root).
- Saat berjalan dari .exe    : direktori yang sama dengan lokasi .exe
  (bukan sys._MEIPASS yang bersifat sementara/read-only).

Data pengguna (statistik JSON, dll.) selalu disimpan di get_app_dir()/data/
sehingga tidak hilang setelah restart atau update.
"""

import os
import sys


def get_app_dir() -> str:
    """Mengembalikan direktori root aplikasi yang dapat ditulis.

    Returns:
        str: Path absolut direktori root aplikasi.
    """
    if getattr(sys, "frozen", False):
        # Berjalan sebagai executable PyInstaller
        return os.path.dirname(sys.executable)
    else:
        # Berjalan dari source code
        return os.path.dirname(os.path.abspath(__file__))


def get_data_dir() -> str:
    """Mengembalikan direktori 'data/' untuk penyimpanan file pengguna.

    Returns:
        str: Path absolut folder data.
    """
    data_dir = os.path.join(get_app_dir(), "data")
    os.makedirs(data_dir, exist_ok=True)
    return data_dir


def get_stats_path() -> str:
    """Mengembalikan path lengkap file statistik JSON aplikasi.

    Returns:
        str: Path absolut file securepixel_stats.json.
    """
    return os.path.join(get_data_dir(), "securepixel_stats.json")
