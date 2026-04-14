# ============================================================
#  Makefile — ExistenceDB
# ============================================================

# ── Compiler & base flags ────────────────────────────────────
CC        := clang
STD       := -std=c23
WARNINGS  := -Wall -Wextra -Wpedantic -Wshadow -Wformat=2
OPTFLAGS  := -O2
DBGFLAGS  := -O0 -g3 -DDEBUG -fsanitize=address,undefined

CFLAGS    := $(STD) $(WARNINGS) $(OPTFLAGS)
LDFLAGS   :=
LIBS      :=

# ── Directories ──────────────────────────────────────────────
SRC_DIR   := src
BUILD_DIR := build
TEST_DIR  := test
DOC_DIR   := doc
CFG_DIR   := config
TOOLS_DIR := tools
GEN_DIR   := $(SRC_DIR)/generated

OBJ_DIR   := $(BUILD_DIR)/obj
BIN_DIR   := $(BUILD_DIR)/bin
DEP_DIR   := $(BUILD_DIR)/deps

# ── Target binary ────────────────────────────────────────────
TARGET    := $(BIN_DIR)/dbms

# ── Source & object files ────────────────────────────────────
SRCS      := $(shell find $(SRC_DIR) -name '*.c')
OBJS      := $(patsubst $(SRC_DIR)/%.c, $(OBJ_DIR)/%.o, $(SRCS))
DEPS      := $(patsubst $(SRC_DIR)/%.c, $(DEP_DIR)/%.d, $(SRCS))

# ── Test files ───────────────────────────────────────────────
TEST_SRCS := $(shell find $(TEST_DIR) -name '*.c')
TEST_BINS := $(patsubst $(TEST_DIR)/%.c, $(BIN_DIR)/tests/%, $(TEST_SRCS))

# ── Include paths ────────────────────────────────────────────
INCLUDES  := -I$(SRC_DIR) -I$(CFG_DIR) -I$(GEN_DIR)

# ── Generator scripts ────────────────────────────────────────
PARSER_SCRIPT := python3 -m tools.config_parser
GEN_SCRIPT 	  := python3 -m tools.gen_variants

# ============================================================
#  Verbosity — usage: make V=1 <target>
#  V=0 (default) : short tag lines
#  V=1           : full command echo
# ============================================================
V ?= 0
ifeq ($(V),0)
  Q     := @
  VECHO := @echo
  VSEP  := @true
else
  Q     :=
  VECHO := @echo
  VSEP  := @echo "────────────────────────────────────────────────────"
endif

# ── Pretty-print tags (only shown when V=0) ──────────────────
define tag
  $(if $(filter 0,$(V)), @printf "  %-8s %s\n" "[$1]" "$2")
endef

# ============================================================
#  Default target
# ============================================================
.PHONY: all
all: $(TARGET)

# ── Link ─────────────────────────────────────────────────────
$(TARGET): $(OBJS) | $(BIN_DIR)
	$(call tag,LINK,$@)
	$(VSEP)
	$(Q)$(CC) $(CFLAGS) $(LDFLAGS) $^ -o $@ $(LIBS)
	$(VECHO) "✔  Built $(TARGET)"

# ── Compile sources → objects ────────────────────────────────
$(OBJ_DIR)/%.o: $(SRC_DIR)/%.c | $(OBJ_DIR) $(DEP_DIR)
	$(call tag,CC,$<)
	$(Q)mkdir -p $(dir $@) $(dir $(DEP_DIR)/$*.d)
	$(Q)$(CC) $(CFLAGS) $(INCLUDES) -MMD -MP -MF $(DEP_DIR)/$*.d -c $< -o $@

-include $(DEPS)

