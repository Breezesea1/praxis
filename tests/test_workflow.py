"""Check the files that users copy into their client directories."""

import re
import tomllib
from pathlib import Path

import yaml


HARNESS = Path(__file__).resolve().parents[1] / "harness"
SHARED = HARNESS / ".agents"
SKILLS = SHARED / "skills"
CODEX = HARNESS / ".codex"
ZCODE = HARNESS / ".zcode"


def frontmatter(path):
    prefix, header, body = path.read_text(encoding="utf-8").split("---\n", 2)
    assert not prefix and body.strip(), path
    return yaml.safe_load(header), body.strip()


def test_native_roles():
    roles = {"explorer", "worker", "reviewer"}
    assert {p.stem for p in (CODEX / "agents").glob("*.toml")} == roles
    assert {p.stem for p in (ZCODE / "agents").glob("*.md")} == roles
    for name in roles:
        codex = tomllib.loads((CODEX / f"agents/{name}.toml").read_text(encoding="utf-8"))
        zcode, body = frontmatter(ZCODE / f"agents/{name}.md")
        assert codex["name"] == zcode["name"] == name
        assert codex["description"] == zcode["description"]
        assert codex["developer_instructions"].strip() == body
        assert {"model", "model_reasoning_effort"}.isdisjoint(codex)
        assert zcode["injectAgentsMd"] is True
        if name == "worker":
            assert "tools" not in zcode and "sandbox_mode" not in codex
        else:
            assert codex["sandbox_mode"] == "read-only"
            assert set(zcode["tools"]) == {"Read", "Grep", "Glob"}


def test_shared_engineering_rules():
    codex = (CODEX / "AGENTS.md").read_text(encoding="utf-8")
    zcode = (ZCODE / "AGENTS.md").read_text(encoding="utf-8")
    core, codex_rules = codex.split("### Codex\n")
    zcode_core, zcode_rules = zcode.split("### ZCode\n")
    assert core == zcode_core
    assert "EnterPlanMode" in zcode_rules and "EnterPlanMode" not in codex
    for term in ("list_agent_models", "`model`", "`reasoning_effort`", "OpenAI"):
        assert term in codex_rules and term not in zcode
    assert "](../.agents/coordination.md)" in core
    assert "](../.agents/CATALOG.md)" in core
    for name in ("diagnosing-bugs", "code-review", "verification",
                 "performance-engineering", "codebase-design", "tdd"):
        assert f"](../.agents/skills/{name}/SKILL.md)" in core


def test_skill_catalog_and_invocation_policy():
    catalog = (SHARED / "CATALOG.md").read_text(encoding="utf-8")
    explicit, automatic = catalog.split("## Available on demand")
    names = set()
    for folder in SKILLS.iterdir():
        if not folder.is_dir():
            continue
        name = folder.name
        names.add(name)
        fields, _ = frontmatter(folder / "SKILL.md")
        assert fields["name"] == name and fields["description"].strip()
        manual = fields.get("disable-model-invocation", False)
        assert isinstance(manual, bool)
        entry = f"[{name}](skills/{name}/SKILL.md)"
        assert (explicit.count(entry), automatic.count(entry)) == (manual, not manual)
        assert f"{entry}  {fields['description']}" in catalog
        config = folder / "agents/openai.yaml"
        if manual or config.exists():
            ui = yaml.safe_load(config.read_text(encoding="utf-8"))
            implicit = ui.get("policy", {}).get("allow_implicit_invocation", True)
            assert implicit is (not manual)
    assert set(re.findall(r"\]\(skills/([^/]+)/SKILL\.md\)", catalog)) == names
    for name in ("implement", "grill-me", "writing-great-skills", "to-spec"):
        assert f"/{name}/" in explicit
    for name in ("resolving-merge-conflicts", "tdd", "verification", "code-review"):
        assert f"/{name}/" in automatic
    assert b"Copyright (c) 2026 Matt Pocock" in (SHARED / "LICENSE.mattpocock").read_bytes()
    for resource in ("pr/CREDITS.md", "wizard/template.sh", "tdd/mocking.md",
                     "diagnosing-bugs/scripts/hitl-loop.template.sh"):
        assert (SKILLS / resource).read_bytes()


def test_local_links_and_automatic_routes():
    instructions = {CODEX / "AGENTS.md", ZCODE / "AGENTS.md", SHARED / "coordination.md"}
    for path in instructions | set(SHARED.rglob("*.md")):
        text = re.sub(r"(?ms)^```.*?^```[ \t]*$", "", path.read_text(encoding="utf-8"))
        for link in re.findall(r"\]\(([^)]+)\)", text):
            if link.startswith(("https://", "http://", "#")):
                continue
            target = (path.parent / link.split("#")[0]).resolve()
            root = SKILLS if path.is_relative_to(SKILLS) else SHARED
            assert target.is_relative_to(root) and target.is_file(), (path, link)
            if path in instructions and target.name == "SKILL.md":
                fields, _ = frontmatter(target)
                assert not fields.get("disable-model-invocation"), (path, link)
