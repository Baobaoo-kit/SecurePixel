"""Modul Kriptografi AES-256-GCM dengan PBKDF2-HMAC-SHA256 untuk SecurePixel Desktop.

Format payload (52 byte header tetap + ciphertext variabel):
MAGIC (8 byte) + SALT (16 byte) + NONCE (12 byte) + TAG (16 byte) + CIPHERTEXT
"""

import hashlib
from typing import Union
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes

MAGIC: bytes = b"AESLSB1!"
PBKDF2_ITERATIONS: int = 200_000
KEY_SIZE: int = 32
SALT_SIZE: int = 16
NONCE_SIZE: int = 12
TAG_SIZE: int = 16
FIXED_HEADER_SIZE: int = len(MAGIC) + SALT_SIZE + NONCE_SIZE + TAG_SIZE  # 52 bytes


def encrypt_message(message: str, password: str) -> bytes:
    """Enkripsi pesan menggunakan AES-256-GCM dengan turunan kunci PBKDF2.

    Args:
        message (str): Pesan teks rahasia yang akan dienkripsi.
        password (str): Kata sandi kunci enkripsi.

    Returns:
        bytes: Payload terenkripsi dengan format:
               MAGIC (8 byte) + SALT (16 byte) + NONCE (12 byte) + TAG (16 byte) + CIPHERTEXT

    Raises:
        ValueError: Jika password kosong atau bertipe tidak valid.
        TypeError: Jika pesan bukan string.
    """
    if not isinstance(message, str):
        raise TypeError("Pesan harus berupa string teks (str).")
    if not isinstance(password, str) or not password:
        raise ValueError("Kata sandi tidak boleh kosong.")

    salt = get_random_bytes(SALT_SIZE)
    nonce = get_random_bytes(NONCE_SIZE)
    key = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS, KEY_SIZE)

    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    ciphertext, tag = cipher.encrypt_and_digest(message.encode("utf-8"))

    return MAGIC + salt + nonce + tag + ciphertext


def decrypt_message(payload: Union[bytes, bytearray], password: str) -> str:
    """Dekripsi payload dan verifikasi keutuhan data autentikasi AES-GCM.

    Args:
        payload (bytes): Data payload hasil enkripsi.
        password (str): Kata sandi kunci untuk proses dekripsi.

    Returns:
        str: Pesan teks asli jika verifikasi authentication tag berhasil.

    Raises:
        ValueError: Jika payload tidak valid (< 52 byte, magic marker tidak cocok,
                    password kosong, password salah, atau data dimodifikasi).
    """
    if not isinstance(payload, (bytes, bytearray)):
        raise ValueError("Payload tidak valid.")

    if len(payload) < FIXED_HEADER_SIZE or not payload.startswith(MAGIC):
        raise ValueError("Payload tidak valid.")

    if not isinstance(password, str) or not password:
        raise ValueError("Kata sandi tidak boleh kosong.")

    salt = payload[8:24]
    nonce = payload[24:36]
    tag = payload[36:52]
    ciphertext = payload[52:]

    key = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS, KEY_SIZE)
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)

    try:
        decrypted_bytes = cipher.decrypt_and_verify(ciphertext, tag)
        return decrypted_bytes.decode("utf-8")
    except (ValueError, KeyError) as e:
        raise ValueError("Dekripsi gagal: kata sandi salah atau payload rusak.") from e
    except UnicodeDecodeError as e:
        raise ValueError("Dekripsi gagal: hasil dekripsi bukan teks UTF-8 yang valid.") from e
