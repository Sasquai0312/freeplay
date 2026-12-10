# A2B research — no production CFW link/flash
ROOT := $(abspath ../..)
A1 := $(ROOT)/research/audio_lab_a1
A2A := $(ROOT)/research/audio_lab_a2a
CC ?= clang
CFLAGS ?= -std=c11 -Wall -Wextra -Werror -Wno-unused-parameter -O2
INCLUDES := -I$(A1)/include -I$(A2A)/include -Iinclude
A1_CORE := $(A1)/src/al_util.c $(A1)/src/al_source_mem.c $(A1)/src/al_pitch.c \
	$(A1)/src/al_analyze.c $(A1)/src/al_map.c
A2A_SRCS := $(A2A)/src/al_sample_source.c $(A2A)/src/al_wav_fwd.c

THUMB_CC ?= clang
# Prefer ld.lld; fall back to clang driver + system linker for offline size ELF.
THUMB_LD ?= clang
THUMB_CFLAGS = -std=c11 -ffunction-sections -fdata-sections \
	-target thumbv7em-none-eabihf -mcpu=cortex-m7 -mthumb -mfloat-abi=hard \
	-ffreestanding -fno-builtin -I$(A2A)/thumb_sys -I$(A1)/include -I$(A2A)/include -DNDEBUG

.PHONY: all test profiles thumb-link cost frozen clean

all: bin/test_a2b_harness bin/profile_runner bin/cost_runner

bin:
	mkdir -p bin results/thumb results/profiles

bin/test_a2b_harness: bin tests/test_a2b_harness.c $(A1_CORE) $(A2A_SRCS)
	$(CC) $(CFLAGS) $(INCLUDES) -lm -o $@ tests/test_a2b_harness.c $(A1_CORE) $(A2A_SRCS)

bin/profile_runner: bin tools/profile_runner.c $(A1_CORE) $(A2A_SRCS)
	$(CC) $(CFLAGS) $(INCLUDES) -lm -o $@ tools/profile_runner.c $(A1_CORE) $(A2A_SRCS)

bin/cost_runner: bin tools/cost_runner.c $(A1_CORE)
	$(CC) $(CFLAGS) $(INCLUDES) -lm -o $@ tools/cost_runner.c $(A1_CORE)

test: bin/test_a2b_harness
	./bin/test_a2b_harness

profiles: bin/profile_runner
	./bin/profile_runner | tee results/profiles/profile_report.txt

cost: bin/cost_runner
	./bin/cost_runner | tee results/cost_report.txt

frozen:
	$(MAKE) -C $(A1) fixtures test genesis-regression
	$(MAKE) -C $(A2A) test

# Isolated Thumb objects + projected linked size (ARM ld.lld unavailable on this host)
thumb-link: bin
	@mkdir -p results/thumb
	@rm -f results/thumb/*.o results/thumb/*.elf results/thumb_link_sizes.txt results/thumb_link_status.txt
	@for s in al_util al_source_mem al_pitch al_analyze al_map; do \
	  $(THUMB_CC) $(THUMB_CFLAGS) -Oz -c $(A1)/src/$$s.c -o results/thumb/$${s}_Oz.o; \
	done
	@$(THUMB_CC) $(THUMB_CFLAGS) -Oz -c $(A2A)/src/al_sample_source.c -o results/thumb/al_sample_source_Oz.o
	@$(THUMB_CC) $(THUMB_CFLAGS) -Oz -c tools/thumb_stubs.c -o results/thumb/thumb_stubs_Oz.o
	@echo '=== object -Oz ===' | tee results/thumb_link_sizes.txt
	@size results/thumb/*_Oz.o | tee -a results/thumb_link_sizes.txt
	@python3 tools/sum_thumb_objects.py | tee -a results/thumb_link_sizes.txt
	@echo 'LINKED_ELF: BLOCKED (no arm-capable ld.lld/ld.bfd for thumbv7em on this host)' | tee results/thumb_link_status.txt
	@echo 'Projected linked ≈ object text sums below; not a measured Play+ image increment.' | tee -a results/thumb_link_status.txt
	@llvm-ar rcs results/thumb/al_core_Oz.a results/thumb/al_util_Oz.o results/thumb/al_source_mem_Oz.o \
	  results/thumb/al_pitch_Oz.o results/thumb/al_analyze_Oz.o results/thumb/al_map_Oz.o \
	  results/thumb/thumb_stubs_Oz.o 2>/dev/null || ar rcs results/thumb/al_core_Oz.a \
	  results/thumb/al_util_Oz.o results/thumb/al_source_mem_Oz.o results/thumb/al_pitch_Oz.o \
	  results/thumb/al_analyze_Oz.o results/thumb/al_map_Oz.o results/thumb/thumb_stubs_Oz.o
	@echo 'Wrote results/thumb/al_core_Oz.a (archive of objects; not flashable)' | tee -a results/thumb_link_status.txt

clean:
	rm -rf bin results/thumb results/profiles/*.txt results/cost_report.txt results/thumb_*.txt
