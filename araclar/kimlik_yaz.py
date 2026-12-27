import subprocess
import sys
import zlib

BILGI = 0x200
SIHIRLI = 0x474C4231
BILGI_BOYUT = 16          # sihirli + boyut + crc + surum

elf = sys.argv[1]                      # örnek: UYGULAMA.elf
bin_ = elf.replace(".elf", ".bin")     # aynı adla .bin
kimlik = elf.replace(".elf", "_kimlik.bin")

# 1. .elf'ten taze bir .bin üret
subprocess.run(["arm-none-eabi-objcopy", "-O", "binary", "--gap-fill", "0xFF", elf, bin_], check=True)

with open(bin_, "rb") as f:
    veri = bytearray(f.read())

# 2. sihirli sayı kontrolü
if int.from_bytes(veri[BILGI:BILGI + 4], "little") != SIHIRLI:
    sys.exit("Kimlik karti bulunamadi!")

# 3. boyutu yaz
veri[BILGI + 4:BILGI + 8] = len(veri).to_bytes(4, "little")

# 4. CRC: CRC alanı hariç, iki parça
crc = zlib.crc32(veri[0:BILGI + 8])
crc = zlib.crc32(veri[BILGI + 12:], crc)

# 5. CRC'yi yaz
veri[BILGI + 8:BILGI + 12] = crc.to_bytes(4, "little")

# 6. düzeltilmiş .bin'i kaydet
with open(bin_, "wb") as f:
    f.write(veri)

# 7. aynı 12 baytı .elf'teki kimlik kartı bölümüne de yaz
with open(kimlik, "wb") as f:
        f.write(veri[BILGI:BILGI + BILGI_BOYUT])
subprocess.run(["arm-none-eabi-objcopy",
                "--update-section", f".uygulama_bilgi={kimlik}", elf], check=True)

print(f"Kimlik karti yazildi -> Boyut: {len(veri)}  CRC: 0x{crc:08X}")