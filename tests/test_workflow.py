"""Check the files that users copy into their client directories."""

import re
import tomllib
from pathlib import Path

import yaml


HARNESS = Path(__file__).resolve().parents[1] / "harness"
SHARED = HARNESS / ".agents"
SKILLS = SHARED / "skills"
CODEX = HARNESS / ".codex"


def frontmatter(path):
    prefix, header, body = path.read_text(encoding="utf-8").split("---\n", 2)
    assert not prefix and body.strip(), path
    return yaml.safe_load(header), body.strip()


def test_native_roles():
    roles = {"explorer", "worker", "reviewer"}
    assert {p.stem for p in (CODEX / "agents").glob("*.toml")} == roles
    for name in roles:
        codex = tomllib.loads((CODEX / f"agents/{name}.toml").read_text(encoding="utf-8"))
        assert codex["name"] == name
        assert codex["description"].strip()
        assert codex["developer_instructions"].strip()
        assert {"model", "model_reasoning_effort"}.isdisjoint(codex)
        if name == "worker":
            assert "sandbox_mode" not in codex
        else:
            assert codex["sandbox_mode"] == "read-only"


def test_engineering_rules():
    codex = (CODEX / "AGENTS.md").read_text(encoding="utf-8")
    core, codex_rules = codex.split("### Codex\n")
    priority = ("user's current request", "project configuration", "established project conventions", "skill defaults")
    positions = [core.index(term) for term in priority]
    assert positions == sorted(positions)
    assert "](model-selection.md)" in codex_rules
    selection = (CODEX / "model-selection.md").read_text(encoding="utf-8")
    for term in ("list_agent_models", "`reasoning_effort`"):
        assert term in selection and term not in core
    for term in ("`wait_agent`", "`model_reasoning_effort`",
                 "`agent_type`", 'fork_turns = "none"', "fork_context = false"):
        assert term in codex_rules and term not in core
    coordination = (SHARED / "coordination.md").read_text(encoding="utf-8")
    assert "wait_agent" not in coordination
    for text in (codex, coordination):
        assert "OpenAI" not in text and "Magpie" not in text
    assert "](../.agents/coordination.md)" in core
    assert "](../.agents/CATALOG.md)" in core
    for name in ("debug", "review", "verify",
                 "perf", "architect", "tdd"):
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
        fields, body = frontmatter(folder / "SKILL.md")
        assert fields["name"] == name and fields["description"].strip()
        assert len(fields["description"]) <= 250, name
        manual = fields.get("disable-model-invocation", False)
        assert isinstance(manual, bool)
        assert fields["description"].startswith("Only on explicit request.") is manual, name
        if manual:
            assert body.startswith(f"Proceed only if the user asked to run `{name}`."), name
        entry = f"[{name}](skills/{name}/SKILL.md)"
        assert (explicit.count(entry), automatic.count(entry)) == (manual, not manual)
        assert f"{entry}  {fields['description']}" in catalog
        config = folder / "agents/openai.yaml"
        if manual or config.exists():
            ui = yaml.safe_load(config.read_text(encoding="utf-8"))
            implicit = ui.get("policy", {}).get("allow_implicit_invocation", True)
            assert implicit is (not manual)
    assert set(re.findall(r"\]\(skills/([^/]+)/SKILL\.md\)", catalog)) == names
    assert set(re.findall(r"\]\(skills/([^/]+)/SKILL\.md\)", explicit)) == {
        "bro", "correct", "deepen", "grill-me", "grill-with-docs", "handoff", "implement",
        "implement-spec", "no-prose", "praxis-help", "reflect", "reframe", "setup-praxis",
        "setup-verification", "sharpen", "teach", "to-questionnaire", "to-spec", "to-tickets",
        "triage", "wayfinder",
    }
    assert set(re.findall(r"\]\(skills/([^/]+)/SKILL\.md\)", automatic)) == {
        "architect", "arena", "debug", "grilling", "how", "model-domain", "perf", "pr",
        "prototype", "research", "resolve-conflicts", "review", "tdd", "verify", "why",
        "wizard", "write-for-agents",
    }
    assert b"Copyright (c) 2026 Matt Pocock" in (SHARED / "LICENSE.mattpocock").read_bytes()
    for resource in ("pr/references/credits.md", "wizard/template.sh", "tdd/mocking.md",
                     "debug/scripts/hitl-loop.template.sh"):
        assert (SKILLS / resource).read_bytes()


