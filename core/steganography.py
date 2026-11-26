"""Modul Steganografi LSB (Least Significant Bit) untuk SecurePixel Desktop.

Menyisipkan dan mengekstrak payload biner ke dalam/dari kanal RGB citra
menggunakan metode LSB dengan header panjang 4-byte unsigned big-endian.
Format keluaran stego diwajibkan PNG tanpa kompresi lossy.
"""

import os
import struct
from typing import Dict, Union
import numpy as np
from PIL import Image, UnidentifiedImageError

HEADER_BYTES: int = 4
HEADER_BITS: int = HEADER_BYTES * 8  # 32 bit


def get_image_capacity(image_path: str) -> int:
    """Menghitung kapasitas maksimum payload (dalam byte) yang dapat ditampung citra.

    Rumus: floor((lebar * tinggi * 3) / 8) - 4 byte header.

    Args:
        image_path (str): Jalur ke file citra cover.

    Returns:
        int: Kapasitas maksimum dalam byte (bisa 0 atau negatif jika terlalu kecil).

    Raises:
        FileNotFoundError: Jika file citra tidak ditemukan.
        ValueError: Jika file citra rusak atau tidak dapat dibaca.
    """
    try:
        with Image.open(image_path) as img:
            width, height = img.size
            total_channels = width * height * 3
            return (total_channels // 8) - HEADER_BYTES
    except FileNotFoundError:
        raise FileNotFoundError(f"File citra tidak ditemukan: {image_path}")
    except (UnidentifiedImageError, OSError) as e:
        raise ValueError(f"File citra rusak atau tidak valid: {image_path}") from e


def embed_lsb(input_image_path: str, payload: Union[bytes, bytearray], output_image_path: str) -> Dict[str, int]:
    """Menyisipkan payload biner ke dalam bit LSB kanal RGB citra.

    Alur:
    1. Membuka citra dan mengonversi ke RGB.
    2. Mengubah piksel menjadi array NumPy uint8 dan meratakan kanal RGB.
    3. Membentuk data: 4-byte big-endian panjang payload + payload.
    4. Mengurai data menjadi bit biner dengan np.unpackbits.
    5. Validasi kapasitas citra sebelum modifikasi piksel.
    6. Menyisipkan bit dengan operasi (flat[:bits.size] & 0xFE) | bits.
    7. Menyimpan citra hasil sebagai file PNG.

    Args:
        input_image_path (str): Jalur file citra cover (PNG / JPEG / format citra lain).
        payload (bytes): Data biner terenkripsi yang akan disisipkan.
        output_image_path (str): Jalur penyimpanan citra stego keluaran (harus format PNG).

    Returns:
        dict: Informasi kapasitas citra, berisi:
              - "kapasitas_byte": Kapasitas maksimum payload yang dapat ditampung.
              - "digunakan_byte": Ukuran payload yang disisipkan.

    Raises:
        TypeError: Jika payload bukan bytes atau bytearray.
        FileNotFoundError: Jika input_image_path tidak ditemukan.
        ValueError: Jika citra rusak atau ukuran payload melebihi kapasitas citra.
    """
    if not isinstance(payload, (bytes, bytearray)):
        raise TypeError("Payload harus berupa data biner (bytes atau bytearray).")

    try:
        with Image.open(input_image_path) as img_raw:
            img = img_raw.convert("RGB")
    except FileNotFoundError:
        raise FileNotFoundError(f"File citra cover tidak ditemukan: {input_image_path}")
    except (UnidentifiedImageError, OSError) as e:
        raise ValueError(f"File citra rusak atau tidak dapat dibaca: {input_image_path}") from e

    pixels = np.array(img, dtype=np.uint8)
    flat = pixels.ravel()

    # Bentuk data: header 4 byte big-endian (panjang payload) + payload
    data = struct.pack(">I", len(payload)) + bytes(payload)
    bits = np.unpackbits(np.frombuffer(data, dtype=np.uint8))

    max_capacity_bytes = (flat.size // 8) - HEADER_BYTES
    if bits.size > flat.size:
        raise ValueError(
            f"Gambar terlalu kecil. Maksimum: {max_capacity_bytes} byte."
        )

    # Sisipkan bit ke LSB
    flat[:bits.size] = (flat[:bits.size] & 0xFE) | bits

    # Pastikan direktori output tersedia
    out_dir = os.path.dirname(output_image_path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)

    # Simpan sebagai citra PNG
    stego_img = Image.fromarray(pixels)
    stego_img.save(output_image_path, format="PNG")

    return {
        "kapasitas_byte": max_capacity_bytes,
        "digunakan_byte": len(payload)
    }


def extract_lsb(stego_image_path: str) -> bytes:
    """Mengekstrak payload dari bit LSB citra stego.

    Alur:
    1. Membuka citra stego dan mengonversi ke RGB.
    2. Membaca 32 bit pertama LSB sebagai header panjang payload.
    3. Mengonversi header 4-byte big-endian menjadi integer panjang payload.
    4. Validasi keabsahan panjang payload terhadap ukuran citra stego.
    5. Mengekstrak bit payload dan merangkainya kembali menjadi bytes.

    Args:
        stego_image_path (str): Jalur ke file citra stego PNG.

    Returns:
        bytes: Data payload yang berhasil diekstrak.

    Raises:
        FileNotFoundError: Jika stego_image_path tidak ditemukan.
        ValueError: Jika citra rusak atau data stego tidak valid/melebihi batas.
    """
    try:
        with Image.open(stego_image_path) as img_raw:
            img = img_raw.convert("RGB")
    except FileNotFoundError:
        raise FileNotFoundError(f"File citra stego tidak ditemukan: {stego_image_path}")
    except (UnidentifiedImageError, OSError) as e:
        raise ValueError(f"File citra stego rusak atau tidak dapat dibaca: {stego_image_path}") from e

    flat = np.array(img, dtype=np.uint8).ravel()

    if flat.size < HEADER_BITS:
        raise ValueError("Data stego rusak atau tidak valid.")

    header_bits = flat[:HEADER_BITS] & 1
    payload_len = struct.unpack(">I", np.packbits(header_bits).tobytes())[0]

    total_required_bits = HEADER_BITS + (payload_len * 8)
    if total_required_bits > flat.size:
        raise ValueError("Data stego rusak atau tidak valid.")

    payload_bits = flat[HEADER_BITS:total_required_bits] & 1
    return np.packbits(payload_bits).tobytes()
