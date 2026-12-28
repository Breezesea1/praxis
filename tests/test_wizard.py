import os
from pathlib import Path
import shutil
import subprocess

import pytest


TEMPLATE = Path(__file__).resolve().parents[1] / "harness/.agents/skills/wizard/template.sh"


@pytest.fixture
def bash():
    if os.name == "nt":
        # The Windows system bash is a WSL shim.
        git_bash = Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "Git/bin/bash.exe"
        if git_bash.is_file():
            return str(git_bash)
        pytest.skip("Git Bash is required on Windows")
    executable = shutil.which("bash")
    if executable is None:
        pytest.skip("Bash is required")
    return executable


def run_wizard(bash, tmp_path, stages, answers=""):
    template = TEMPLATE.read_text(encoding="utf-8")
    library, marker, _ = template.partition("run_wizard() {\n")
    _, entrypoint, _ = template.rpartition("run_wizard \"$@\"; exit\n")
    assert marker and entrypoint
    script = tmp_path / "wizard.sh"
    script.write_text(
        library + marker + "PATH=/usr/bin:/bin\nexport TMPDIR=.\nopen_url() { return 99; }\n"
        + stages + "\nfinish\n}\n" + entrypoint,
        encoding="utf-8",
        newline="\n",
    )
    env = {key: os.environ[key] for key in ("SystemRoot", "WINDIR") if key in os.environ}
    answers_path = tmp_path / "answers"
    answers_path.write_bytes(answers.encode("utf-8"))
    with answers_path.open("rb") as stdin:
        return subprocess.run(
            [bash, "--noprofile", "--norc", "wizard.sh"],
            cwd=tmp_path,
            env=env,
            stdin=stdin,
            capture_output=True,
            encoding="utf-8",
            timeout=15,
        )


@pytest.mark.parametrize(
    ("secret_writer", "variable_writer", "scope", "secret_command", "variable_command"),
    [
        (
            "set_secret", "set_var", "--repo example/demo --env test",
            "gh secret set HOST_TOKEN", "gh variable set",
        ),
        (
            "set_gitlab_secret", "set_gitlab_var", "--repo gitlab.example/team/demo --scope test",
            "glab variable set HOST_TOKEN --masked --raw", "glab variable set",
        ),
    ],
    ids=["github", "gitlab"],
)
def test_each_value_uses_only_its_destinations(
    bash, tmp_path, secret_writer, variable_writer, scope, secret_command, variable_command
):
    config = tmp_path / "config"
    config.mkdir()
    dotenv = config / "setup.env"
    dotenv.write_bytes(b"LOCAL='existing local'\r\nCI_SECRET='stale secret'\r\nCI_VAR='stale public'\r\n")

    result = run_wizard(
        bash,
        tmp_path,
        f"""
ENV_FILE=config/setup.env
grep() {{
  if [[ "$1" == -E ]]; then printf '%s\\n' "$2" >> local-reads.log; fi
  command grep "$@"
}}
mock_ci() {{
  {{
    printf '%s|' "$*"
    cat
    printf '\\n'
  }} >> ci.log
}}
gh() {{ mock_ci gh "$@"; }}
glab() {{ mock_ci glab "$@"; }}

ask LOCAL 'Local value' --local-default
write_env LOCAL "$LOCAL"
ask_secret CI_SECRET 'CI secret'
{secret_writer} HOST_TOKEN "$CI_SECRET" {scope}
ask CI_VAR 'CI variable'
{variable_writer} HOST_MODE "$CI_VAR" {scope}
ask BOTH 'Local and CI value'
write_env BOTH "$BOTH"
{variable_writer} BOTH "$BOTH" {scope}
ask_secret EPHEMERAL 'One-time value'
[[ "$EPHEMERAL" == 'in memory' ]]
""",
        "\n dummy secret \nnew public\nshared value\nin memory\n",
    )

    assert result.returncode == 0, result.stdout + result.stderr
    assert "Setup complete" in result.stdout
    assert "dummy secret" not in result.stdout + result.stderr
    assert (tmp_path / "local-reads.log").read_text().splitlines() == ["^LOCAL="]
    assert dotenv.read_text().splitlines() == [
        "CI_SECRET='stale secret'",
        "CI_VAR='stale public'",
        "LOCAL='existing local'",
        "BOTH='shared value'",
    ]
    assert not (tmp_path / ".env").exists()
    expected_calls = (
        f"{secret_command} {scope}| dummy secret \n"
        f"{variable_command} HOST_MODE {scope}|new public\n"
        f"{variable_command} BOTH {scope}|shared value\n"
    )
    assert (tmp_path / "ci.log").read_bytes() == expected_calls.encode("utf-8")


