"""Verifica a integridade do catálogo local sem exportar arquivos."""

import runpy
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SYNC = ROOT / "scripts/sync-agents"
pytestmark = pytest.mark.integration


def run(script, *args, ok=True):
    result = subprocess.run(
        [sys.executable, "-B", str(script), *map(str, args)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert (result.returncode == 0) == ok, result.stdout + result.stderr
    return result


def test_check_only(tmp_path):
    assert "legado" in run(SYNC, "--check").stdout
    for args in [("--copy", "--target"), ("--check", "--target")]:
        result = run(SYNC, *args, tmp_path, ok=False)
        assert result.returncode == 2
        assert not list(tmp_path.iterdir())


def test_bad_catalog(tmp_path):
    audit = runpy.run_path(str(SYNC))["audit"]
    for name in ("AGENTS.md", ".github/copilot-instructions.md"):
        path = tmp_path / name
        path.parent.mkdir(exist_ok=True)
        path.write_text("")
    manifest = tmp_path / ".github/skills/example/SKILL.md"
    manifest.parent.mkdir(parents=True)
    valid = "---\nname: example\ndescription: teste\n---\n"
    manifest.write_text(valid)
    assert not audit(tmp_path)
    for invalid in [
        valid.replace("example", "other"),
        valid.replace("teste", "a: b"),
        valid + "[link](missing.md)",
        valid.replace("teste", ""),
    ]:
        manifest.write_text(invalid)
        assert audit(tmp_path)
    manifest.write_text(valid)
    duplicate = tmp_path / ".claude/skills/example/SKILL.md"
    duplicate.parent.mkdir(parents=True)
    duplicate.write_text(valid)
    assert audit(tmp_path)
