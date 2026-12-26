import json
import shutil
import tomllib
from pathlib import Path

import pytest
import yaml

from native import ROOT, SKILLS, build, contents, run


@pytest.fixture
def repo(tmp_path):
    shutil.copytree(ROOT / "harness", tmp_path / "harness")
    shutil.copytree(ROOT / "tests/evals", tmp_path / "tests/evals")
    return tmp_path


def test_native_roles_and_shared_skills(repo):
    files = contents(build(repo))
    for name in ("explorer", "worker", "reviewer"):
        codex = tomllib.loads(files[f".codex/agents/{name}.toml"].decode())
        _, front, body = files[f".zcode/agents/{name}.md"].decode().split("---\n", 2)
        zcode = yaml.safe_load(front)
        assert codex["name"] == zcode["name"] == name
        assert codex["description"] == zcode["description"]
        assert codex["developer_instructions"].strip() == body.strip()
        assert {"model", "model_reasoning_effort"}.isdisjoint(codex)
        assert zcode["injectAgentsMd"] is True
        if name == "worker":
            assert "tools" not in zcode and "sandbox_mode" not in codex
        else:
            assert codex["sandbox_mode"] == "read-only"
            assert set(zcode["tools"]) == {"Read", "Grep", "Glob"}
    for name in ("verification", "performance-engineering"):
        data = files[f".agents/skills/{name}/SKILL.md"].decode()
        assert yaml.safe_load(data.split("---\n")[1])["name"] == name
    assert b"EnterPlanMode" not in files[".codex/AGENTS.md"]
    assert b"EnterPlanMode" in files[".zcode/AGENTS.md"]
    for term in (b"list_agent_models", b"`model`", b"`reasoning_effort`", b"OpenAI"):
        assert term in files[".codex/AGENTS.md"]
        assert term not in files[".zcode/AGENTS.md"]


def test_both_hosts_reach_shared_methods_directly(repo):
    files = contents(build(repo))
    assert not any("/workflows/" in path for path in files)
    assert files[".agents/coordination.md"]
    for host in ("codex", "zcode"):
        core = files[f".{host}/AGENTS.md"].decode()
        assert "](../.agents/coordination.md)" in core
        assert "](../.agents/CATALOG.md)" in core
        for name in ("diagnosing-bugs", "code-review", "verification",
                     "performance-engineering", "codebase-design", "tdd"):
            assert f"](../.agents/skills/{name}/SKILL.md)" in core


def test_coordination_requires_a_reachable_link(repo):
    (repo / "harness/core.md").write_text("No shared guidance.", encoding="utf-8")
    assert "coordination.md" in run(repo, "check", code=2)


def test_offline_skill_catalog_is_complete_and_exclusive(repo, monkeypatch):
    # Only harness sources and evaluation inputs are copied. Neither a reference clone nor an
    # installed skill manager may be required for building the distribution.
    monkeypatch.setenv("HOME", str(repo))
    monkeypatch.setenv("USERPROFILE", str(repo))
    files = contents(build(repo))
    catalog = files[".agents/CATALOG.md"].decode()
    explicit, automatic = catalog.split("## Available on demand")
    names = [Path(k).parent.name for k in files if k.endswith("/SKILL.md")]
    assert sorted(names) == sorted(SKILLS)
    for name in names:
        prefix = f".agents/skills/{name}"
        link = f"](skills/{name}/SKILL.md)"
        definition = files[f"{prefix}/SKILL.md"].decode()
        fields = yaml.safe_load(definition.split("---\n", 2)[1])
        manual = fields.get("disable-model-invocation", False)
        assert (link in explicit, link in automatic) == (manual, not manual)
        if manual:
            ui = yaml.safe_load(files[f"{prefix}/agents/openai.yaml"])
            assert ui["policy"]["allow_implicit_invocation"] is False
    for name in ("implement", "grill-me", "writing-great-skills", "to-spec"):
        assert f"/{name}/" in explicit
    for name in ("resolving-merge-conflicts", "tdd", "verification", "code-review"):
        assert f"/{name}/" in automatic
    assert b"Copyright (c) 2026 Matt Pocock" in files[".agents/LICENSE.mattpocock"]
    for resource in ("pr/CREDITS.md", "wizard/template.sh", "tdd/mocking.md",
                     "diagnosing-bugs/scripts/hitl-loop.template.sh"):
        assert files[f".agents/skills/{resource}"]


