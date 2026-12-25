CC ?= clang
CFLAGS ?= -std=c11 -Wall -Wextra -Werror -O2 -g
ROOT := ../..

.PHONY: test clean

test: test_cap1
	./test_cap1

test_cap1: cap1.c cap1.h test_cap1.c
	$(CC) $(CFLAGS) -Wl,--wrap=malloc -o $@ cap1.c test_cap1.c

clean:
	rm -f test_cap1
