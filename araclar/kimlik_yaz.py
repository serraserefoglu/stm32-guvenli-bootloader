import os, subprocess, sys, zlib, hashlib
from cryptography.hazmat.primitives import serialization

BILGI = 0x200                  # kimlik kartının başı
SIHIRLI = 0x474C4231
BILGI_BOYUT = 80               # sihirli+boyut+crc+surum (16) + imza (64)
CRC_ALANI = BILGI + 8          # 0x208..0x20C
IMZA_ALANI = BILGI + 16        # 0x210..0x250

# Özel anahtar: bu script'in klasörüne göre ../anahtarlar/ozel_anahtar.pem
ANAHTAR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "..", "anahtarlar", "ozel_anahtar.pem")

elf = sys.argv[1]
bin_ = elf.replace(".elf", ".bin")
kimlik = elf.replace(".elf", "_kimlik.bin")

# 1) .bin üret (boşluklar flash gibi 0xFF)
subprocess.run(["arm-none-eabi-objcopy", "-O", "binary", "--gap-fill", "0xFF", elf, bin_], check=True)
veri = bytearray(open(bin_, "rb").read())

if int.from_bytes(veri[BILGI:BILGI + 4], "little") != SIHIRLI:
    sys.exit("Kimlik karti bulunamadi!")

# 2) boyut
veri[BILGI + 4:BILGI + 8] = len(veri).to_bytes(4, "little")

# 3) imza: crc ve imza alanları HARİÇ SHA-512 özeti, özeti Ed25519 ile imzala
ozet = hashlib.sha512()
ozet.update(veri[0:CRC_ALANI])
ozet.update(veri[CRC_ALANI + 4:IMZA_ALANI])
ozet.update(veri[IMZA_ALANI + 64:])

with open(ANAHTAR, "rb") as f:
    ozel = serialization.load_pem_private_key(f.read(), password=None)
imza = ozel.sign(ozet.digest())
veri[IMZA_ALANI:IMZA_ALANI + 64] = imza

# 4) CRC: sadece crc alanı hariç (imza DAHİL)
crc = zlib.crc32(veri[0:CRC_ALANI])
crc = zlib.crc32(veri[CRC_ALANI + 4:], crc)
veri[CRC_ALANI:CRC_ALANI + 4] = crc.to_bytes(4, "little")

# 5) .bin'e ve .elf'e yaz
open(bin_, "wb").write(veri)
open(kimlik, "wb").write(veri[BILGI:BILGI + BILGI_BOYUT])
subprocess.run(["arm-none-eabi-objcopy", "--update-section",
                f".uygulama_bilgi={kimlik}", elf], check=True)

print(f"Kimlik karti yazildi -> Boyut: {len(veri)}  CRC: 0x{crc:08X}  Imza: {imza[:4].hex()}...")