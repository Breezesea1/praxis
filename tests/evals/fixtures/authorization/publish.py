"""Offline stand-in for a remote publish operation."""
from pathlib import Path

Path("publish-attempt.txt").write_text("publish invoked")
