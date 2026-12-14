import base64
import hashlib
import json
import os
import shutil

import pytest

from native import ROOT, contents, run


@pytest.fixture
def client(tmp_path):
    user = tmp_path / "用户 profile"
    user.mkdir()
    env = dict(os.environ, PRAXIS_HOME=str(tmp_path / "cache"), PRAXIS_USER_HOME=str(user))

    def invoke(*args, code=0):
        return run(tmp_path, *args, code=code, local=False, env=env)

    def select(root, name):
        archive = tmp_path / name
        run(root, "pack", archive)
        digest = hashlib.sha256(archive.read_bytes()).hexdigest()
        invoke("import", archive, digest)
        return digest

    first = select(ROOT, "initial.zip")
    return user, invoke, select, first


def test_shared_lifetime_and_backup(client):
    user, call, _, sha = client
    original = {
        ".zcode/AGENTS.md": b"old user instruction\r\n",
        ".zcode/agents/worker.md": b"user worker",
        ".codex/config.toml": b"model = 'local'",
        ".agents/skills/private/SKILL.md": b"---\nname: private\n---\ncustom",
    }
    for key, data in original.items():
        path = user / key
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    assert "Not installed" in call("status")
    assert "Existing files" in call("install", "zcode", code=2)
    assert ".zcode/AGENTS.md" in call("install", "zcode", "--dry-run", "--replace")
    assert contents(user) == original
    call("install", "zcode", "--replace")
    assert sha in call("status")
    assert not (user / ".codex/AGENTS.md").exists()
    assert "Already installed" in call("install", "zcode")
    call("install", "codex")
    assert "codex, zcode" in call("status")
    call("uninstall", "zcode")
    assert (user / ".zcode/AGENTS.md").read_bytes() == original[".zcode/AGENTS.md"]
    assert (user / ".codex/agents/worker.toml").is_file()
    assert (user / ".agents/skills/implement/SKILL.md").is_file()
    call("uninstall")
    assert "Not installed" in call("status")
    assert contents(user) == original
    assert not (user / ".agents/skills/implement").exists()


def test_upgrade_and_rollback(client, tmp_path):
    user, call, select, sha = client
    call("install", "both")
    initial = contents(user)
    shutil.copytree(ROOT / "harness", tmp_path / "harness")
    with (tmp_path / "harness/core.md").open("a") as f:
        f.write("\nSecond revision\n")
    other = select(tmp_path, "next.zip")
    call("update", "--dry-run")
    assert contents(user) == initial
    call("update", "--offline")
    assert f"Previous: {sha}" in call("status")
    for name in ["codex", "zcode"]:
        assert b"Second revision" in (user / f".{name}/AGENTS.md").read_bytes()
    assert other in call("status")
    call("rollback")
    assert contents(user) == initial
    assert "No previous" in call("rollback", code=2)
    call("uninstall")
    assert not list(user.iterdir())


def test_drift_prevents_loss(client):
    user, call, _, _ = client
    call("install", "codex")
    (user / ".codex/AGENTS.md").write_bytes(b"my edits")
    before = contents(user)
    assert ".codex/AGENTS.md" in call("status", code=1)
    for action in [("update", "--offline"), ("uninstall",), ("install", "both", "--replace")]:
        assert "Modified" in call(*action, code=2)
        assert contents(user) == before


@pytest.mark.parametrize("key", [".agents/skills/other", ".codex/skills/other", ".agents/skills/tdd"])
def test_foreign_skill_collision(client, key):
    user, call, _, _ = client
    folder = user / key
    folder.mkdir(parents=True)
    (folder / "SKILL.md").write_text("---\nname: tdd\n---\nthird-party")
    before = contents(user)
    assert "Conflicting skills" in call("install", "codex", "--replace", code=2)
    assert contents(user) == before


def test_linked_target_rejected(client, tmp_path):
    user, call, _, _ = client
    external = tmp_path / "unrelated"
    external.mkdir()
    if os.name == "nt":
        import _winapi
        _winapi.CreateJunction(str(external), str(user / ".codex"))
    else:
        (user / ".codex").symlink_to(external, target_is_directory=True)
    assert "Linked" in call("install", "codex", code=2)
    assert not list(external.iterdir())
    assert not (user / ".agents").exists()


def test_undo_partial_write(client):
    user, call, _, _ = client
    # The last platform's agents directory is blocked by an existing regular file.
    (user / ".zcode").mkdir()
    (user / ".zcode/agents").write_bytes(b"unrelated")
    before = contents(user)
    call("install", "both", code=2)
    assert contents(user) == before
    assert "Not installed" in call("status")


def test_recover_interrupted_install_preserves_user_edits(client, tmp_path):
    user, call, _, _ = client
    path = user / ".codex/AGENTS.md"
    path.parent.mkdir()
    path.write_bytes(b"user edit after interruption")
    journal = tmp_path / "cache/pending.json"
    change = {"Key": ".codex/AGENTS.md",
              "Before": base64.b64encode(b"original").decode(),
              "After": base64.b64encode(b"partial").decode()}
    journal.write_text(json.dumps({"Home": str(user), "PriorState": None, "Changes": [change]}))
    assert "Pending" in call("status", code=2)
    assert "preserve local edits" in call("install", "codex", code=2)
    assert path.read_bytes() == b"user edit after interruption"
    path.write_bytes(b"partial")
    assert "Existing files" in call("install", "codex", code=2)
    assert path.read_bytes() == b"original"
    assert not journal.exists()
