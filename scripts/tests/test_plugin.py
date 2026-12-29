"""Plugin: manifestos, referências, hooks do assistente, handoff e hooks do Git."""

import importlib.util
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

PLUGIN = Path(__file__).resolve().parents[2] / "plugin"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, PLUGIN / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


guard = load("guard", "hooks/guard.py")
handoff = load("check_handoff", "scripts/check-handoff.py")


@pytest.mark.unit
def test_manifests_agree():
    root, claude = (
        json.loads((PLUGIN / name).read_text(encoding="utf-8"))
        for name in ("plugin.json", ".claude-plugin/plugin.json")
    )
    for key in ("name", "version", "description"):
        assert root[key] == claude[key]


@pytest.mark.unit
def test_every_reference_is_reachable_from_a_skill():
    skills = list((PLUGIN / "skills").glob("*/SKILL.md"))
    assert len(skills) == 14
    seen, pending = set(), [path.resolve() for path in skills]
    while pending:
        path = pending.pop()
        if path in seen:
            continue
        seen.add(path)
        for link in re.findall(r"\]\(([^)\s#]+)", path.read_text(encoding="utf-8")):
            if "://" not in link and link.endswith(".md"):
                target = (path.parent / link).resolve()
                assert target.is_file(), f"{path}: {link}"
                pending.append(target)
    assert seen == {path.resolve() for path in (PLUGIN / "skills").rglob("*.md")}


@pytest.mark.unit
@pytest.mark.parametrize(
    ("tool", "data", "decision"),
    [
        ("Edit", {"file_path": "C:\\repo\\.github\\agents\\a.md"}, "deny"),
        ("Write", {"file_path": "/repo/.env"}, "deny"),
        ("Write", {"file_path": "/repo/.env.production"}, "deny"),
        ("Write", {"file_path": "/repo/.env.example"}, None),
        ("Write", {"file_path": "/repo/src/main.py"}, None),
        ("Bash", {"command": "git commit --no-verify -m x"}, "deny"),
        ("Bash", {"command": "git push --force origin main"}, "deny"),
        ("PowerShell", {"command": "git push -f"}, "deny"),
        ("Bash", {"command": "git push --force-with-lease"}, "ask"),
        ("Bash", {"command": "git commit -m x"}, "ask"),
        ("Bash", {"command": "gh pr create --fill"}, "ask"),
        ("Bash", {"command": "git status && rm -f a"}, None),
    ],
)
def test_assistant_guard(tool, data, decision):
    result = guard.before(tool, data)
    assert (result[0] if result else None) == decision


@pytest.mark.unit
def test_documented_handoff_is_accepted_and_incomplete_one_is_not():
    document = PLUGIN / "skills/implement/references/orchestration.md"
    example = re.search(
        r"```markdown\n(.*?)```", document.read_text(encoding="utf-8"), re.DOTALL
    )[1]
    assert handoff.problems(example) == []
    broken = example.replace("status: done", "status: talvez").split("## Next")[0]
    assert handoff.problems(broken) == ["status inválido: talvez", "seção vazia: Next"]
    assert handoff.problems("sem cabeçalho") == ["cabeçalho ausente"]


@pytest.mark.integration
def test_git_hooks_install_validate_and_never_overwrite(tmp_path):
    bash = shutil.which("bash")

    def run(*args):
        return subprocess.run(
            args, cwd=tmp_path, capture_output=True, text=True, check=False
        )

    run("git", "init", "-q")
    run("git", "config", "user.name", "t")
    run("git", "config", "user.email", "t@invalid")
    install = (PLUGIN / "git-hooks/install").as_posix()
    assert run(bash, install).returncode == 0
    (tmp_path / "a.txt").write_text("a\n", encoding="utf-8")
    run("git", "add", "a.txt")
    assert run("git", "commit", "-qm", "mensagem qualquer").returncode != 0
    assert run("git", "commit", "-qm", "feat: adiciona arquivo").returncode == 0
    (tmp_path / ".github").mkdir()
    (tmp_path / ".github/x.md").write_text("x\n", encoding="utf-8")
    run("git", "add", ".github")
    assert run("git", "commit", "-qm", "docs: altera pasta protegida").returncode != 0
    again = run(bash, install)
    assert again.returncode != 0 and "já existe" in again.stderr


@pytest.mark.unit
@pytest.mark.parametrize(
    "skill", sorted((PLUGIN / "skills").iterdir()), ids=lambda path: path.name
)
def test_skill_says_when_to_open_each_reference(skill):
    index = (skill / "SKILL.md").read_text(encoding="utf-8")
    links = re.findall(
        r"^\| [^|]+ \| \[[^\]]+\]\((references/[^)]+)\) \|$", index, re.MULTILINE
    )
    listed = {(skill / link).resolve() for link in links}
    assert listed == {path.resolve() for path in skill.glob("references/**/*.md")}


@pytest.mark.unit
def test_no_reference_is_a_loose_fragment():
    short = {
        path.relative_to(PLUGIN).as_posix(): lines
        for path in (PLUGIN / "skills").glob("*/references/**/*.md")
        if (lines := len(path.read_text(encoding="utf-8").splitlines())) < 30
    }
    assert not short
