#include "crc32.h"

#define CRC32_POLINOM  0xEDB88320 

uint32_t crc32_hesapla(const uint8_t *veri, uint32_t uzunluk)
{
    uint32_t crc = 0xFFFFFFFF;

    for (uint32_t i = 0; i < uzunluk; i++)
    {
         crc  ^= veri[i];


        for (int b = 0; b < 8; b++)
        {
            if (crc & 1) {
                crc = (crc >> 1) ^ CRC32_POLINOM;
            }
            else {
                crc =  crc >> 1;
            }
        }
    }

    return ~crc;
}