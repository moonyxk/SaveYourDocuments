from pathlib import Path

import pytest

from syd.config import resolve_safe_dir, resolve_ui_dir


def test_ui_dir_accepts_parent_relative_paths(tmp_path, monkeypatch) -> None:
    repo = tmp_path / "repo"
    backend_dir = repo / "backend"
    ui_dir = repo / "frontend" / "dist"
    backend_dir.mkdir(parents=True)
    ui_dir.mkdir(parents=True)
    monkeypatch.chdir(backend_dir)

    assert resolve_ui_dir(Path("..") / "frontend" / "dist") == ui_dir.resolve()


def test_safe_data_dir_still_rejects_parent_relative_paths() -> None:
    with pytest.raises(ValueError, match="Relative Pfadsprünge"):
        resolve_safe_dir(Path("..") / "data")
