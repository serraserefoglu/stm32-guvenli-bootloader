import socket, sys, zlib

KART_IP = "192.168.2.200"
PORT = 5000

# 1) Dosya yolu verilmediyse nasıl kullanılacağını söyle ve çık
if len(sys.argv) < 2:
    print("Kullanim: python araclar/gonder.py <dosya.bin>")
    sys.exit(1)

yol = sys.argv[1]

# 2) Dosyayı ikili (binary) modda oku
with open(yol, "rb") as f:
    veri = f.read()

# 3) Boyutu ve CRC'yi yazdır
print(f"Dosya : {yol}")
print(f"Boyut : {len(veri)} bayt")
print(f"CRC   : 0x{zlib.crc32(veri):08X}")

# 4) Karta bağlan, hepsini gönder, kapat
print(f"{KART_IP}:{PORT} adresine baglaniliyor...")
s = socket.create_connection((KART_IP, PORT), timeout=10)
s.sendall(veri)
s.close()

# 5) Bitti
print("Gonderildi")