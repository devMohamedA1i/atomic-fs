# sys-atomic-fs

Crash-safe atomic file writer (temp-file + fsync + rename + directory fsync) and transactional directory swap. Written in Python for systems utilities, schedulers, and process management, it runs locally and its test suite is fully testable offline.

## Problem

Partial writes corrupt files on crash or power loss. This writer stages bytes in a sibling temp file, fsyncs, atomically renames, then fsyncs the directory so the name itself survives.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Demo atomic write:

```bash
sys-atomic-fs --target out.txt --json
```

3. Python API:

```bash
python3 -c "from sys_atomic_fs import atomic_write_text; print(atomic_write_text('x.txt', 'hi'))"
```

## Architecture

Writes go to `.name.tmp-*` in the target directory (same filesystem ⇒ atomic rename). Directory swaps move the old tree to `.old` first and roll back on failure, preserving the previous version.

## Usage

```python
from sys_atomic_fs import atomic_write_text, swap_directories

atomic_write_text("config.json", "{}")
swap_directories("build.next", "app")
```

CLI flags: `--target PATH` and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
