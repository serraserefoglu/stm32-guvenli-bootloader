# STM32 Güvenli Bootloader

NUCLEO-F767ZI (STM32F767) için kendi bootloader'ım: uygulamayı açılışta doğrular,
bozuksa çalıştırmaz; A/B yuvalarıyla güncelleme sırasında sorun olursa önceki sürüme döner.

## Flash haritası (tek bank, 2 MB)

| Sektör | Başlangıç | Boyut | Kime ait |
|---|---|---|---|
| 0–3 | 0x08000000 | 4 × 32 KB | Bootloader |
| 4 | 0x08020000 | 128 KB | Yuva A |
| 5 | 0x08040000 | 256 KB | Yuva A |
| 6 | 0x08080000 | 256 KB | Yuva B |
| 7 | 0x080C0000 | 256 KB | Yuva B |

- **Yuva A:** 0x08020000, 384 KB
- **Yuva B:** 0x08080000, 512 KB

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