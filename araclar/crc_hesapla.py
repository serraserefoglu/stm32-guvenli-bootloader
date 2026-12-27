import sys
import zlib

yol = sys.argv[1]
with open(yol, "rb") as f:
    veri = f.read()

crc = zlib.crc32(veri)
print(f"Boyut: {len(veri)} bayt")
print(f"CRC:   0x{crc:08X}")