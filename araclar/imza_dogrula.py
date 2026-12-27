import sys, hashlib
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.exceptions import InvalidSignature

BILGI = 0x200
CRC_ALANI = BILGI + 8
IMZA_ALANI = BILGI + 16

# Bootloader'a gömeceğimiz açık anahtarın aynısı
ACIK_ANAHTAR = bytes([
    0x7B, 0xAD, 0x40, 0x1A, 0x4C, 0x4E, 0xDC, 0xA3, 0xC6, 0xCD, 0x21, 0xE5, 0xAE, 0x7C, 0xBD, 0xFB,
    0x4C, 0xF2, 0x6D, 0xB9, 0x28, 0xE3, 0x76, 0x03, 0xA4, 0x06, 0xDF, 0xF4, 0x6A, 0x21, 0x32, 0x0E,
])

veri = open(sys.argv[1], "rb").read()

ozet = hashlib.sha512()
ozet.update(veri[0:CRC_ALANI])
ozet.update(veri[CRC_ALANI + 4:IMZA_ALANI])
ozet.update(veri[IMZA_ALANI + 64:])

imza = veri[IMZA_ALANI:IMZA_ALANI + 64]

try:
    Ed25519PublicKey.from_public_bytes(ACIK_ANAHTAR).verify(imza, ozet.digest())
    print("IMZA DOGRU")
except InvalidSignature:
    print("IMZA HATALI")