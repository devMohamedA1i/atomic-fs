import json

from sys_atomic_fs import atomic_write_text, fsync_tree, read_atomic, swap_directories
from sys_atomic_fs.cli import main


def test_atomic_write_and_overwrite(tmp_path):
    target = tmp_path / "config.txt"
    atomic_write_text(target, "v1")
    assert read_atomic(target) == b"v1"
    atomic_write_text(target, "v2-longer-content")
    assert read_atomic(target) == b"v2-longer-content"
    leftovers = [p for p in tmp_path.iterdir() if ".tmp-" in p.name]
    assert leftovers == []


def test_directory_swap(tmp_path):
    new_dir = tmp_path / "new"
    new_dir.mkdir()
    (new_dir / "file.txt").write_text("fresh")
    target = tmp_path / "app"
    target.mkdir()
    (target / "file.txt").write_text("stale")
    result = swap_directories(new_dir, target)
    assert result["swapped"] is True
    assert (target / "file.txt").read_text() == "fresh"
    assert (tmp_path / "app.old" / "file.txt").read_text() == "stale"
    assert fsync_tree(target) == 1


def test_cli(tmp_path, capsys):
    target = str(tmp_path / "out.txt")
    assert main(["--target", target, "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["content"] == "crash-safe\n"
