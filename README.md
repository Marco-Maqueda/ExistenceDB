# ExistenceDB

A custom database management system where performance and flexibility are resolved entirely at compile-time. There is no runtime feature switching — the build system reads a configuration file, walks a decision tree, and emits the exact C implementation for your target deployment.

---

## How It Works

Most DBMSs handle configuration at runtime (flags, environment variables, `if` branches in hot paths). ExistenceDB handles it at build time:

1. You describe your deployment in `config/settings.json`
2. `make gen` runs `tools/gen_variants.py`, which walks `config/decision_tree.yaml` against your settings
3. The generator selects the correct pre-written C implementation for each subsystem and writes it to `src/generated/`
4. `make` compiles the result — the binary contains only the code your configuration requires

The generated files are **never hand-edited**. The hand-written implementations live in `src/lib/`.

---

## Requirements

- `clang` with C23 support
- `python3` with `pyyaml`: `pip install pyyaml`
- `make`
- *(optional)* `doxygen` for API docs
- *(optional)* `cppcheck` for static analysis
- *(optional)* `clang-format` for formatting

---

## Building

```bash
# 1. Configure your deployment
cp config/settings.example.json config/settings.json
# edit config/settings.json to your requirements

# 2. Generate implementation variants
make gen

# 3. Build
make

# 4. Run
make run
```

For a debug build with AddressSanitizer and UBSan:

```bash
make debug
```

---

## Configuration

Two files drive the build:

**`config/settings.json`** — your deployment choices. This is the only file you edit day-to-day:

```json
{
  "storage":           "disk",
  "easy_destruction":  "disabled",
  "db_size":           1048576,
  "min_size":          262144,
  "init_waste":        32
}
```

**`config/decision_tree.yaml`** — the rules that map settings to implementations. You edit this when adding a new subsystem or variant, not when changing a deployment. Think of it as the schema for `settings.json`.

---

## Project Structure

```
ExistenceDB/
├── config/
│   ├── settings.json            # your deployment config (not committed)
│   ├── settings.example.json   # committed template
│   ├── decision_tree.yaml       # maps settings → implementations
│   └── Doxyfile
│
├── src/
│   ├── main.c
│   ├── lib/                     # hand-written implementations (committed)
│   │   └── init/
│   │       ├── _core.c          # shared logic used by all init variants
│   │       ├── disk_nodestruct.c
│   │       ├── disk_destruct.c
│   │       ├── mem_nodestruct.c
│   │       └── mem_destruct.c
│   └── generated/               # output of `make gen` (not committed)
│       ├── init_disk_nodestruct.c
│       └── generated_values.h
│
├── tools/
│   └── gen_variants.py          # the parser and code generator
│
├── test/
├── doc/
├── Makefile
├── LICENSE
└── README.md
```

---

## Make Targets

| Target | Description |
|---|---|
| `make` | Build the binary |
| `make gen` | Generate variant files from decision tree |
| `make debug` | Build with ASAN, UBSAN, and debug symbols |
| `make run` | Build and run |
| `make test` | Build and run all tests |
| `make check` | Syntax-check all sources (no linking) |
| `make check FILE=<f>` | Syntax-check a single file |
| `make check-gen` | Syntax-check all generated variants |
| `make lint` | Run cppcheck static analysis |
| `make fmt` | Format all sources with clang-format |
| `make docs` | Generate Doxygen documentation |
| `make clean` | Remove `build/` |
| `make genclean` | Remove `src/generated/` |
| `make distclean` | Full clean including docs |

Append `V=1` to any target for verbose output:

```bash
make gen V=1
make V=1
```

---

## Adding a New Variant

1. Write the new implementation in `src/lib/<subsystem>/`
2. Add the corresponding branch to `config/decision_tree.yaml`
3. Run `make gen` — the new file appears in `src/generated/`
4. Run `make check-gen` to verify it compiles cleanly
5. Run `make` to build

No existing files are modified.

---

## License

See [LICENSE](LICENSE).