@pytest.mark.parametrize(
    ("tools", "writer", "target"),
    [
        (
            'glab() { cat > attempted; printf "failed with %s" "$(cat attempted)" >&2; return 1; }\n'
            'gh() { : > wrong-provider; }',
            "set_gitlab_secret",
            "GitLab CI/CD masked variable TOKEN",
        ),
        ("PATH=", "set_secret", "GitHub Actions secret TOKEN"),
    ],
    ids=["failed-cli", "missing-cli"],
)
def test_hosted_failure_never_writes_locally(bash, tmp_path, tools, writer, target):
    result = run_wizard(
        bash,
        tmp_path,
        f"""
{tools}
ask_secret TOKEN 'CI secret'
{writer} TOKEN "$TOKEN"
say 'Continued past the hosted write'
""",
        "dummy secret\n",
    )

    assert result.returncode == 1, result.stdout + result.stderr
    assert "Setup incomplete" in result.stdout
    assert f"- {target}" in result.stdout
    assert "Continued past the hosted write" in result.stdout
    assert "dummy secret" not in result.stdout + result.stderr
    assert not (tmp_path / ".env").exists()
    assert not (tmp_path / "wrong-provider").exists()
    if writer == "set_gitlab_secret":
        assert (tmp_path / "attempted").read_bytes() == b"dummy secret"


def test_manual_ci_destination_is_reported_as_pending(bash, tmp_path):
    result = run_wizard(bash, tmp_path, 'PATH=\npending_ci "Project CI settings: TOKEN"')

    assert result.returncode == 1, result.stdout + result.stderr
    assert "- Project CI settings: TOKEN" in result.stdout
    assert not (tmp_path / ".env").exists()


@pytest.mark.parametrize(
    ("writer", "scope", "label"),
    [
        ("set_secret", "--env", "GitHub Actions secret"),
        ("set_gitlab_secret", "--scope", "GitLab CI/CD masked variable"),
    ],
)
def test_partial_failure_identifies_the_destination(bash, tmp_path, writer, scope, label):
    result = run_wizard(
        bash,
        tmp_path,
        f"""
mock_ci() {{ cat >/dev/null; [[ "$*" == *staging ]]; }}
gh() {{ mock_ci "$@"; }}
glab() {{ mock_ci "$@"; }}
{writer} TOKEN 'dummy secret' --repo team/project {scope} staging
{writer} TOKEN 'dummy secret' --repo team/project {scope}=production
""",
    )
    assert result.returncode == 1, result.stdout + result.stderr
    summary = result.stdout.split("Setup incomplete", 1)[1]
    assert f"set {label} TOKEN --repo team/project {scope} staging" in summary
    assert f"- {label} TOKEN --repo team/project {scope}=production" in summary
    assert "dummy secret" not in result.stdout + result.stderr
    assert not (tmp_path / ".env").exists()


def test_summary_keeps_each_local_path(bash, tmp_path):
    result = run_wizard(
        bash,
        tmp_path,
        """
ENV_FILE=.env.api
write_env API 'first'
ENV_FILE=.env.web
write_env WEB 'second'
""",
    )
    assert result.returncode == 0, result.stdout + result.stderr
    summary = result.stdout.split("Setup complete", 1)[1]
    assert "wrote API → .env.api" in summary
    assert "wrote WEB → .env.web" in summary
    assert (tmp_path / ".env.api").read_text() == "API='first'\n"
    assert (tmp_path / ".env.web").read_text() == "WEB='second'\n"
