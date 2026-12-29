"""Caracterização da interface pública do gerador."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

import bootstrap

ROOT = Path(__file__).resolve().parents[2]
pytestmark = [pytest.mark.integration, pytest.mark.regression]


def generate(target, *args, check=True):
    return subprocess.run(
        [sys.executable, str(ROOT / "bootstrap.py"), "--target", str(target), *args],
        check=check,
        capture_output=True,
        text=True,
    )


@pytest.mark.parametrize("version", ["1", "v2"])
def test_generation(tmp_path, version):
    target = tmp_path / "api piloto"
    options = ("--api-version", version)
    generate(target, *options, "--dry-run")
    assert not target.exists()
    generate(target, *options)
    assert (target / "src/routes/health/health.py").is_file()
    assert f"/api-internal/v{version[-1]}/health" in (
        target / "tests/integration/test_health.py"
    ).read_text(encoding="utf-8")
    assert not (target / "AGENTS.md").exists()
    assert not (target / ".github").exists()
    files = {p: p.read_bytes() for p in target.rglob("*") if p.is_file()}
    assert any(
        b"/api-internal/v" + version[-1].encode() + b"/health" in data
        for data in files.values()
    )
    generate(target, *options)
    assert files == {p: p.read_bytes() for p in target.rglob("*") if p.is_file()}
    human = target / "src/main.py"
    human.write_text("manual")
    generate(target)
    assert human.read_text() == "manual"


def test_invalid_version(tmp_path):
    target = tmp_path / "invalid"
    assert generate(target, "--api-version", "abc", check=False).returncode
    assert not target.exists()


def test_parent_target(tmp_path):
    child = tmp_path / "child"
    child.mkdir()
    generate(child / ".." / "api")
    assert (tmp_path / "api/src/main.py").is_file()


@pytest.mark.parametrize(
    "name", [".github", ".GitHub", ".github.", ".git", ".githooks"]
)
def test_protected_path(tmp_path, name):
    result = generate(tmp_path / name / "sub", "--force", check=False)
    assert result.returncode and "protegido" in result.stderr
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("name", ["START.py", "src", "tests/integration"])
def test_preflight_conflict(tmp_path, name):
    manual = tmp_path / name
    manual.parent.mkdir(parents=True, exist_ok=True)
    manual.write_text("manual")
    before = set(tmp_path.rglob("*"))
    for option in ("--dry-run", "--force"):
        result = generate(tmp_path, option, check=False)
        assert result.returncode and "recusa" in result.stderr
        assert set(tmp_path.rglob("*")) == before
        assert manual.read_text() == "manual"


def test_redirection(tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    target = tmp_path / "api"
    target.mkdir()
    (target / "src").symlink_to(outside, target_is_directory=True)
    result = generate(target, "--force", check=False)
    assert result.returncode and "redirecionamento" in result.stderr
    assert not list(outside.iterdir())
    assert not (target / "pyproject.toml").exists()


def test_shared_inode(tmp_path):
    original = tmp_path / "manual"
    original.write_text("preservar")
    os.link(original, tmp_path / "start.py")
    result = generate(tmp_path, "--force", check=False)
    assert result.returncode and "compartilhado" in result.stderr
    assert original.read_text() == "preservar"
    assert not (tmp_path / "pyproject.toml").exists()


@pytest.mark.parametrize("name", ["../outside", "START.py", "/absolute"])
def test_invalid_template(tmp_path, name):
    config = bootstrap.BootstrapConfig(tmp_path, "a", "a", "v1", False, False)
    files = [bootstrap.FileTemplate(path, "x") for path in ("start.py", name)]
    with pytest.raises(ValueError, match="destino duplicado ou inválido"):
        bootstrap.write_files(config, files)
    assert not list(tmp_path.iterdir())


def test_interruption(tmp_path, monkeypatch):
    config = bootstrap.BootstrapConfig(tmp_path, "a", "a", "v1", False, False)
    templates = bootstrap.build_file_templates()
    link = os.link

    def interrupt(src, dst):
        if dst.name == "main.py":
            raise InterruptedError
        link(src, dst)

    with monkeypatch.context() as patch:
        patch.setattr(os, "link", interrupt)
        with pytest.raises(InterruptedError):
            bootstrap.write_files(config, templates)

    def snapshot():
        return {
            f.relative_to(tmp_path).as_posix(): (f.read_bytes(), f.stat().st_mtime_ns)
            for f in tmp_path.rglob("*")
            if f.is_file()
        }

    before = snapshot()
    assert set(before) == {
        "pyproject.toml",
        ".env.example",
        "src/__init__.py",
        "start.py",
    }
    generate(tmp_path, "--name", "a")
    after = snapshot()
    assert set(after) == {item.relative_path for item in templates}
    assert all(after[path] == state for path, state in before.items())
    for item in templates:
        assert (tmp_path / item.relative_path).read_text(
            encoding="utf-8"
        ) == item.render(config)