# ============================================================
#  Generate variant files
#
#  Runs the variants generator script.
# ============================================================
.PHONY: gen
gen:
	$(VECHO) "── Generating variant files ────────────────────────────"
	$(Q)$(GEN_SCRIPT) \
		--lib   $(SRC_DIR)/lib \
		--out   $(GEN_DIR) \
		$(if $(filter 1,$(V)),--verbose)
	$(VECHO) "✔  Variants written to $(SRC_DIR)/lib/"

gen-dry:
	$(VECHO) "── Dry-run variant generation ──────────────────────────"
	$(Q)$(GEN_SCRIPT) \
		--lib   $(SRC_DIR)/lib \
		--out   $(GEN_DIR) \
		--dry-run

#  Not implemented as of version 0.1.0
## ============================================================
##  Partial compile checks  (make check TARGET=<path>)
##
##  Syntax-checks a single file without linking.
##  Usage examples:
##    make check                       — checks all src files
##    make check FILE=src/config/config.h
##    make check FILE=src/generated/init_disk_nodestruct.c
## ============================================================
#.PHONY: check
#check:
#ifdef FILE
#	$(VECHO) "── Checking $(FILE) ────────────────────────────────────"
#	$(Q)$(CC) $(CFLAGS) $(INCLUDES) -fsyntax-only $(FILE)
#	$(VECHO) "✔  $(FILE) — OK"
#else
#	$(VECHO) "── Syntax-checking all sources ─────────────────────────"
#	$(Q)for f in $(SRCS); do \
#		$(if $(filter 1,$(V)), echo "  checking $$f";) \
#		$(CC) $(CFLAGS) $(INCLUDES) -fsyntax-only $$f || exit 1; \
#	done
#	$(VECHO) "✔  All files passed"
#endif
#
## Named shorthand targets for common partial checks
#.PHONY: check-config check-gen check-tests
#check-config:
#	$(Q)$(MAKE) check FILE=$(CFG_DIR)/config.h V=$(V)
#
#check-gen:
#	$(VECHO) "── Checking all generated variants ─────────────────────"
#	$(Q)for f in $(GEN_DIR)/*.c; do \
#		$(if $(filter 1,$(V)), echo "  checking $$f";) \
#		$(CC) $(CFLAGS) $(INCLUDES) -fsyntax-only $$f || exit 1; \
#	done
#	$(VECHO) "✔  All generated variants OK"
#
#check-tests:
#	$(VECHO) "── Checking test sources ───────────────────────────────"
#	$(Q)for f in $(TEST_SRCS); do \
#		$(if $(filter 1,$(V)), echo "  checking $$f";) \
#		$(CC) $(CFLAGS) $(INCLUDES) -fsyntax-only $$f || exit 1; \
#	done
#	$(VECHO) "✔  All test sources OK"

# ============================================================
#  Debug build  (make debug)
# ============================================================
.PHONY: debug
debug: CFLAGS := $(STD) $(WARNINGS) $(DBGFLAGS)
debug: $(TARGET)
	@echo "✔  Debug build ready"

# ============================================================
#  Run  (make run)
# ============================================================
.PHONY: run
run: all
	@echo "── Starting DBMS ──────────────────────────────────────"
	$(TARGET)

# ============================================================
#  Tests  (make test)
# ============================================================
.PHONY: test
test: $(TEST_BINS)
	@echo "── Running tests ──────────────────────────────────────"
	@PASS=0; FAIL=0; \
	for t in $(TEST_BINS); do \
		if $$t; then \
			echo "  PASS  $$t"; PASS=$$((PASS+1)); \
		else \
			echo "  FAIL  $$t"; FAIL=$$((FAIL+1)); \
		fi; \
	done; \
	echo "──────────────────────────────────────────────────────"; \
	echo "  Results: $$PASS passed, $$FAIL failed"; \
	[ $$FAIL -eq 0 ]

$(BIN_DIR)/tests/%: $(TEST_DIR)/%.c $(OBJS) | $(BIN_DIR)/tests
	$(call tag,TEST,$@)
	$(Q)$(CC) $(CFLAGS) $(INCLUDES) $^ -o $@ $(LIBS)

