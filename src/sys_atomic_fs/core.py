"""Crash-safe atomic file writes and transactional directory swaps."""

from __future__ import annotations

import os
import shutil
import tempfile
from pathlib import Path


def atomic_write(path, data, fsync=True):
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = data.encode("utf-8") if isinstance(data, str) else bytes(data)
    fd, tmp_name = tempfile.mkstemp(dir=str(target.parent), prefix=f".{target.name}.tmp-")
    tmp = Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(payload)
            handle.flush()
            if fsync:
                os.fsync(handle.fileno())
        os.replace(tmp, target)
        if fsync:
            dir_fd = os.open(str(target.parent), os.O_RDONLY)
            try:
                os.fsync(dir_fd)
            finally:
                os.close(dir_fd)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise
    return len(payload)


def atomic_write_text(path, text):
    return atomic_write(path, text.encode("utf-8"))


def read_atomic(path):
    return Path(path).read_bytes()


def swap_directories(new_dir, target_dir):
    """Atomically-ish swap a prepared directory into place (old kept as .old)."""
    new_path, target_path = Path(new_dir), Path(target_dir)
    if not new_path.is_dir():
        raise FileNotFoundError(f"new directory missing: {new_path}")
    backup = target_path.with_name(target_path.name + ".old")
    if backup.exists():
        shutil.rmtree(backup)
    if target_path.exists():
        os.replace(target_path, backup)
    try:
        os.replace(new_path, target_path)
    except BaseException:
        if backup.exists() and not target_path.exists():
            os.replace(backup, target_path)
        raise
    return {"target": str(target_path), "backup": str(backup), "swapped": target_path.is_dir()}


def fsync_tree(root):
    count = 0
    for dirpath, _dirs, files in os.walk(root):
        for name in files:
            fd = os.open(os.path.join(dirpath, name), os.O_RDONLY)
            try:
                os.fsync(fd)
                count += 1
            finally:
                os.close(fd)
    return count
