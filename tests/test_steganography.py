"""Pengujian Unit untuk Modul Steganografi LSB (core/steganography.py)."""

import os
import struct
import numpy as np
import pytest
from PIL import Image

from core.steganography import (
    embed_lsb,
    extract_lsb,
    get_image_capacity,
    HEADER_BYTES,
)


@pytest.fixture
def sample_cover_png(tmp_path):
    """Fixture membuat citra cover PNG RGB 100x100 piksel."""
    img_path = str(tmp_path / "cover_100x100.png")
    # Buat gradien sintetis agar piksel bervariasi
    arr = np.zeros((100, 100, 3), dtype=np.uint8)
    for i in range(100):
        for j in range(100):
            arr[i, j] = [i * 2 % 256, j * 2 % 256, (i + j) % 256]
    Image.fromarray(arr, mode="RGB").save(img_path, format="PNG")
    return img_path


@pytest.fixture
def sample_cover_jpeg(tmp_path):
    """Fixture membuat citra cover JPEG RGB 80x80 piksel."""
    img_path = str(tmp_path / "cover_80x80.jpg")
    arr = np.random.randint(0, 256, size=(80, 80, 3), dtype=np.uint8)
    Image.fromarray(arr, mode="RGB").save(img_path, format="JPEG")
    return img_path


def test_embed_and_extract_success(sample_cover_png, tmp_path):
    """Uji penyisipan dan ekstraksi payload biner berhasil identik byte-for-byte."""
    stego_out = str(tmp_path / "stego_output.png")
    test_payload = b"Hello, SecurePixel LSB Embedding! 1234567890 \x00\xFF\xAA\x55"

    summary = embed_lsb(sample_cover_png, test_payload, stego_out)

    assert os.path.exists(stego_out)
    assert summary["digunakan_byte"] == len(test_payload)
    # 100 * 100 * 3 = 30.000 byte kanal, 30000 // 8 - 4 = 3746 byte
    assert summary["kapasitas_byte"] == (100 * 100 * 3 // 8) - 4

    extracted_payload = extract_lsb(stego_out)
    assert extracted_payload == test_payload


def test_stego_image_format_is_png(sample_cover_png, tmp_path):
    """Uji bahwa keluaran citra stego selalu disimpan dalam format PNG asli."""
    stego_out = str(tmp_path / "stego_result.png")
    embed_lsb(sample_cover_png, b"TestFormatPNG", stego_out)

    with Image.open(stego_out) as img:
        assert img.format == "PNG"


def test_dimensions_preserved(sample_cover_png, tmp_path):
    """Uji bahwa dimensi citra stego sama persis dengan citra cover asli."""
    stego_out = str(tmp_path / "stego_dim.png")
    embed_lsb(sample_cover_png, b"DimensionCheckPayload", stego_out)

    with Image.open(sample_cover_png) as orig, Image.open(stego_out) as stego:
        assert orig.size == stego.size
        assert orig.size == (100, 100)


def test_embed_from_jpeg_saves_as_png(sample_cover_jpeg, tmp_path):
    """Uji bahwa cover format JPEG dapat diproses dan hasilnya tersimpan sebagai PNG."""
    stego_out = str(tmp_path / "stego_from_jpeg.png")
    test_payload = b"PayloadDariCoverJPEG"

    summary = embed_lsb(sample_cover_jpeg, test_payload, stego_out)
    assert summary["digunakan_byte"] == len(test_payload)

    with Image.open(stego_out) as img:
        assert img.format == "PNG"
        assert img.size == (80, 80)

    extracted = extract_lsb(stego_out)
    assert extracted == test_payload


def test_image_too_small_rejected(tmp_path):
    """Uji bahwa citra dengan kapasitas lebih kecil dari ukuran payload ditolak."""
    # Buat citra sangat kecil: 2x2 piksel = 12 nilai kanal = 12 bit total.
    # Kapasitas = (12 // 8) - 4 = -3 byte (tidak cukup bahkan untuk header 4 byte).
    tiny_path = str(tmp_path / "tiny.png")
    arr = np.zeros((2, 2, 3), dtype=np.uint8)
    Image.fromarray(arr).save(tiny_path, format="PNG")

    payload = b"SatuDuaTiga"  # 11 byte
    with pytest.raises(ValueError, match="Gambar terlalu kecil"):
        embed_lsb(tiny_path, payload, str(tmp_path / "fail.png"))


def test_exact_capacity_boundary(tmp_path):
    """Uji batas kapasitas maksimum tepat berhasil, dan 1 byte melebihi ditolak."""
    # Citra 8x8 piksel = 64 piksel * 3 kanal = 192 byte kanal.
    # Kapasitas maksimum = (192 // 8) - 4 = 24 - 4 = 20 byte.
    box_path = str(tmp_path / "box_8x8.png")
    arr = np.zeros((8, 8, 3), dtype=np.uint8)
    Image.fromarray(arr).save(box_path, format="PNG")

    cap = get_image_capacity(box_path)
    assert cap == 20

    # 1. Tepat pada kapasitas maksimum: harus berhasil
    exact_payload = b"X" * 20
    stego_exact = str(tmp_path / "stego_exact.png")
    res = embed_lsb(box_path, exact_payload, stego_exact)
    assert res["digunakan_byte"] == 20
    assert extract_lsb(stego_exact) == exact_payload

    # 2. Satu byte lebih besar: harus ditolak
    overflow_payload = b"X" * 21
    with pytest.raises(ValueError, match="Gambar terlalu kecil"):
        embed_lsb(box_path, overflow_payload, str(tmp_path / "overflow.png"))


def test_extract_invalid_stego_corrupted_header(tmp_path):
    """Uji bahwa citra biasa yang bukan stego (header panjang tidak masuk akal) ditolak."""
    # Buat citra 10x10 tanpa payload, lalu paksakan header 32 bit menunjuk ke panjang raksasa
    corrupt_path = str(tmp_path / "corrupt_stego.png")
    arr = np.zeros((10, 10, 3), dtype=np.uint8)
    flat = arr.ravel()

    # Tulis panjang 999.999 byte ke 32 bit pertama
    bad_header = struct.pack(">I", 999_999)
    bad_bits = np.unpackbits(np.frombuffer(bad_header, dtype=np.uint8))
    flat[:32] = (flat[:32] & 0xFE) | bad_bits

    Image.fromarray(arr).save(corrupt_path, format="PNG")

    with pytest.raises(ValueError, match="Data stego rusak atau tidak valid"):
        extract_lsb(corrupt_path)


def test_nonexistent_and_corrupt_files(tmp_path):
    """Uji penanganan file yang tidak ada atau file bukan citra."""
    with pytest.raises(FileNotFoundError):
        embed_lsb("file_palsu_tidak_ada.png", b"Payload", str(tmp_path / "out.png"))

    with pytest.raises(FileNotFoundError):
        extract_lsb("file_palsu_tidak_ada.png")

    corrupt_file = str(tmp_path / "bukan_gambar.png")
    with open(corrupt_file, "wb") as f:
        f.write(b"Ini bukan file gambar PNG atau JPEG sama sekali.")

    with pytest.raises(ValueError):
        embed_lsb(corrupt_file, b"Payload", str(tmp_path / "out.png"))

    with pytest.raises(ValueError):
        extract_lsb(corrupt_file)


def test_invalid_payload_type(sample_cover_png, tmp_path):
    """Uji bahwa payload non-bytes (misalnya string) ditolak."""
    with pytest.raises(TypeError, match="Payload harus berupa data biner"):
        embed_lsb(sample_cover_png, "BukanBytesString", str(tmp_path / "out.png"))  # type: ignore
