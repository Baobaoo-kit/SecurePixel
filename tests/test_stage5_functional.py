"""Script pengujian functional Tahap 5 — dijalankan dari source (bukan dari .exe)."""
import sys, os, tempfile, pathlib, json

# Tambahkan root project ke path agar modul core, ui, dan app_utils dapat ditemukan
_test_dir = os.path.dirname(os.path.abspath(__file__))
_project_root = os.path.dirname(_test_dir)
sys.path.insert(0, _project_root)

PASS = "[PASS]"
FAIL = "[FAIL]"
failed = []

def check(name, expr, msg=""):
    try:
        assert expr, msg
        print(f"  {PASS} {name}")
        return True
    except AssertionError as e:
        print(f"  {FAIL} {name}: {e}")
        failed.append(name)
        return False

print("=== Tahap 5 — Pengujian Functional Pre-Build ===\n")

# Test 1: app_utils path resolution
print("[TEST 1] app_utils path resolution")
from app_utils import get_app_dir, get_data_dir, get_stats_path
check("get_app_dir() exists", os.path.isdir(get_app_dir()))
check("get_data_dir() ends with 'data'", get_data_dir().endswith("data"))
check("get_stats_path() ends with '.json'", get_stats_path().endswith(".json"))
print()

# Test 2: AES roundtrip
print("[TEST 2] AES-256-GCM encrypt/decrypt roundtrip")
from core.crypto import encrypt_message, decrypt_message
payload = encrypt_message("Pesan Tahap 5 Packaging Test", "packaging_password_123")
result = decrypt_message(payload, "packaging_password_123")
check("AES decrypt result matches", result == "Pesan Tahap 5 Packaging Test")
print()

# Test 3: AES wrong password
print("[TEST 3] AES wrong password rejection")
try:
    decrypt_message(payload, "wrong_password")
    failed.append("Wrong password not rejected")
    print(f"  {FAIL} ValueError not raised")
except ValueError:
    print(f"  {PASS} ValueError raised correctly on wrong password")
print()

# Test 4: LSB embed/extract roundtrip
print("[TEST 4] LSB embed/extract roundtrip")
from core.steganography import embed_lsb, extract_lsb
import numpy as np
from PIL import Image

tmp = pathlib.Path(tempfile.mkdtemp())
img = Image.fromarray(np.random.randint(0, 256, (200, 200, 3), dtype=np.uint8))
orig = str(tmp / "orig.png")
stego = str(tmp / "stego.png")
img.save(orig)
info = embed_lsb(orig, payload, stego)
extracted = extract_lsb(stego)
decrypted = decrypt_message(extracted, "packaging_password_123")
check("LSB roundtrip message matches", decrypted == "Pesan Tahap 5 Packaging Test")
check("embed info has kapasitas_byte", "kapasitas_byte" in info)
check("embed info has digunakan_byte", "digunakan_byte" in info)
print(f"  Kapasitas: {info.get('kapasitas_byte')} B, Digunakan: {info.get('digunakan_byte')} B")
print()

# Test 5: Image dimensions preserved
print("[TEST 5] Dimensi gambar tetap terjaga setelah embedding")
orig_img = Image.open(orig)
stego_img = Image.open(stego)
check("Dimensions preserved", orig_img.size == stego_img.size, f"{orig_img.size} != {stego_img.size}")
print()

# Test 6: MSE dan PSNR
print("[TEST 6] MSE dan PSNR calculation")
from core.image_metrics import calculate_mse, calculate_psnr, calculate_metrics
mse = calculate_mse(orig, stego)
psnr = calculate_psnr(orig, stego)
metrics = calculate_metrics(orig, stego)
check("MSE > 0 setelah penyisipan", mse > 0)
check("PSNR > 0 dB", psnr > 0)
check("metrics dict has mse/psnr/dimensions", all(k in metrics for k in ("mse","psnr","dimensions")))
print(f"  MSE={mse:.4f}, PSNR={psnr:.2f} dB, Dimensi={metrics['dimensions']}")
print()

# Test 7: AppState storage_path correctness
print("[TEST 7] AppState storage_path resolusi benar")
from ui.components import AppState
state = AppState()
expected = get_stats_path()
check("storage_path matches get_stats_path()",
      os.path.abspath(state.storage_path) == os.path.abspath(expected),
      f"actual={state.storage_path}, expected={expected}")
print()

# Test 8: AppState persist
print("[TEST 8] AppState record_encryption persistence ke JSON")
enc_before = state.total_encrypted
state.record_encryption("test_cover.png", len(payload), info["kapasitas_byte"], mse, psnr)
state2 = AppState()
check("total_encrypted incremented after reload", state2.total_encrypted == enc_before + 1)
print()

# Test 9: Stats JSON no sensitive data
print("[TEST 9] JSON stats tidak menyimpan data sensitif")
with open(state.storage_path, "r", encoding="utf-8") as f:
    data = json.load(f)
forbidden = ["password", "plaintext", "secret", "private_key"]
found_sensitive = False
for activity in data.get("activities", []):
    for fv in activity.values():
        for word in forbidden:
            if word.lower() in str(fv).lower():
                found_sensitive = True
                print(f"  {FAIL} Sensitive keyword '{word}' in: {fv}")
if not found_sensitive:
    print(f"  {PASS} Tidak ada data sensitif di JSON")
print()

# Ringkasan
print("=" * 50)
if failed:
    print(f"  {len(failed)} pengujian GAGAL: {failed}")
    sys.exit(1)
else:
    print(f"  Semua pengujian functional LULUS (9/9)")
print("=" * 50)
