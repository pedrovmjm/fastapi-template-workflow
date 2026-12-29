"""Executa hooks com índice e commits sintéticos em repositório temporário."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
pytestmark = pytest.mark.integration


@pytest.fixture
def repo(tmp_path):
    env = {
        k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "COVERAGE_"))
    }
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    env["GIT_CONFIG_GLOBAL"] = os.devnull
    env["PATH"] = str(Path(sys.executable).parent) + os.pathsep + env["PATH"]

    def run(*cmd, ok=True, data=""):
        result = subprocess.run(
            cmd,
            cwd=tmp_path,
            input=data,
            env=env,
            check=False,
            capture_output=True,
            text=True,
        )
        assert (result.returncode == 0) == ok, result.stdout + result.stderr
        return result.stdout.strip()

    run("git", "init", "-q", "-b", "feature")
    run("git", "config", "user.name", "Fixture")
    run("git", "config", "user.email", "fixture@example.invalid")
    return run


def hook(name):
    return str(ROOT / ".githooks" / name)


def test_index(repo, tmp_path):
    file = tmp_path / "arquivo com espaço.py"
    file.write_text("x = 1\n")
    repo("git", "add", ".")
    file.write_text("x = (\n")
    repo("bash", hook("pre-commit"))
    repo("git", "add", ".")
    file.write_text("x = 1\n")
    repo("bash", hook("pre-commit"), ok=False)
    assert repo("git", "show", ":arquivo com espaço.py") == "x = ("


@pytest.mark.parametrize("name", [".env", "tls.key", ".GitHub/file", ".github/a b"])
def test_rejected_path(repo, tmp_path, name):
    path = tmp_path / name
    path.parent.mkdir(exist_ok=True)
    path.write_text("fake")
    repo("git", "add", ".")
    repo("bash", hook("pre-commit"), ok=False)


def test_protected_rename(repo, tmp_path):
    (tmp_path / ".github").mkdir()
    (tmp_path / ".github/a").write_text("fixture")
    repo("git", "add", ".")
    repo("git", "commit", "-qm", "test: fixture")
    repo("git", "mv", ".github/a", "b")
    repo("bash", hook("pre-commit"), ok=False)


@pytest.mark.parametrize(
    ("message", "valid"),
    [
        ("feat(api): adicionar rota", True),
        ("fix: corrigir. ", False),
        ("docs: Atualizar", False),
        ("foo: exemplo", False),
        ("fix(api)!: mudar", False),
        ("fix(api)!: mudar\n\nBREAKING CHANGE: novo formato", True),
        ('Revert "exemplo"\n\nThis reverts commit ' + "a" * 40 + ".", True),
        ("Merge branch 'feature'", False),
    ],
)
def test_message(repo, tmp_path, message, valid):
    # Usa diretamente o sanitizador do checkout. Só a mensagem é temporária.
    file = tmp_path / "msg"
    file.write_text(message + "\n\nCo-authored-by: ChatGPT <bot@example.invalid>\n")
    result = subprocess.run(
        ["bash", hook("commit-msg"), str(file)],
        cwd=ROOT,
        env={
            **os.environ,
            "GIT_DIR": str(tmp_path / ".git"),
            "GIT_WORK_TREE": str(ROOT),
        },
        check=False,
        capture_output=True,
        text=True,
    )
    assert (result.returncode == 0) == valid, result.stderr
    assert "ChatGPT" not in file.read_text()


def test_push_snapshot(repo, tmp_path):
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    gate = scripts / "check-quality"
    gate.write_text("print('checked-once')\n")
    repo("git", "add", ".")
    repo("git", "commit", "-qm", "test: fixture")
    sha = repo("git", "rev-parse", "HEAD")
    zero = "0" * 40
    gate.write_text("raise SystemExit(1)\n")
    ref = f"refs/heads/feature {sha} refs/heads/feature {zero}\n"
    output = repo(
        "bash",
        hook("pre-push"),
        data=ref + ref + f"(delete) {zero} refs/heads/old {sha}\n",
    )
    assert output.count("checked-once") == 1
    repo("git", "add", ".")
    repo("git", "commit", "-qm", "test: falha")
    changed = repo("git", "rev-parse", "HEAD")
    repo("bash", hook("pre-push"), data=ref.replace(sha, changed), ok=False)