#  Not implemented 0.1.0
## ============================================================
##  Docs / Lint / Fmt / Install — unchanged, verbosity added
## ============================================================
#.PHONY: docs
#docs:
#	@command -v doxygen >/dev/null 2>&1 || { echo "doxygen not found"; exit 1; }
#	$(Q)doxygen $(CFG_DIR)/Doxyfile
#	@echo "✔  Docs generated in $(DOC_DIR)/"
#
#.PHONY: lint
#lint:
#	@command -v cppcheck >/dev/null 2>&1 || { echo "cppcheck not found"; exit 1; }
#	$(Q)cppcheck --enable=all --inconclusive --std=c11 \
#	         --suppress=missingIncludeSystem \
#	         -I$(SRC_DIR) $(SRC_DIR)
#
#.PHONY: fmt
#fmt:
#	@command -v clang-format >/dev/null 2>&1 || { echo "clang-format not found"; exit 1; }
#	$(Q)find $(SRC_DIR) $(TEST_DIR) -name '*.c' -o -name '*.h' | \
#	    xargs clang-format -i --style=file
#	@echo "✔  Sources formatted"
#
#PREFIX    := /usr/local
#BINDIR    := $(PREFIX)/bin
#
#.PHONY: install
#install: all
#	$(Q)install -d $(BINDIR)
#	$(Q)install -m 0755 $(TARGET) $(BINDIR)/dbms
#	@echo "✔  Installed to $(BINDIR)/dbms"
#
#.PHONY: uninstall
#uninstall:
#	$(Q)$(RM) $(BINDIR)/dbms
#	@echo "✔  Uninstalled"
#
## ============================================================
##  Clean
## ============================================================
#.PHONY: clean
#clean:
#	$(Q)$(RM) -r $(BUILD_DIR)
#	@echo "✔  Build artifacts removed"
#
#.PHONY: genclean
#genclean:
#	$(Q)$(RM) -r $(GEN_DIR)
#	@echo "✔  Generated variants removed"
#
#.PHONY: distclean
#distclean: clean genclean
#	$(Q)$(RM) -r $(DOC_DIR)/html $(DOC_DIR)/latex
#	@echo "✔  Full clean done"

# ============================================================
#  Directory creation helpers
# ============================================================
$(BIN_DIR) $(OBJ_DIR) $(DEP_DIR) $(BIN_DIR)/tests $(GEN_DIR):
	$(Q)mkdir -p $@

# ============================================================
#  Help
# ============================================================
.PHONY: help
help:
	@echo ""
	@echo "  ExistenceDB Makefile — available targets"
	@echo "  ──────────────────────────────────────────────────────"
	@echo "  all              Build the DBMS binary (default)"
	@echo "  debug            Build with ASAN/UBSAN + debug symbols"
	@echo "  run              Build and run"
	@echo "  test             Build and run all tests"
	@echo ""
	@echo "  gen              Executes the variants generator script"
	@echo ""
#	@echo "  check            Syntax-check all source files"
#	@echo "  check FILE=<f>   Syntax-check a single file"
#	@echo "  check-config     Syntax-check config.h only"
#	@echo "  check-gen        Syntax-check all generated variants"
#	@echo "  check-tests      Syntax-check all test sources"
#	@echo ""
#	@echo "  docs             Generate Doxygen documentation"
#	@echo "  lint             Run cppcheck static analysis"
#	@echo "  fmt              Format sources with clang-format"
#	@echo "  install          Install binary to $(BINDIR)"
#	@echo "  uninstall        Remove installed binary"
#	@echo "  clean            Remove build/ directory"
#	@echo "  genclean         Remove src/generated/ directory"
#	@echo "  distclean        clean + genclean + remove docs"
#	@echo ""
	@echo "  Flags:"
	@echo "  V=1              Verbose mode (show full commands)"
	@echo ""