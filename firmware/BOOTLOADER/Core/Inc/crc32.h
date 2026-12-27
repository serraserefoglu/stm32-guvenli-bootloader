#ifndef CRC32_H
#define CRC32_H

#include <stdint.h>

uint32_t crc32_hesapla(const uint8_t *veri, uint32_t uzunluk);
uint32_t crc32_baslat(void);
uint32_t crc32_guncelle(uint32_t crc, const uint8_t *veri, uint32_t uzunluk);
uint32_t crc32_bitir(uint32_t crc);

#endif