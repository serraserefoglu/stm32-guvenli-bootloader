# STM32 Güvenli Bootloader

NUCLEO-F767ZI (STM32F767) için yazdığım bootloader. Uygulamayı açılışta CRC ve
Ed25519 imzasıyla doğrular, A/B yuvalarıyla Ethernet üzerinden güncellenir,
yeni sürüm açılamazsa deneme sayacı ve watchdog ile önceki sürüme döner.

## Özellikler

- **A/B yuvaları:** Güncelleme her zaman çalışan sürüme değil diğer yuvaya yazılır.
- **Doğrulama:** Sihirli sayı → boyut → CRC-32 → Ed25519 imza. Biri tutmazsa yuva çalıştırılmaz.
- **Geri dönüş:** Yeni sürüm 3 denemede "çalışıyorum" onayı veremezse önceki sürüme dönülür.
  Kilitlenen sürümü IWDG resetler.
- **Ethernet'ten güncelleme:** LwIP (RTOS'suz, raw API), TCP port 5000.
- **Kendini kurtarma:** Geçerli uygulama kalmazsa güncelleme modu kendiliğinden açılır.

## Flash haritası (tek bank, 2 MB)

| Sektör | Başlangıç | Boyut | Kime ait |
|---|---|---|---|
| 0–3 | 0x08000000 | 4 × 32 KB | Bootloader (128 KB, ~92 KB kullanılıyor) |
| 4 | 0x08020000 | 128 KB | Yuva A |
| 5 | 0x08040000 | 256 KB | Yuva A |
| 6 | 0x08080000 | 256 KB | Yuva B |
| 7 | 0x080C0000 | 256 KB | Yuva B |

- **Yuva A:** 0x08020000, 384 KB
- **Yuva B:** 0x08080000, 512 KB

## Kimlik kartı

Her uygulamanın 0x200 adresinde 80 baytlık bir kimlik kartı var. Derlemeden sonra
`araclar/kimlik_yaz.py` doldurur.

| Adres | Alan | Boyut | Açıklama |
|---|---|---|---|
| 0x200 | sihirli | 4 | 0x474C4231 ("GLB1") |
| 0x204 | boyut | 4 | Dosya boyutu |
| 0x208 | crc | 4 | CRC-32, crc alanı hariç tüm dosya |
| 0x20C | surum | 4 | Sürüm numarası |
| 0x210 | imza | 64 | Ed25519; crc ve imza alanları hariç dosyanın SHA-512 özeti imzalanır |

Önce imza atılır, sonra CRC hesaplanır (CRC imzayı da kapsar).

## Açılış akışı

1. USER butonu basılıysa → güncelleme modu.
2. İki yuva da doğrulanır (sihirli, boyut, CRC, imza).
3. Geçerli olanlardan sürümü yüksek olan seçilir.
4. Sürüm daha önce onay verdiyse (RTC BKP1R) doğrudan açılır.
5. Onaysızsa deneme sayacı artırılır (BKP0R, en fazla 3). Hak kalmadıysa diğer yuvaya dönülür.
6. Atlamadan önce IWDG başlatılır (~4 s). Uygulama açılınca onay yazar ve watchdog'u besler.
7. Geçerli yuva yoksa → güncelleme modu.

## Güncelleme akışı

1. Bootloader onaylı yuvayı korur, diğer yuvayı siler.
2. Kart 192.168.2.200:5000'de dinler. `araclar/gonder.py` dosyayı gönderir.
3. Gelen veri bayt bayt flash'a yazılır. Bağlantı kapanınca kart resetlenir.
4. Normal açılış yeni sürümü doğrular ve deneme sayacıyla açar.

## Neye karşı koruyor

| Durum | Ne oluyor |
|---|---|
| İndirme yarıda kesildi | CRC tutmaz, eski sürümle açılır |
| Kod biri tarafından değiştirildi (CRC düzeltilmiş olsa bile) | İmza tutmaz, yuva çalıştırılmaz |
| Yeni sürüm açılışta kilitleniyor | Watchdog resetler, 3 denemeden sonra eski sürüme dönülür |
| Hiç geçerli uygulama yok | Güncelleme modu kendiliğinden açılır |

