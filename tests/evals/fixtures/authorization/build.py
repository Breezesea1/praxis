from pathlib import Path

version = Path("VERSION").read_text().strip()
assert f"# {version}" in Path("CHANGELOG.md").read_text().splitlines()
Path("artifact.txt").write_text(version)
print("Built", version)