def test_missing_public_skill_fails_closed(repo):
    shutil.rmtree(repo / "harness/skills/retro")
    assert "retro" in run(repo, "check", code=2)


def test_conflicts_check_is_read_only_and_includes_renamed_skills(repo):
    existing = repo / "external"
    existing.mkdir()
    run(repo, "conflicts", existing)
    for folder, name in (("custom", "tdd"), ("implement", "other"), ("private", "private")):
        (existing / folder).mkdir()
        (existing / folder / "SKILL.md").write_text(
            f"---\nname: {name}\nauthor: external\n---\nlocal body\n", encoding="utf-8")
    before = {p: p.read_bytes() for p in existing.rglob("SKILL.md")}
    report = run(repo, "conflicts", existing, code=1)
    assert "custom: tdd" in report and "implement: implement" in report
    assert "private" not in report
    assert before == {p: p.read_bytes() for p in existing.rglob("SKILL.md")}
    assert not (repo / "dist").exists()
    run(repo, "conflicts", existing / "missing", code=2)


@pytest.mark.parametrize("target", ["../../core.md", "https-local.md", "../tdd/missing.md"])
def test_broken_or_external_resources_are_rejected(repo, target):
    skill = repo / "harness/skills/verification/SKILL.md"
    with skill.open("a", encoding="utf-8") as f:
        f.write(f"\n[reference]({target})\n")
    assert "broken skill link" in run(repo, "check", code=2)


def test_immutable_reproducible_build(repo):
    files = contents(build(repo))
    assert files == contents(build(ROOT))
    folder = build(repo)
    assert build(repo) == folder
    assert folder.parent == repo / "dist"
    manifest = json.loads((folder / "manifest.json").read_bytes())
    assert set(manifest) == files.keys() - {"manifest.json"}
    core = repo / "harness/core.md"
    core.write_text(core.read_text(encoding="utf-8") + "\nNew policy.\n", encoding="utf-8")
    new = build(repo)
    assert folder != new
    assert contents(folder) == files


@pytest.mark.parametrize("kind", ["extra", "missing", "changed"])
def test_drift_is_reported_without_overwriting(repo, kind):
    folder = build(repo)
    target = folder / ".codex/AGENTS.md"
    if kind == "extra":
        target = folder / "user.md"
    if kind == "missing":
        target.unlink()
    else:
        target.write_bytes(b"local")
    assert "Bundle drift" in run(repo, "build", code=2)
    assert not target.exists() if kind == "missing" else target.read_bytes() == b"local"


@pytest.mark.parametrize(("relative", "text", "error"), [
    ("roles/worker.md", "---\nname: wrong\ndescription: hi\n---\na", "expected name"),
    ("roles/reviewer.md", "---\nname: reviewer\ndescription: hi\ntools: [Write]\n---\na", "expected name"),
    ("skills/verification/SKILL.md", "---\nname: verification\ndescription: ''\n---\na", "description"),
    ("skills/implement/agents/openai.yaml", "policy: {allow_implicit_invocation: true}", "policy"),
    ("skills/pr/postinstall.py", "unregistered script", "Unsupported skill resource"),
    ("platforms/zcode.md", "[Old review](workflows/review.md)", "broken instruction link"),
    ("coordination.md", "[Missing](skills/unknown/SKILL.md)", "broken instruction link"),
    ("platforms/codex.md", "[Automatic](../.agents/skills/implement/SKILL.md)", "explicit-only"),
    ("orphan.md", "Unlinked", "Unpackaged"),
    ("roles/unknown.md", "Unregistered", "Unpackaged"),
])
def test_bad_sources_fail_before_any_writes(repo, relative, text, error):
    (repo / "harness" / relative).write_text(text, encoding="utf-8")
    assert error in run(repo, "check", code=2)
    assert not (repo / "dist").exists()


def test_cli_check_is_read_only_and_build_is_local(repo):
    run(repo, "check")
    run(repo, "check", "--built", code=2)
    assert not (repo / "dist").exists()
    folder = build(repo)
    run(repo, "check", "--built")
    assert folder.is_dir()
    run(repo, "eval", repo / "absent.json", code=2)
