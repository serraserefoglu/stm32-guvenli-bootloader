# STM32 Güvenli Bootloader

NUCLEO-F767ZI (STM32F767) için kendi bootloader'ım: uygulamayı açılışta doğrular,
bozuksa çalıştırmaz; A/B yuvalarıyla güncelleme sırasında sorun olursa önceki sürüme döner.

## Flash haritası (tek bank, 2 MB)

| Bölge | Adres | Sektör | Boyut |
|---|---|---|---|
| Bootloader | 0x08000000 | 0–3 | 128 KB |
| Uygulama (A) | 0x08020000 | 4– | – |

## Gereksinimler

- GER-1: Bootloader açılışta uygulamaya atlar (vektör tablosu, stack pointer, reset handler).
- GER-2: Atlamadan önce uygulamanın CRC'sini doğrular; tutmazsa atlamaz, güvenli modda kalır.
- GER-3: Butona basılı açılışta güncelleme moduna girer.

## Yol haritası

- [x] Flash haritası ve uygulamanın taşınması
- [x] Uygulamaya atlama
- [ ] CRC doğrulama
- [ ] A/B yuvaları ve geri dönüş
- [ ] Ethernet üzerinden indirme
- [ ] İmza doğrulama
- [ ] Kesinti testleri