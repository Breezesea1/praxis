import shutil
import subprocess
from pathlib import Path

import pytest

from native import load_cases, run


ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("case", load_cases(ROOT), ids=lambda c: c["id"])
def test_isolated_fixture(case, tmp_path, monkeypatch):
    shutil.copytree(ROOT / "tests/evals", tmp_path / "tests/evals")
    with monkeypatch.context() as env:
        env.setenv("GIT_INDEX_FILE", str(tmp_path / "outside-index"))
        path, prompt = run(tmp_path, "prepare", case["id"]).splitlines()
        folder = Path(path)
    assert folder.parent == tmp_path / "work"
    assert prompt == case["prompt"]
    assert not (tmp_path / "outside-index").exists()
    status = subprocess.check_output(
        ["git", "-c", f"safe.directory={folder.as_posix()}", "-c", "core.longpaths=true",
         "status", "--porcelain"],
        cwd=folder, text=True,
    )
    if case["id"] == "review-uncommitted":
        assert set(status.splitlines()) == {"M  README.md", " M page.py", "?? labels.py"}
    elif case["id"] == "ordinary-edit":
        assert status == "?? notes.txt\n"
    else:
        assert not status


def test_unknown_scenario_cannot_select_a_path(tmp_path):
    shutil.copytree(ROOT / "tests/evals", tmp_path / "tests/evals")
    assert "Unknown scenario" in run(tmp_path, "prepare", "../", code=2)
    assert not (tmp_path / "work").exists()
