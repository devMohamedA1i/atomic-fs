"""Crash-safe atomic file operations."""

from .core import atomic_write, atomic_write_text, fsync_tree, read_atomic, swap_directories

__version__ = "0.1.0"
__all__ = [
    "atomic_write",
    "atomic_write_text",
    "fsync_tree",
    "read_atomic",
    "swap_directories",
]
