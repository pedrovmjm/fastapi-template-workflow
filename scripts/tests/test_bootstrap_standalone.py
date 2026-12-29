"""Contrato do bootstrap isolado, sem acesso aos arquivos do template."""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
pytestmark = [pytest.mark.integration, pytest.mark.regression]


@pytest.fixture
def cli(tmp_path):
    script = tmp_path / "bootstrap.py"
    shutil.copyfile(ROOT / "bootstrap.py", script)

    def run(*args):
        return subprocess.run(
            [sys.executable, str(script), *args],
            cwd=tmp_path,
            check=False,
            capture_output=True,
            text=True,
        )

    return run


@pytest.mark.parametrize("mode", ["include", "only"])
def test_removed_mode(cli, tmp_path, mode):
    target = tmp_path / "api"
    result = cli("--target", target, "--workflow", mode, "--force")
    assert result.returncode == 2
    assert "--workflow" in result.stderr
    assert not target.exists()


@pytest.mark.parametrize("version", ["v1", "v2"])
def test_standalone(cli, tmp_path, version):
    help_text = cli("--help")
    assert help_text.returncode == 0
    assert "--workflow" not in help_text.stdout
    target = tmp_path / "api"
    result = cli("--target", target, "--api-version", version)
    assert result.returncode == 0, result.stderr
    assert (target / "src/main.py").is_file()
    assert f"/api-internal/{version}/health" in (
        target / "tests/integration/test_health.py"
    ).read_text(encoding="utf-8")
    assert not {"AGENTS.md", ".agents", ".github", "skills", "plugin.json"} & {
        path.name for path in target.iterdir()
    }


def test_force_only_replaces_generated_files(cli, tmp_path):
    target = tmp_path / "api"
    local = target / ".agents/skills/example/SKILL.md"
    local.parent.mkdir(parents=True)
    instructions = target / "AGENTS.md"
    app = target / "start.py"
    for file in (app, local, instructions):
        file.write_text("manual")
    result = cli("--target", target, "--force")
    assert result.returncode == 0, result.stderr
    assert app.read_text(encoding="utf-8") != "manual"
    assert local.read_text() == instructions.read_text() == "manual"
    assert list((target / ".agents/skills").iterdir()) == [local.parent]
