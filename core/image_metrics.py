"""Modul Metrik Kualitas Citra: MSE dan PSNR untuk SecurePixel Desktop.

Menghitung:
1. Mean Squared Error (MSE):
   MSE = (1/N) * sum((I_i - K_i)^2)
   dihitung pada seluruh kanal RGB citra tipe float64.

2. Peak Signal-to-Noise Ratio (PSNR):
   PSNR = 10 * log10(255^2 / MSE)
   Jika MSE = 0, PSNR adalah tak terhingga (float("inf")).
"""

from typing import Dict, Tuple, Union
import numpy as np
from PIL import Image, UnidentifiedImageError

MAX_PIXEL: float = 255.0


def _load_image_as_rgb_float64(image_input: Union[str, np.ndarray, Image.Image]) -> np.ndarray:
    """Memuat citra dan mengonversinya menjadi array NumPy float64 mode RGB.

    Args:
        image_input: Path file string, objek PIL.Image, atau array NumPy.

    Returns:
        np.ndarray: Array dimensi (tinggi, lebar, 3) bertipe float64.
    """
    if isinstance(image_input, str):
        try:
            with Image.open(image_input) as img:
                return np.array(img.convert("RGB"), dtype=np.float64)
        except FileNotFoundError:
            raise FileNotFoundError(f"File citra tidak ditemukan: {image_input}")
        except (UnidentifiedImageError, OSError) as e:
            raise ValueError(f"File citra rusak atau tidak valid: {image_input}") from e
    elif isinstance(image_input, Image.Image):
        return np.array(image_input.convert("RGB"), dtype=np.float64)
    elif isinstance(image_input, np.ndarray):
        arr = np.asarray(image_input, dtype=np.float64)
        if arr.ndim == 2:
            # Grayscale ke 3 channel RGB jika perlu
            arr = np.stack([arr, arr, arr], axis=-1)
        elif arr.ndim == 3 and arr.shape[2] == 4:
            # RGBA ke RGB (buang alpha)
            arr = arr[:, :, :3]
        return arr
    else:
        raise TypeError(
            f"Tipe input citra tidak didukung: {type(image_input)}. "
            f"Gunakan string path, PIL.Image, atau numpy.ndarray."
        )


def calculate_mse(
    image_1: Union[str, np.ndarray, Image.Image],
    image_2: Union[str, np.ndarray, Image.Image]
) -> float:
    """Menghitung Mean Squared Error (MSE) antara dua citra RGB.

    Args:
        image_1: Path citra asli / cover atau objek citra.
        image_2: Path citra stego / uji atau objek citra.

    Returns:
        float: Nilai MSE sebagai float64.

    Raises:
        ValueError: Jika dimensi kedua citra berbeda atau citra rusak.
        FileNotFoundError: Jika file citra tidak ditemukan.
    """
    arr1 = _load_image_as_rgb_float64(image_1)
    arr2 = _load_image_as_rgb_float64(image_2)

    if arr1.shape != arr2.shape:
        raise ValueError("Dimensi citra asli dan citra stego tidak sama.")

    selisih = arr1 - arr2
    mse = float(np.mean(selisih ** 2))
    return mse


def calculate_psnr(
    image_1: Union[str, np.ndarray, Image.Image],
    image_2: Union[str, np.ndarray, Image.Image]
) -> float:
    """Menghitung Peak Signal-to-Noise Ratio (PSNR) antara dua citra RGB dalam satuan dB.

    Rumus: PSNR = 10 * log10(255^2 / MSE)
    Jika MSE == 0, mengembalikan float('inf').

    Args:
        image_1: Path citra asli / cover atau objek citra.
        image_2: Path citra stego / uji atau objek citra.

    Returns:
        float: Nilai PSNR (dB). Bernilai float('inf') jika citra identik (MSE = 0).

    Raises:
        ValueError: Jika dimensi kedua citra berbeda atau citra rusak.
        FileNotFoundError: Jika file citra tidak ditemukan.
    """
    mse = calculate_mse(image_1, image_2)
    if mse == 0.0:
        return float("inf")
    psnr = float(10.0 * np.log10((MAX_PIXEL ** 2) / mse))
    return psnr


def calculate_metrics(
    image_1: Union[str, np.ndarray, Image.Image],
    image_2: Union[str, np.ndarray, Image.Image]
) -> Dict[str, Union[float, Tuple[int, int]]]:
    """Menghitung metrik lengkap (MSE dan PSNR) dan mengembalikan informasi dimensi.

    Args:
        image_1: Path citra asli atau objek citra.
        image_2: Path citra stego atau objek citra.

    Returns:
        dict: Hasil metrik berisi:
              - 'mse': float
              - 'psnr': float
              - 'dimensions': (width, height)
    """
    arr1 = _load_image_as_rgb_float64(image_1)
    arr2 = _load_image_as_rgb_float64(image_2)

    if arr1.shape != arr2.shape:
        raise ValueError("Dimensi citra asli dan citra stego tidak sama.")

    selisih = arr1 - arr2
    mse = float(np.mean(selisih ** 2))

    if mse == 0.0:
        psnr = float("inf")
    else:
        psnr = float(10.0 * np.log10((MAX_PIXEL ** 2) / mse))

    height, width = arr1.shape[:2]
    return {
        "mse": mse,
        "psnr": psnr,
        "dimensions": (width, height)
    }
