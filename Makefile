CC=m68k-linux-gnu-gcc
CF=-m68000 -mstrict-align -O2 -ffreestanding -fno-builtin -fomit-frame-pointer -fno-pic -fno-stack-protector -std=gnu11 -Wall -Wno-misleading-indentation -Wno-unused -Wno-main -nostdlib
OBJ=build/boot.o build/data.o build/md.o build/game.o build/main.o
consolame.bin: $(OBJ) src/link.ld
	$(CC) -nostdlib -static -Wl,--build-id=none -Wl,-T,src/link.ld -Wl,-Map,build/map.txt -o build/c.elf $(OBJ)
	m68k-linux-gnu-objcopy -O binary build/c.elf $@
	python3 tools/fix.py $@
build/boot.o: src/boot.s
	$(CC) -m68000 -c -o $@ $<
build/data.o: build/data.s
	$(CC) -m68000 -c -o $@ $<
build/%.o: src/%.c src/md.h src/game.h build/data.h
	$(CC) $(CF) -c -o $@ $<
data:
	python3 tools/build.py
