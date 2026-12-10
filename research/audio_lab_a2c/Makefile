# A2C restricted research — no production CFW / flash
ROOT := $(abspath ../..)
A1 := $(ROOT)/research/audio_lab_a1
A2A := $(ROOT)/research/audio_lab_a2a
A2B := $(ROOT)/research/audio_lab_a2b
CC ?= clang
CFLAGS ?= -std=c11 -Wall -Wextra -Werror -Wno-unused-parameter -O2 -g
INCLUDES := -Iinclude -I$(A1)/include
SRCS := src/al_rhythm_min.c src/al_pitch_min.c

THUMB_CC ?= clang
THUMB_CFLAGS = -std=c11 -ffunction-sections -fdata-sections \
	-target thumbv7em-none-eabihf -mcpu=cortex-m7 -mthumb -mfloat-abi=hard \
	-ffreestanding -fno-builtin -I$(A2A)/thumb_sys -Iinclude -DNDEBUG

.PHONY: all test thumb-size frozen fixtures clean eval-rhythm eval-pitch

all: bin/test_a2c_rhythm bin/test_a2c_pitch bin/eval_rhythm bin/eval_pitch

bin:
	mkdir -p bin results/thumb fixtures

fixtures: bin
	$(CC) $(CFLAGS) -o bin/gen_a2c_fixtures tools/gen_a2c_fixtures.c -lm
	./bin/gen_a2c_fixtures fixtures

bin/test_a2c_rhythm: bin $(SRCS) tests/test_a2c_rhythm.c
	$(CC) $(CFLAGS) $(INCLUDES) -lm -o $@ tests/test_a2c_rhythm.c src/al_rhythm_min.c

bin/test_a2c_pitch: bin $(SRCS) tests/test_a2c_pitch.c
	$(CC) $(CFLAGS) $(INCLUDES) -lm -o $@ tests/test_a2c_pitch.c src/al_pitch_min.c

bin/eval_rhythm: bin tools/eval_rhythm.c src/al_rhythm_min.c
	$(CC) $(CFLAGS) $(INCLUDES) -lm -o $@ tools/eval_rhythm.c src/al_rhythm_min.c

bin/eval_pitch: bin tools/eval_pitch.c src/al_pitch_min.c
	$(CC) $(CFLAGS) $(INCLUDES) -lm -o $@ tools/eval_pitch.c src/al_pitch_min.c

test: fixtures bin/test_a2c_rhythm bin/test_a2c_pitch
	./bin/test_a2c_rhythm
	./bin/test_a2c_pitch

eval-rhythm: fixtures bin/eval_rhythm
	./bin/eval_rhythm | tee results/rhythm_eval.txt

eval-pitch: fixtures bin/eval_pitch
	./bin/eval_pitch | tee results/pitch_eval.txt

thumb-size: bin
	@mkdir -p results/thumb
	@$(THUMB_CC) $(THUMB_CFLAGS) -Oz -c src/al_rhythm_min.c -o results/thumb/al_rhythm_min_Oz.o
	@$(THUMB_CC) $(THUMB_CFLAGS) -Oz -c src/al_pitch_min.c -o results/thumb/al_pitch_min_Oz.o
	@echo '=== A2C minimal engines -Oz ===' | tee results/thumb_sizes.txt
	@size results/thumb/*_Oz.o | tee -a results/thumb_sizes.txt
	@python3 -c "import struct,sys;\
files=['results/thumb/al_rhythm_min_Oz.o','results/thumb/al_pitch_min_Oz.o'];\
print('state_bytes_host_estimate: rhythm sizeof later via test; see results/state_sizes.txt')"
	@echo 'LINKED_ELF: BLOCKED (no arm-capable ld.lld)' | tee results/thumb_link_status.txt
	@# host sizeof
	@$(CC) $(CFLAGS) $(INCLUDES) -o bin/print_sizes tools/print_sizes.c src/al_rhythm_min.c src/al_pitch_min.c -lm
	@./bin/print_sizes | tee results/state_sizes.txt

frozen:
	$(MAKE) -C $(A2B) frozen
	$(MAKE) -C $(A2B) test profiles cost thumb-link

clean:
	rm -rf bin results/thumb results/thumb_*.txt results/*_eval.txt results/state_sizes.txt
	rm -f fixtures/*.raw fixtures/*.txt
