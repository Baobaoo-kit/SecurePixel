"""Pengujian Unit untuk Modul Kriptografi AES-256-GCM (core/crypto.py)."""

import pytest
from core.crypto import (
    encrypt_message,
    decrypt_message,
    MAGIC,
    FIXED_HEADER_SIZE,
    PBKDF2_ITERATIONS,
)


def test_encrypt_decrypt_success():
    """Uji enkripsi dan dekripsi pesan teks standar berhasil kembali identik."""
    pesan_awal = "Ini adalah pesan rahasia SecurePixel Desktop 2026."
    password = "KunciRahasiaSuperAman123!"

    payload = encrypt_message(pesan_awal, password)

    assert isinstance(payload, bytes)
    assert len(payload) >= FIXED_HEADER_SIZE
    assert payload.startswith(MAGIC)

    pesan_pulih = decrypt_message(payload, password)
    assert pesan_pulih == pesan_awal


def test_encrypt_random_salt_and_nonce():
    """Uji bahwa enkripsi berulang untuk pesan dan password yang sama menghasilkan payload berbeda."""
    pesan = "Kriptografi Ganda AES dan LSB"
    password = "PasswordSama123"

    payload1 = encrypt_message(pesan, password)
    payload2 = encrypt_message(pesan, password)

    assert payload1 != payload2
    # Salt (byte 8-24) dan Nonce (byte 24-36) harus berbeda
    assert payload1[8:24] != payload2[8:24]
    assert payload1[24:36] != payload2[24:36]

    # Keduanya tetap dapat didekripsi dengan password yang sama
    assert decrypt_message(payload1, password) == pesan
    assert decrypt_message(payload2, password) == pesan


def test_wrong_password_rejected():
    """Uji penolakan ketika password salah dimasukkan saat dekripsi."""
    pesan = "Pesan rahasia tingkat tinggi"
    password_benar = "KunciBenar!999"
    password_salah = "KunciSalah!999"

    payload = encrypt_message(pesan, password_benar)

    with pytest.raises(ValueError, match="Dekripsi gagal"):
        decrypt_message(payload, password_salah)


def test_empty_password_rejected():
    """Uji bahwa password kosong ditolak baik saat enkripsi maupun dekripsi."""
    with pytest.raises(ValueError, match="Kata sandi tidak boleh kosong"):
        encrypt_message("Halo", "")

    payload = encrypt_message("Halo", "ValidPass123")
    with pytest.raises(ValueError, match="Kata sandi tidak boleh kosong"):
        decrypt_message(payload, "")


def test_invalid_payload_length_rejected():
    """Uji bahwa payload dengan panjang kurang dari 52 byte ditolak."""
    payload_pendek = b"AESLSB1!" + b"\x00" * 20  # Total 28 byte (< 52)
    with pytest.raises(ValueError, match="Payload tidak valid"):
        decrypt_message(payload_pendek, "Password123")


def test_invalid_magic_rejected():
    """Uji bahwa payload tanpa MAGIC marker 'AESLSB1!' ditolak."""
    payload_palsu = b"BUKANMAG" + b"\x00" * 44 + b"CIPHERTEXT"
    with pytest.raises(ValueError, match="Payload tidak valid"):
        decrypt_message(payload_palsu, "Password123")


def test_tampered_ciphertext_rejected():
    """Uji bahwa modifikasi pada ciphertext menyebabkan verifikasi tag GCM gagal."""
    pesan = "Data otentik tidak boleh diubah"
    password = "IntegritasPassword"
    payload = bytearray(encrypt_message(pesan, password))

    # Ubah 1 byte pada ciphertext (setelah byte 52)
    payload[-1] ^= 0xFF

    with pytest.raises(ValueError, match="Dekripsi gagal"):
        decrypt_message(bytes(payload), password)


def test_tampered_tag_rejected():
    """Uji bahwa modifikasi pada authentication tag menyebabkan verifikasi gagal."""
    pesan = "Tes integritas tag autentikasi"
    password = "TagPassword"
    payload = bytearray(encrypt_message(pesan, password))

    # Ubah byte pada rentang tag (byte 36-51)
    payload[40] ^= 0xFF

    with pytest.raises(ValueError, match="Dekripsi gagal"):
        decrypt_message(bytes(payload), password)


def test_tampered_nonce_rejected():
    """Uji bahwa modifikasi pada nonce menyebabkan dekripsi gagal."""
    pesan = "Tes integritas nonce"
    password = "NoncePassword"
    payload = bytearray(encrypt_message(pesan, password))

    # Ubah byte pada rentang nonce (byte 24-35)
    payload[25] ^= 0xFF

    with pytest.raises(ValueError, match="Dekripsi gagal"):
        decrypt_message(bytes(payload), password)


def test_unicode_and_multilingual_messages():
    """Uji enkripsi dan pemulihan pesan berkarakter Unicode, emoji, dan multibyte."""
    pesan_unicode = (
        "Pengujian Karakter Khusus: 🔒🔑🛡️ "
        "Aksara Jawa: ꦲꦤꦕꦫꦏ, "
        "Hiragana: こんにちは世界, "
        "Arab: مرحباً بالعالم, "
        "Simbol Matematika: ∑(x_i - y_i)² ≤ ∞, "
        "Newline & Tab:\n\tBaris 2\n\tBaris 3"
    )
    password = "KataSandiUnikUnicode#2026"

    payload = encrypt_message(pesan_unicode, password)
    pesan_pulih = decrypt_message(payload, password)

    assert pesan_pulih == pesan_unicode


def test_empty_message():
    """Uji enkripsi dan dekripsi pesan string kosong."""
    pesan_kosong = ""
    password = "PasswordEmptyMessage"

    payload = encrypt_message(pesan_kosong, password)
    assert len(payload) == FIXED_HEADER_SIZE  # Ciphertext kosong

    pesan_pulih = decrypt_message(payload, password)
    assert pesan_pulih == ""


def test_large_message():
    """Uji enkripsi dan dekripsi pesan panjang (sekitar 50 KB teks)."""
    pesan_besar = "A" * 50_000 + "Akhir Pesan Panjang"
    password = "LargePasswordTest"

    payload = encrypt_message(pesan_besar, password)
    pesan_pulih = decrypt_message(payload, password)

    assert pesan_pulih == pesan_besar
    assert len(pesan_pulih) == len(pesan_besar)


def test_invalid_type_inputs():
    """Uji penolakan input tipe data yang tidak sesuai."""
    with pytest.raises(TypeError):
        encrypt_message(b"Bukan String", "pass")  # type: ignore

    with pytest.raises(ValueError):
        decrypt_message("BukanBytesPayload", "pass")  # type: ignore
