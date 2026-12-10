# Audio Lab A1 — host-only portable DSP engine (no firmware link/flash)
ROOT := $(abspath ../..)
GENESIS := $(ROOT)/genesis
CC ?= clang
CFLAGS ?= -std=c11 -Wall -Wextra -Werror -Wno-unused-parameter -O2
INCLUDES := -Iinclude -Ihost -I$(GENESIS)/include
SAN ?=

CORE_SRCS := src/al_util.c src/al_source_mem.c src/al_pitch.c src/al_analyze.c src/al_map.c
HOST_SRCS := host/al_wav.c
GENESIS_ENGINE := $(GENESIS)/engine/event.c $(GENESIS)/engine/random.c $(GENESIS)/engine/scales.c \
	$(GENESIS)/engine/rhythm.c $(GENESIS)/engine/melody.c $(GENESIS)/engine/chords.c \
	$(GENESIS)/engine/chordprog.c $(GENESIS)/engine/arpeggiator.c $(GENESIS)/engine/transform.c \
	$(GENESIS)/engine/transform_gate.c $(GENESIS)/engine/turing.c $(GENESIS)/engine/markov.c \
	$(GENESIS)/engine/mutate.c $(GENESIS)/engine/evolve.c
SMF := $(GENESIS)/tools/smf_export.c

.PHONY: all test eval fixtures clean asan genesis-regression thumb-size-estimate

all: bin/audio_lab bin/test_audio_lab

bin:
	mkdir -p bin results

bin/audio_lab: bin $(CORE_SRCS) $(HOST_SRCS) host/al_cli.c $(SMF) $(GENESIS_ENGINE)
	$(CC) $(CFLAGS) $(SAN) $(INCLUDES) -lm -o $@ host/al_cli.c $(HOST_SRCS) $(CORE_SRCS) $(SMF) \
		$(GENESIS_ENGINE)

bin/test_audio_lab: bin $(CORE_SRCS) $(HOST_SRCS) tests/test_audio_lab.c
	$(CC) $(CFLAGS) $(SAN) $(INCLUDES) -lm -o $@ tests/test_audio_lab.c $(HOST_SRCS) $(CORE_SRCS)

fixtures:
	python3 tools/make_fixtures.py

test: bin/test_audio_lab fixtures
	./bin/test_audio_lab

eval: all fixtures
	./bin/test_audio_lab
	python3 tools/run_eval.py

asan:
	$(MAKE) clean
	$(MAKE) CC=gcc SAN='-fsanitize=address,undefined -fno-omit-frame-pointer' test

genesis-regression:
	$(MAKE) -C $(GENESIS) test

# Object-size estimate of portable core (host ABI — not Thumb device proof)
thumb-size-estimate: bin
	@mkdir -p results
	$(CC) $(CFLAGS) -c src/al_util.c -o bin/al_util.o $(INCLUDES)
	$(CC) $(CFLAGS) -c src/al_source_mem.c -o bin/al_source_mem.o $(INCLUDES)
	$(CC) $(CFLAGS) -c src/al_pitch.c -o bin/al_pitch.o $(INCLUDES)
	$(CC) $(CFLAGS) -c src/al_analyze.c -o bin/al_analyze.o $(INCLUDES)
	$(CC) $(CFLAGS) -c src/al_map.c -o bin/al_map.o $(INCLUDES)
	@size bin/al_*.o | tee results/host_object_sizes.txt

clean:
	rm -rf bin
	rm -f results/*.json results/*.txt results/*.mid
