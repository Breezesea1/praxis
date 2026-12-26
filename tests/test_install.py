import base64
import gzip
import hashlib
import json
import os
import shutil
import subprocess
import sys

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
    assert not (user / ".codex/praxis/magpie_v2.py").exists()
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


def test_installed_magpie_check(client):
    user, call, _, _ = client
    call("install", "codex")
    script = user / ".codex/praxis/magpie_v2.py"
    logs = user / ".config/magpie/routing"
    logs.mkdir(parents=True)
    env = dict(os.environ, HOME=str(user), USERPROFILE=str(user), CODEX_THREAD_ID="current-ab")
    parent = dict(session="history", status=200, provider="one", served="parent")
    child = dict(session="history", kind="collab_spawn", model="one/auto/m",
                 provider="one", served="m", status=200, sealedTask=True)
    rejection = dict(session="history", kind="collab_spawn", model="one/group/m",
                     status=400, error="sealed subagent task")

    def event(second, record, **overrides):
        stamp = f"2026-01-01T00:00:{second:02}Z"
        return json.dumps(dict(record, time=stamp, **overrides)) + "\n"

    with gzip.open(logs / "old.jsonl.gz", "wt") as archive:
        archive.write(event(0, parent))
        archive.write(event(1, child, model="one/group/m"))
        archive.write(event(2, child, model="codex/m", provider="codex"))
    live = logs / "today.jsonl"
    live.write_text("".join([
        event(8, parent, session="current-ab", kind="agent_created_thread"),
        event(7, child, model="one/other/m"),
        event(6, parent, provider="two"),
        event(5, rejection),
        event(4, child, model="one/mismatch/m", provider="two"),
        event(4, child, model="one/auto/alias"),
        event(4, child, model="one/unsealed/m", sealedTask=False),
        event(3, child, prompt="private"),
    ]))
    command = [sys.executable, "-ISB", script]
    before = contents(user)
    assert json.loads(subprocess.check_output(command, env=env)) == {
        "parent": ["one", "parent"], "thread_byte": 171,
        "confirmed": ["codex/m", "one/auto/m"], "rejected": ["one/group/m"],
    }
    assert contents(user) == before
    with live.open("a") as stream:
        stream.write(event(9, child, session="current-ab", model="one/group/m"))
    assert "one/group/m" in json.loads(subprocess.check_output(command, env=env))["confirmed"]
    env["CODEX_THREAD_ID"] = "unknown-ab"
    missing = subprocess.run(command, env=env, capture_output=True)
    assert missing.returncode != 0 and not missing.stdout


def test_magpie_script_collision_preserves_existing_file(client):
    user, call, _, _ = client
    script = user / ".codex/praxis/magpie_v2.py"
    script.parent.mkdir(parents=True)
    script.write_bytes(b"local script")
    assert "Existing files" in call("install", "codex", "--replace", code=2)
    assert contents(user) == {".codex/praxis/magpie_v2.py": b"local script"}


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


def test_codex_preferences_follow_managed_role(client, tmp_path):
    user, call, select, first = client
    call("install", "both")
    role = user / ".codex/agents/explorer.toml"
    stock = role.read_bytes()
    prefs = b"model = 'provider/test-1'\nmodel_reasoning_effort = \"low\"\n"
    role.write_bytes(prefs + stock)
    assert first in call("status")
    shutil.copytree(ROOT / "harness", tmp_path / "harness")
    with (tmp_path / "harness/roles/explorer.md").open("a") as f:
        f.write("\nUpdated instructions.\n")
    other = select(tmp_path, "next.zip")
    call("update", "--dry-run")
    assert role.read_bytes() == prefs + stock
    call("update", "--offline")
    updated = role.read_bytes()
    assert other in call("status")
    assert updated.startswith(prefs) and b"Updated instructions." in updated
    role.write_bytes(updated.replace(b'"low"', b'"high"'))
    call("rollback")
    saved = prefs.replace(b'"low"', b'"high"') + stock
    assert role.read_bytes() == saved
    call("uninstall", "zcode")
    assert first in call("status")
    call("uninstall")
    assert not role.exists()
    assert [p.read_bytes() for p in (tmp_path / "cache").glob("explorer-*.toml")] == [saved]


