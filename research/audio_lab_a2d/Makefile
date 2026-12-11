ROOT := $(abspath ../..)
A2C := $(ROOT)/research/audio_lab_a2c
G6D_TREE ?= /tmp/freeplay-g6d
CC ?= clang
CFLAGS ?= -std=c11 -Wall -Wextra -Werror -O2
INCLUDES := -Isrc -I$(A2C)/include

.PHONY: frozen test-e2e dry-link-all clean

frozen:
	$(MAKE) -C $(A2C) frozen
	$(MAKE) -C $(A2C) test eval-rhythm eval-pitch thumb-size

test-e2e: results/test_a2d_e2e
	cd $(ROOT) && research/audio_lab_a2d/results/test_a2d_e2e

results/test_a2d_e2e: tests/test_a2d_e2e.c src/a2d_acq_min.c src/a2d_session.c $(A2C)/src/al_rhythm_min.c
	mkdir -p results
	$(CC) $(CFLAGS) $(INCLUDES) -lm -o $@ tests/test_a2d_e2e.c \
		$(A2C)/src/al_rhythm_min.c src/a2d_acq_min.c src/a2d_session.c

dry-link-all:
	@echo "Requires G6D worktree at $(G6D_TREE) (git worktree add $(G6D_TREE) 5fbdddf)"
	python3 tools/dry_link_measure.py --tree $(G6D_TREE) --out results/L0 --label L0
	python3 tools/dry_link_measure.py --tree $(G6D_TREE) --out results/L1 --label L1 \
		--extra-src $(A2C)/src/al_rhythm_min.c --extra-src src/a2d_aeabi.c --extra-src src/a2d_string.c \
		--extra-src src/a2d_retain_l1.c --extra-inc thumb_sys --extra-inc $(A2C)/include --extra-inc src \
		--gc-keep a2d_rhythm_probe
	python3 tools/dry_link_measure.py --tree $(G6D_TREE) --out results/L2 --label L2 \
		--extra-src $(A2C)/src/al_rhythm_min.c --extra-src src/a2d_aeabi.c --extra-src src/a2d_string.c \
		--extra-src src/a2d_acq_min.c --extra-src src/a2d_retain_l2.c \
		--extra-inc thumb_sys --extra-inc $(A2C)/include --extra-inc src --gc-keep a2d_rhythm_probe
	python3 tools/dry_link_measure.py --tree $(G6D_TREE) --out results/L3 --label L3 \
		--extra-src $(A2C)/src/al_rhythm_min.c --extra-src src/a2d_aeabi.c --extra-src src/a2d_string.c \
		--extra-src src/a2d_acq_min.c --extra-src src/a2d_session.c --extra-src src/a2d_retain_l3.c \
		--extra-inc thumb_sys --extra-inc $(A2C)/include --extra-inc src --gc-keep a2d_rhythm_probe
	python3 tools/dry_link_measure.py --tree $(G6D_TREE) --out results/L4 --label L4 \
		--extra-src $(A2C)/src/al_rhythm_min.c --extra-src src/a2d_aeabi.c --extra-src src/a2d_string.c \
		--extra-src src/a2d_acq_min.c --extra-src src/a2d_session.c --extra-src src/a2d_retain_l4.c \
		--extra-inc thumb_sys --extra-inc $(A2C)/include --extra-inc src --gc-keep a2d_rhythm_probe

clean:
	rm -rf results/test_a2d_e2e results/L*/ results/*_console.txt
