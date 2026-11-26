"""Pengujian Unit untuk Modul Analisis Citra MSE dan PSNR (core/image_metrics.py)."""

import math
import numpy as np
import pytest
from PIL import Image

from core.image_metrics import (
    calculate_mse,
    calculate_psnr,
    calculate_metrics,
    MAX_PIXEL,
)


def test_mse_manual_calculation_example():
    """Uji MSE sesuai contoh perhitungan manual di DESIGN.md:

    Piksel asli : 100, 102, 104, 106
    Piksel stego: 101, 102, 103, 106
    Selisih     :  -1,   0,   1,   0
    Kuadrat     :   1,   0,   1,   0
    MSE         : (1 + 0 + 1 + 0) / 4 = 0.5
    """
    # 4 piksel, masing-masing dengan nilai R=G=B sesuai contoh
    arr_asli = np.array([
        [[100, 100, 100], [102, 102, 102]],
        [[104, 104, 104], [106, 106, 106]]
    ], dtype=np.uint8)

    arr_stego = np.array([
        [[101, 101, 101], [102, 102, 102]],
        [[103, 103, 103], [106, 106, 106]]
    ], dtype=np.uint8)

    mse = calculate_mse(arr_asli, arr_stego)
    assert pytest.approx(mse, 1e-6) == 0.5


def test_psnr_manual_calculation_example():
    """Uji PSNR sesuai rumus matematika dari MSE = 0.5:

    PSNR = 10 * log10(255^2 / 0.5)
         = 10 * log10(130050)
         ≈ 51.1411 dB
    """
    arr_asli = np.array([
        [[100, 100, 100], [102, 102, 102]],
        [[104, 104, 104], [106, 106, 106]]
    ], dtype=np.uint8)

    arr_stego = np.array([
        [[101, 101, 101], [102, 102, 102]],
        [[103, 103, 103], [106, 106, 106]]
    ], dtype=np.uint8)

    expected_psnr = 10.0 * math.log10((255.0 ** 2) / 0.5)
    psnr = calculate_psnr(arr_asli, arr_stego)

    assert pytest.approx(psnr, 1e-4) == 51.1411
    assert pytest.approx(psnr, 1e-6) == expected_psnr


def test_identical_images_zero_mse_infinite_psnr(tmp_path):
    """Uji dua citra identik menghasilkan MSE = 0.0 dan PSNR = float('inf')."""
    img_path = str(tmp_path / "same.png")
    arr = np.random.randint(0, 256, size=(50, 50, 3), dtype=np.uint8)
    Image.fromarray(arr).save(img_path, format="PNG")

    mse = calculate_mse(img_path, img_path)
    psnr = calculate_psnr(img_path, img_path)

    assert mse == 0.0
    assert math.isinf(psnr)
    assert psnr > 0  # +infinity


def test_dimension_mismatch_rejected(tmp_path):
    """Uji bahwa citra dengan dimensi berbeda ditolak dengan ValueError."""
    path_a = str(tmp_path / "img_a.png")
    path_b = str(tmp_path / "img_b.png")

    Image.fromarray(np.zeros((50, 50, 3), dtype=np.uint8)).save(path_a, format="PNG")
    Image.fromarray(np.zeros((60, 50, 3), dtype=np.uint8)).save(path_b, format="PNG")

    with pytest.raises(ValueError, match="Dimensi citra asli dan citra stego tidak sama"):
        calculate_mse(path_a, path_b)

    with pytest.raises(ValueError, match="Dimensi citra asli dan citra stego tidak sama"):
        calculate_psnr(path_a, path_b)

    with pytest.raises(ValueError, match="Dimensi citra asli dan citra stego tidak sama"):
        calculate_metrics(path_a, path_b)


def test_calculate_metrics_dict_output(tmp_path):
    """Uji fungsi calculate_metrics mengembalikan dictionary lengkap dengan dimensi."""
    path_1 = str(tmp_path / "c1.png")
    path_2 = str(tmp_path / "c2.png")

    arr1 = np.ones((40, 60, 3), dtype=np.uint8) * 100
    arr2 = np.ones((40, 60, 3), dtype=np.uint8) * 102  # Selisih 2, kuadrat 4

    Image.fromarray(arr1).save(path_1, format="PNG")
    Image.fromarray(arr2).save(path_2, format="PNG")

    res = calculate_metrics(path_1, path_2)

    assert "mse" in res
    assert "psnr" in res
    assert "dimensions" in res

    assert pytest.approx(res["mse"], 1e-6) == 4.0
    expected_psnr = 10.0 * math.log10((255.0 ** 2) / 4.0)
    assert pytest.approx(res["psnr"], 1e-6) == expected_psnr
    assert res["dimensions"] == (60, 40)  # (width, height)


def test_metrics_file_not_found():
    """Uji error jika file citra tidak ada."""
    with pytest.raises(FileNotFoundError):
        calculate_mse("tidak_ada_1.png", "tidak_ada_2.png")


def test_metrics_corrupt_file(tmp_path):
    """Uji error jika file citra rusak."""
    good_img = str(tmp_path / "good.png")
    Image.fromarray(np.zeros((10, 10, 3), dtype=np.uint8)).save(good_img)

    bad_img = str(tmp_path / "bad.png")
    with open(bad_img, "wb") as f:
        f.write(b"Bukan format citra")

    with pytest.raises(ValueError):
        calculate_mse(good_img, bad_img)
