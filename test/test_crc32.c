#include <assert.h>
#include <stdio.h>
#include "crc32.h"

int main(void)
{
    assert(crc32_hesapla((const uint8_t *)"123456789", 9) == 0xCBF43926);
    assert(crc32_hesapla((const uint8_t *)"", 0) == 0x00000000);
     assert(crc32_hesapla((const uint8_t *)"a", 1) == 0xE8B7BE43);

    printf("Tum CRC testleri gecti\n");
    return 0;
}