def test_spec_and_ticket_delivery():
    for name in ("to-spec", "to-tickets"):
        _, body = frontmatter(SKILLS / name / "SKILL.md")
        assert "Always read and follow the [delivery rules](../issue-tracker.md)" in body
        assert "Default to a local draft" not in body
        assert "Return the approved breakdown inline by default" not in body

    rules = (SKILLS / "issue-tracker.md").read_text(encoding="utf-8")
    for term in (
        "docs/agents/issue-tracker.md", "GitHub", "GitLab", "Local Markdown", "draft only",
        "ask where to deliver", "standing user authorization", "Never fall back to local files",
    ):
        assert term in rules


def test_tracker_lookup_precedes_local_planning():
    for name in ("implement", "implement-spec", "triage", "wayfinder"):
        _, body = frontmatter(SKILLS / name / "SKILL.md")
        assert "](../issue-tracker.md)" in body.split("\n\n")[1], name

    rules = (SKILLS / "issue-tracker.md").read_text(encoding="utf-8")
    assert "failed or incomplete query" in rules
    assert "docs/agents/triage-labels.md" in rules
    _, spec = frontmatter(SKILLS / "implement-spec/SKILL.md")
    assert spec.index("child tickets") < spec.index("derive slices")
    assert "If tickets are absent, derive the slices locally" not in spec


def test_wayfinder_and_triage_respect_tracker_storage():
    _, wayfinder = frontmatter(SKILLS / "wayfinder/SKILL.md")
    assert "Wayfinding operations" in wayfinder
    assert "locally or inline" not in wayfinder
    assert "Local Markdown" in wayfinder and "draft only" in wayfinder
    assert "project's label mapping" in wayfinder
    assert wayfinder.count("wayfinder:map") == wayfinder.count("wayfinder:<type>") == 1
    assert "only labels a map" not in wayfinder
    _, triage = frontmatter(SKILLS / "triage/SKILL.md")
    assert "GitLab" in triage and "MR" in triage
    assert "write to `.out-of-scope/`, link to it" not in triage
    rejection = (SKILLS / "triage/references/out-of-scope.md").read_text(encoding="utf-8")
    assert "only when the project explicitly" in rejection
    brief = (SKILLS / "triage/references/agent-brief.md").read_text(encoding="utf-8")
    assert "GitLab" in brief.split("\n\n")[1]


def test_setup_preserves_existing_project_choices():
    _, setup = frontmatter(SKILLS / "setup-praxis/SKILL.md")
    assert "existing PR/MR request-surface flags" in setup
    assert "existing role-to-label mappings" in setup
    assert "`.scratch/` directory does not select a tracker" in setup
    assert "keep both in sync" in setup
    assert "If `CLAUDE.md` exists, edit it" not in setup
    assert "](../issue-tracker.md)" in setup


def test_project_glossary_and_local_output_defaults():
    for path in (
        "setup-praxis/SKILL.md",
        "setup-praxis/domain.md",
        "deepen/SKILL.md",
        "model-domain/SKILL.md",
    ):
        text = (SKILLS / path).read_text(encoding="utf-8")
        assert "CONTEXT.md" in text and "GLOSSARY.md" in text, path
        assert "context map" in text, path
    _, review = frontmatter(SKILLS / "deepen/SKILL.md")
    assert "read-only apart from the report" in review
    assert "Never create a second glossary" in review
    assert review.index("configured report path") < review.index("OS temp directory")
    for name in ("pr", "tdd", "bro"):
        _, body = frontmatter(SKILLS / name / "SKILL.md")
        assert "project's glossary" in body, name
    for name in ("handoff", "prototype", "teach", "to-questionnaire"):
        _, body = frontmatter(SKILLS / name / "SKILL.md")
        assert "requested or project-configured" in body, name


def test_skill_names_and_references():
    for name in ("verify", "setup-verification"):
        _, body = frontmatter(SKILLS / name / "SKILL.md")
        assert "docs/agents/verification.md" in body
    for path in SKILLS.rglob("*.md"):
        if path.name != "SKILL.md":
            assert re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", path.stem), path


def test_local_links_and_automatic_routes():
    instructions = {CODEX / "AGENTS.md", SHARED / "coordination.md"}
    for path in set(CODEX.rglob("*.md")) | set(SHARED.rglob("*.md")):
        roots = (CODEX, SHARED) if path.is_relative_to(CODEX) else (SHARED,)
        if path.is_relative_to(SKILLS):
            roots = (SKILLS, SHARED / "CATALOG.md")
        text = re.sub(r"(?ms)^```.*?^```[ \t]*$", "", path.read_text(encoding="utf-8"))
        for link in re.findall(r"\]\(([^)]+)\)", text):
            if link.startswith(("https://", "http://", "#")):
                continue
            target = (path.parent / link.split("#")[0]).resolve()
            assert target.is_file() and any(target.is_relative_to(root) for root in roots), (path, link)
            if path in instructions and target.name == "SKILL.md":
                fields, _ = frontmatter(target)
                assert not fields.get("disable-model-invocation"), (path, link)
