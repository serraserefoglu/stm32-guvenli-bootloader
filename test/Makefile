CC = gcc
CFLAGS = -Wall -Wextra -I ../firmware/BOOTLOADER/Core/Inc
SRC = ../firmware/BOOTLOADER/Core/Src/crc32.c

test: test_crc32
	./test_crc32

test_crc32: test_crc32.c $(SRC)
	$(CC) $(CFLAGS) -o test_crc32 test_crc32.c $(SRC)

clean:
	rm -f test_crc32