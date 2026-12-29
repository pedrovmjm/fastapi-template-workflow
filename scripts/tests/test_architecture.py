"""Piloto de controles em pacotes descartáveis e na aplicação gerada."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from bootstrap import BootstrapConfig, build_file_templates, write_files

pytestmark = pytest.mark.integration

RUFF = """
[lint]
select = ["TID251", "D103", "D407"]
[lint.pydocstyle]
convention = "numpy"
[lint.flake8-tidy-imports.banned-api]
"fastapi.HTTPException".msg = "Restrito às rotas."
[lint.per-file-ignores]
"src/routes/**" = ["TID251"]
"""

CONTRACT = """
[importlinter]
root_package = src

[importlinter:contract:layers]
name = Servicos independentes das rotas
type = forbidden
source_modules = src.services
forbidden_modules = src.routes
"""


def check(root, *cmd):
    result = subprocess.run(
        cmd,
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
        env={**os.environ, "PYTHONPATH": str(root)},
    )
    return result.returncode, result.stdout + result.stderr


def test_http_boundary_and_numpy(tmp_path):
    (tmp_path / "ruff.toml").write_text(RUFF)
    route = tmp_path / "src/routes/example.py"
    service = tmp_path / "src/services/example.py"
    for file in [route, service]:
        file.parent.mkdir(parents=True)
    route.write_text("from fastapi import HTTPException as Error\n")
    service.write_text('def example():\n    """Exemplo."""\n')
    cmd = (sys.executable, "-m", "ruff", "check", ".")
    code, output = check(tmp_path, *cmd)
    assert code == 0, output
    service.write_text(route.read_text() + "def example():\n    pass\n")
    code, output = check(tmp_path, *cmd)
    assert code and "TID251" in output and "D103" in output
    service.write_text(
        'def example():\n    """Exemplo.\n\n    Returns\n    int\n    """\n'
    )
    code, output = check(tmp_path, *cmd)
    assert code and "D407" in output, output


def test_service_imports(tmp_path):
    config = BootstrapConfig(tmp_path, "api", "api", "v1", False, False)
    write_files(config, build_file_templates())
    (tmp_path / ".importlinter").write_text(CONTRACT)
    executable = shutil.which("lint-imports", path=str(Path(sys.executable).parent))
    assert executable
    cmd = (executable, "--no-cache")
    code, output = check(tmp_path, *cmd)
    assert code == 0, output
    (tmp_path / "src/services/example.py").write_text(
        "from src.routes import health as api\n"
    )
    code, output = check(tmp_path, *cmd)
    assert code and "BROKEN" in output, output
