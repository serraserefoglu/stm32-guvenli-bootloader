#include <assert.h>
#include <stdio.h>
#include "crc32.h"

int main(void)
{
    assert(crc32_hesapla((const uint8_t *)"123456789", 9) == 0xCBF43926);
    assert(crc32_hesapla((const uint8_t *)"", 0) == 0x00000000);
    assert(crc32_hesapla((const uint8_t *)"a", 1) == 0xE8B7BE43);


    
    uint32_t crc = crc32_baslat();
    crc = crc32_guncelle(crc, (const uint8_t *)"1234", 4);
    crc = crc32_guncelle(crc, (const uint8_t *)"56789", 5);
    assert(crc32_bitir(crc) == 0xCBF43926);

    printf("Tum CRC testleri gecti\n");
    return 0;
}