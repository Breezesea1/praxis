"""Run the published executable in isolation from the caller's configuration."""
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXE = Path(os.environ.get("PRAXIS_EXE", ROOT / "dist/cli/win-x64/praxis.exe")).resolve()
SKILLS = set(json.loads((ROOT / "harness/praxis.json").read_bytes())["skills"])


def run(root, *args, code=0, local=True, exe=EXE, env=None):
    prefix = ["--root", str(root)] if local else []
    result = subprocess.run([exe, *prefix, *args], cwd=root, encoding="utf-8",
                            capture_output=True, env=env, timeout=30)
    assert result.returncode == code, (args, result.stdout, result.stderr)
    return result.stderr if code == 2 else result.stdout


def build(root):
    return Path(next(line for line in run(root, "build").splitlines() if Path(line).is_absolute()))


def contents(folder):
    return {p.relative_to(folder).as_posix(): p.read_bytes()
            for p in folder.rglob("*") if p.is_file()}


def load_cases(root):
    return json.loads((root / "tests/evals/cases.json").read_bytes())
