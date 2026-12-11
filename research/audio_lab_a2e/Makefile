ROOT := $(abspath ../..)
A2C := $(ROOT)/research/audio_lab_a2c
A2D := $(ROOT)/research/audio_lab_a2d
G6D_TREE ?= /tmp/freeplay-g6d
BUILD ?= /tmp/a2e-build
FIX ?= $(BUILD)/fixtures
STOCK := $(ROOT)/PlayPlus_v1.3.0.ppf
STOCK_SHA := 535a903dffea93b9e624c7d0f613823812f7f7b1df74c91e93e3e93e8de94876
G6D_SHA := b2150cebc8d5744bbcaaa280301ed550c9d66a5db8abb18e874fe0a1334c9121
CC ?= clang
CFLAGS ?= -std=c11 -Wall -Wextra -Werror -O2
DRY := python3 $(A2D)/tools/dry_link_measure.py --tree $(G6D_TREE)
CORE := --extra-src $(A2C)/src/al_rhythm_min.c --extra-src src/a2e_aeabi.c --extra-src $(A2D)/src/a2d_string.c \
	--extra-src $(A2D)/src/a2d_acq_min.c --extra-src $(A2D)/src/a2d_session.c \
	--extra-inc $(A2D)/thumb_sys --extra-inc $(A2C)/include --extra-inc $(A2D)/src

.PHONY: all stock-verify fixtures host-ref harness aeabi-check g6d-image vdev dry-link clean

all: stock-verify aeabi-check dry-link vdev

stock-verify:
	@test -f $(STOCK) || { echo "missing $(STOCK): see STOCK_FIRMWARE_PROVENANCE.md"; exit 1; }
	@echo "$(STOCK_SHA)  $(STOCK)" | sha256sum -c -
	@test $$(stat -c %s $(STOCK)) -eq 4098017 && echo "size 4098017 OK"

fixtures:
	python3 tools/gen_a2e_fixtures.py $(FIX)
	diff -u fixtures/manifest.txt $(FIX)/manifest.txt

host-ref:
	mkdir -p $(BUILD)
	$(CC) $(CFLAGS) -I$(A2C)/include -I$(A2D)/src -o $(BUILD)/a2e_host_ref tests/a2e_host_ref.c \
		$(A2C)/src/al_rhythm_min.c $(A2D)/src/a2d_acq_min.c $(A2D)/src/a2d_session.c -lm

harness:
	python3 tools/link_harness.py --tree $(G6D_TREE) --out $(BUILD)/harness

aeabi-check: harness
	mkdir -p $(BUILD)/aeabi
	python3 tests/a2e_aeabi_unicorn.py $(BUILD)/harness $(BUILD)/aeabi --g6d-tree $(G6D_TREE) | tee results/aeabi_rtabi_check.txt

# Rebuilds the existing G6D release image (byte-identical, $(G6D_SHA)) under $(BUILD) for the
# emulator only. Contains no Audio Lab code; never committed.
g6d-image: stock-verify
	cp $(STOCK) $(G6D_TREE)/PlayPlus_v1.3.0.ppf
	cd $(G6D_TREE) && CFW_SKIP_LLD=1 python3 cfw/tools/build.py cfw/targets/playplus-1.3.0/target.json --out $(BUILD)/g6d
	echo "$(G6D_SHA)  $(BUILD)/g6d/PlayPlus_FreePlay_01.ppf" | sha256sum -c -

vdev: fixtures host-ref harness
	@test -f $(BUILD)/g6d/PlayPlus_FreePlay_01.ppf || $(MAKE) g6d-image
	VPLAY_DIR=$(BUILD)/vplay python3 tools/a2e_vdev_experiment.py $(BUILD)/g6d/PlayPlus_FreePlay_01.ppf \
		--harness $(BUILD)/harness --fixtures $(FIX) --host-ref $(BUILD)/a2e_host_ref --out results

dry-link:
	$(DRY) --out results/L4c --label L4c $(CORE) --extra-src $(A2D)/src/a2d_retain_l4.c --gc-keep a2d_rhythm_probe
	$(DRY) --out results/L5 --label L5 $(subst src/a2e_aeabi.c,$(A2D)/src/a2d_aeabi.c,$(CORE)) \
		--extra-src src/a2e_prod_min.c --gc-keep a2e_lab_get --gc-keep a2e_lab_bind --gc-keep a2e_lab_step \
		--gc-keep a2e_lab_invalidate --gc-keep a2e_lab_cancel
	$(DRY) --out results/L5c --label L5c $(CORE) --extra-src src/a2e_prod_min.c --gc-keep a2e_lab_get \
		--gc-keep a2e_lab_bind --gc-keep a2e_lab_step --gc-keep a2e_lab_invalidate --gc-keep a2e_lab_cancel

clean:
	rm -rf $(BUILD) results/L4c/*.o results/L5/*.o results/L5c/*.o
