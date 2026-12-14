import hashlib
import os
import shutil
import zipfile

import pytest

from native import EXE, ROOT, contents, run


@pytest.fixture
def standalone(tmp_path):
    exe = tmp_path / EXE.name
    shutil.copy2(EXE, exe)
    env = dict(os.environ, PRAXIS_HOME=str(tmp_path / "cache"), PATH="",
               DOTNET_ROOT=str(tmp_path / "no-runtime"))

    def invoke(*args, code=0):
        return run(tmp_path, *args, code=code, exe=exe, env=env, local=False)
    return invoke


def pack(root, path):
    run(root, "pack", path)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_standalone_export_and_cache(tmp_path, standalone):
    assert "pull" in standalone("--help")
    assert "No cached" in standalone("check", code=2)
    archive = tmp_path / "release.zip"
    sha = pack(ROOT, archive)
    with zipfile.ZipFile(archive) as z:
        assert sorted(z.namelist()) == sorted(contents(ROOT / "harness"))
    standalone("import", archive, sha)
    archive.unlink()
    standalone("check")
    standalone("export", "zcode", "out")
    out = tmp_path / "out"
    assert (out / ".zcode/agents/worker.md").is_file()
    assert (out / ".agents/skills/code-review/SKILL.md").is_file()
    assert not (out / ".codex").exists()
    before = contents(out)
    standalone("export", "codex", "out", code=2)
    assert before == contents(out)
    standalone("build")
    standalone("check", "--built")
    (tmp_path / "cache" / (sha + ".zip")).write_bytes(b"tampered")
    assert "SHA-256" in standalone("check", code=2)


def test_rollback(tmp_path, standalone):
    archive = tmp_path / "a.zip"
    sha = pack(ROOT, archive)
    standalone("import", archive, sha)
    shutil.copytree(ROOT / "harness", tmp_path / "harness")
    with (tmp_path / "harness/core.md").open("a") as f:
        f.write("\nLocal trial.\n")
    second = tmp_path / "b.zip"
    other = pack(tmp_path, second)
    assert sha != other
    standalone("import", second, other)
    assert "* " + other in standalone("list")
    standalone("export", "codex", "v2")
    standalone("use", sha)
    assert "* " + sha in standalone("list")
    standalone("export", "codex", "v1")
    for version in ["v1", "v2"]:
        text = (tmp_path / version / ".codex/AGENTS.md").read_text(encoding="utf8")
        assert ("Local trial." in text) == (version == "v2")


@pytest.mark.parametrize("bad", ["digest", "escape", "duplicate", "invalid", "secret"])
def test_rejected_update_keeps_cache(tmp_path, standalone, bad):
    archive = tmp_path / "release.zip"
    sha = pack(ROOT, archive)
    standalone("import", archive, sha)
    before = contents(tmp_path / "cache")
    if bad == "invalid":
        archive.write_bytes(b"not a zip")
    elif bad != "digest":
        with zipfile.ZipFile(archive, "a") as z:
            z.writestr({"escape": "../outside", "duplicate": "CORE.md", "secret": ".env"}[bad], "bad")
    digest = "0" * 64 if bad == "digest" else hashlib.sha256(archive.read_bytes()).hexdigest()
    standalone("import", archive, digest, code=2)
    assert contents(tmp_path / "cache") == before
    assert not (tmp_path / "outside").exists()
    standalone("check")