@pytest.mark.parametrize("pref", [b'model = "local/test"\n', b'model_reasoning_effort = "high"\n'])
def test_codex_single_lock_can_be_removed_before_rollback(client, tmp_path, pref):
    user, call, select, _ = client
    call("install", "codex")
    role = user / ".codex/agents/worker.toml"
    stock = role.read_bytes()
    role.write_bytes(pref + stock)

    shutil.copytree(ROOT / "harness", tmp_path / "harness")
    with (tmp_path / "harness/roles/worker.md").open("ab") as f:
        f.write(b"\nUpdated instructions.\n")
    select(tmp_path, "next.zip")
    call("update", "--offline")
    updated = role.read_bytes()
    assert updated.startswith(pref) and b"Updated instructions." in updated

    role.write_bytes(updated.removeprefix(pref))
    call("status")
    call("rollback")
    assert role.read_bytes() == stock


def test_codex_preferences_do_not_hide_drift(client):
    user, call, _, _ = client
    call("install", "codex")
    role = user / ".codex/agents/reviewer.toml"
    stock = role.read_bytes()
    pref = b'model = "test"\n'
    for edit in [pref + stock, stock.replace(b"read-only", b"workspace-write"),
                 stock.replace(b"'''\n", b"'''\n" + pref, 1), b"other = true\n" + stock]:
        role.write_bytes(pref + edit)
        assert "reviewer.toml" in call("status", code=1)
        assert "Modified" in call("uninstall", code=2)
        assert role.read_bytes() == pref + edit


def test_zcode_preferences_follow_managed_role(client, tmp_path):
    user, call, select, first = client
    role = user / ".zcode/agents/explorer.md"
    role.parent.mkdir(parents=True)
    role.write_bytes(b"pre-install role")
    call("install", "zcode", "--replace")
    stock = role.read_text(encoding="utf-8")
    custom = stock.replace("name: explorer", 'name: "explorer"\ncolor: yellow\nmodel: local/a\nthoughtLevel: low')
    custom = custom.replace("- Read\n- Grep\n- Glob", "  - Read\n  - Grep\n  - Glob")
    role.write_bytes(custom.replace("\n", "\r\n").encode())
    assert first in call("status")
    call("install", "codex")
    call("uninstall", "codex")
    assert role.read_text(encoding="utf-8") == custom
    shutil.copytree(ROOT / "harness", tmp_path / "harness")
    with (tmp_path / "harness/roles/explorer.md").open("a") as f:
        f.write("\nNew role instructions.\n")
    other = select(tmp_path, "next.zip")
    before = contents(user)
    assert "explorer.md" in call("update", "--dry-run")
    assert contents(user) == before
    call("update", "--offline")
    assert other in call("status")
    updated = role.read_text(encoding="utf-8")
    for text in ['model: "local/a"', 'color: "yellow"', 'thoughtLevel: "low"', "New role instructions."]:
        assert text in updated
    role.write_text(updated.replace("local/a", "local/b"), encoding="utf-8")
    call("rollback")
    assert first in call("status")
    saved = role.read_bytes()
    assert b"local/b" in saved and b"New role instructions." not in saved
    cache = tmp_path / "cache"
    (cache / f"{first}.zip").unlink()
    call("uninstall", "--dry-run")
    assert not list(cache.glob("explorer-*.md"))
    call("uninstall")
    assert role.read_bytes() == b"pre-install role"
    assert [p.read_bytes() for p in cache.glob("explorer-*.md")] == [saved]


@pytest.mark.parametrize("old,new", [
    ("- Read", "- Write"), ("injectAgentsMd: true", "injectAgentsMd: false"),
    ("name: reviewer", "name: explorer"), ("description:", "extra: true\ndescription:"),
    ("model: custom", "model: [custom]"), ("model: custom", "model: x\nmodel: y"),
    ("injectAgentsMd: true", "injectAgentsMd: !!str true"),
    ("model: custom", "model: ["), ("\n---\n\n", "\n---\n\nChanged. "),
])
def test_zcode_preferences_do_not_hide_drift(client, old, new):
    user, call, _, _ = client
    call("install", "both")
    path = user / ".zcode/agents/reviewer.md"
    text = path.read_text(encoding="utf-8").replace("name:", "model: custom\nname:", 1)
    assert old in text
    path.write_text(text.replace(old, new, 1), encoding="utf-8")
    before = contents(user)
    assert "reviewer.md" in call("status", code=1)
    assert "Modified" in call("uninstall", code=2)
    assert contents(user) == before
