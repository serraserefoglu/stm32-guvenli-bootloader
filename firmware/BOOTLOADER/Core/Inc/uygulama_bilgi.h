#ifndef UYGULAMA_BILGI_H
#define UYGULAMA_BILGI_H

#include <stdint.h>

#define UYGULAMA_SIHIRLI  0x474C4231u   // "1BLG": geçerli uygulama işareti

typedef struct {
    uint32_t sihirli;
    uint32_t boyut;   // .bin'in bayt sayısı (script yazar)
    uint32_t crc;     // CRC-32, bu alan hariç (script yazar)
    uint32_t surum;   // uygulamanın sürüm numarası (1, 2, 3...)
    uint8_t imza[64];
} uygulama_bilgi_t;

#endif