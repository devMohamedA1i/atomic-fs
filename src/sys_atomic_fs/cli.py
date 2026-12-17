"""CLI for sys-atomic-fs."""

from __future__ import annotations

import argparse
import json
import tempfile
from pathlib import Path

from . import __version__
from .core import atomic_write_text, read_atomic


def build_parser():
    p = argparse.ArgumentParser(prog="sys-atomic-fs", description="Atomic write demo.")
    p.add_argument("--target", default=None)
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    target = args.target or str(Path(tempfile.gettempdir()) / "atomic-demo.txt")
    written = atomic_write_text(target, "crash-safe\n")
    result = {"written": written, "content": read_atomic(target).decode("utf-8")}
    print(json.dumps(result, indent=2) if args.json else result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