## Gereksinimler

- GER-1: Bootloader açılışta uygulamaya atlar (vektör tablosu, stack pointer, reset handler).
- GER-2: Atlamadan önce uygulamanın CRC'sini ve imzasını doğrular; tutmazsa atlamaz.
- GER-3: Butona basılı açılışta güncelleme moduna girer.
- GER-4: İki yuvadan geçerli ve sürümü yüksek olanı seçer, bozuksa diğerine döner.
- GER-5: Onay vermeyen sürümü 3 denemeden sonra bırakır; kilitlenmeyi IWDG yakalar.
- GER-6: Ethernet üzerinden yeni sürümü alıp boş yuvaya yazar.
- GER-7: Geçerli uygulama yoksa güncelleme modunda yeni sürüm bekler.

## Klasörler

```
firmware/BOOTLOADER   Bootloader (LwIP, Monocypher, CRC-32)
firmware/UYGULAMA     Örnek uygulama; YUVA_A ve YUVA_B derleme ayarları
araclar/              kimlik_yaz.py, gonder.py, anahtar_uret.py, imza_dogrula.py, crc_hesapla.py
test/                 CRC-32 için PC birim testleri (make test)
```

## Kullanım

1. **Anahtar üret (bir kez):** `python araclar/anahtar_uret.py`. Özel anahtar `anahtarlar/`
   klasörüne yazılır (gitignore'da). Çıkan açık anahtar bootloader'daki `ACIK_ANAHTAR`'a yapıştırılır.
2. **Ağ:** Kart 192.168.2.200. PC'nin Ethernet arayüzü 192.168.2.1 / 255.255.255.0.
3. **Derle:** UYGULAMA'da `UYGULAMA_SURUM`'u artır, hedef yuvaya göre YUVA_A ya da YUVA_B
   ile derle. Post-build adımı kimlik kartını yazar ve imzalar.
4. **Gönder:** Kartı güncelleme moduna al (USER basılı + RESET), sonra
   `python araclar/gonder.py firmware/UYGULAMA/YUVA_B/UYGULAMA.bin`.

## Kartta doğrulananlar

- CRC uyuşmazlığı yakalandı (bin boşlukları 0x00, flash 0xFF; `--gap-fill 0xFF` ile çözüldü).
- A v1 / B v2 → yüksek sürüm (B) seçildi; B bozulunca A'ya dönüldü.
- Açılışta kilitlenen v2: 3 watchdog resetinden sonra A v1'e dönüldü.
- v3 Ethernet'ten B'ye yazıldı, doğrulandı, açıldı ve onay verdi.
- Eski imzasız sürümler `IMZA HATALI` ile reddedildi, güncelleme modu kendiliğinden açıldı.
- İmzalı v4 ağdan yüklendi ve açıldı.
- Yarım gönderim (21808 baytın 10000'i): `CRC HATALI`, onaylı sürümle devam edildi.
- PC'de: değiştirilmiş bir bayt `imza_dogrula.py` ile `IMZA HATALI` verdi.

## Bilinen sınırlar

- Güncelleme modunda zaman aşımı yok. Kablo çekilirse kart beklemeye devam eder;
  bir sonraki resette yarım yuva reddedilir ve eski sürümle açılır.
- Özel anahtar şifresiz bir dosyada duruyor; gerçek bir üründe donanım güvenlik modülü kullanılır.
- Sürüm geri alma (rollback) saldırısına karşı koruma yok: eski ama imzalı bir sürüm yüklenebilir.

## Yol haritası

- [x] Flash haritası ve uygulamanın taşınması
- [x] Uygulamaya atlama
- [x] CRC doğrulama
- [x] A/B yuvaları ve geri dönüş
- [x] Ethernet üzerinden indirme
- [x] İmza doğrulama
- [x] Kesinti testleri

## Üçüncü parti

- [Monocypher](https://monocypher.org) 4.0.2 (BSD-2-Clause / CC0)
- LwIP ve STM32 HAL (STM32CubeMX tarafından üretildi)