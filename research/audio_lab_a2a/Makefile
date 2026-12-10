# A2A research — no production CFW link/flash
ROOT := $(abspath ../..)
A1 := $(ROOT)/research/audio_lab_a1
CC ?= clang
CFLAGS ?= -std=c11 -Wall -Wextra -Werror -Wno-unused-parameter -O2
INCLUDES := -Iinclude -I$(A1)/include
A1_CORE := $(A1)/src/al_util.c $(A1)/src/al_source_mem.c $(A1)/src/al_pitch.c \
	$(A1)/src/al_analyze.c $(A1)/src/al_map.c
A2A_SRCS := src/al_sample_source.c src/al_wav_fwd.c

THUMB_CC ?= clang
# Verified Play+ ABI from cfw/targets/playplus-1.3.0/target.json — hard-float Cortex-M7.
# thumb_sys/ supplies freestanding C decls only; not a new ABI. Objects are not CFW-linked.
THUMB_CFLAGS = -std=c11 -ffunction-sections -fdata-sections \
	-target thumbv7em-none-eabihf -mcpu=cortex-m7 -mthumb -mfloat-abi=hard \
	-ffreestanding -fno-builtin -Ithumb_sys -I$(A1)/include -DNDEBUG

.PHONY: all test thumb thumb-os clean a1-frozen

all: bin/test_a2a_acquisition

bin:
	mkdir -p bin results/thumb

bin/test_a2a_acquisition: bin $(A2A_SRCS) tests/test_a2a_acquisition.c $(A1_CORE)
	$(CC) $(CFLAGS) $(INCLUDES) -lm -o $@ tests/test_a2a_acquisition.c $(A2A_SRCS) $(A1_CORE)

test: bin/test_a2a_acquisition
	./bin/test_a2a_acquisition

a1-frozen:
	$(MAKE) -C $(A1) fixtures test genesis-regression

# Isolated object compile of frozen A1 DSP core (not linked into CFW)
thumb: bin
	@mkdir -p results/thumb
	@rm -f results/thumb/*.o results/thumb_sizes.txt results/thumb_undef_*.txt
	@for s in al_util al_source_mem al_pitch al_analyze al_map; do \
	  $(THUMB_CC) $(THUMB_CFLAGS) -Oz -c $(A1)/src/$$s.c -o results/thumb/$${s}_Oz.o; \
	  $(THUMB_CC) $(THUMB_CFLAGS) -O2 -c $(A1)/src/$$s.c -o results/thumb/$${s}_O2.o; \
	done
	@echo '=== -Oz (Play+ ABI object files; not linked) ===' | tee results/thumb_sizes.txt
	@size results/thumb/*_Oz.o | tee -a results/thumb_sizes.txt
	@echo '=== -Oz section detail ===' | tee -a results/thumb_sizes.txt
	@size -A results/thumb/*_Oz.o | tee -a results/thumb_sizes.txt
	@echo '=== -O2 ===' | tee -a results/thumb_sizes.txt
	@size results/thumb/*_O2.o | tee -a results/thumb_sizes.txt
	@echo '=== undefined symbols (analyze -Oz) ===' | tee results/thumb_undef_analyze.txt
	@(llvm-nm -u results/thumb/al_analyze_Oz.o || nm -u results/thumb/al_analyze_Oz.o) 2>/dev/null | tee -a results/thumb_undef_analyze.txt
	@echo '=== undefined symbols (pitch -Oz) ===' | tee results/thumb_undef_pitch.txt
	@(llvm-nm -u results/thumb/al_pitch_Oz.o || nm -u results/thumb/al_pitch_Oz.o) 2>/dev/null | tee -a results/thumb_undef_pitch.txt
	@(llvm-readelf -h results/thumb/al_analyze_Oz.o || readelf -h results/thumb/al_analyze_Oz.o) 2>/dev/null | head -25 | tee results/thumb_elf_header.txt

thumb-os: thumb

clean:
	rm -rf bin results/thumb results/thumb_*.txt
