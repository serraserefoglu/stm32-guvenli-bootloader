import os
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization

os.makedirs("anahtarlar", exist_ok=True)
yol = "anahtarlar/ozel_anahtar.pem"

if os.path.exists(yol):
    print("Anahtar zaten var, uzerine yazilmadi:", yol)
    raise SystemExit(1)

ozel = Ed25519PrivateKey.generate()
with open(yol, "wb") as f:
    f.write(ozel.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption()))

acik = ozel.public_key().public_bytes(
    serialization.Encoding.Raw, serialization.PublicFormat.Raw)

print("Ozel anahtar yazildi:", yol)
print("Acik anahtar (C dizisi):")
print("static const uint8_t ACIK_ANAHTAR[32] = {")
print("    " + ", ".join(f"0x{b:02X}" for b in acik))
print("};")