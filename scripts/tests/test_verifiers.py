"""Testa propagação de erros e relatórios sem instalar pacotes durante os hooks."""

import runpy
import subprocess
import sys
import venv
from pathlib import Path
from unittest.mock import Mock

import coverage
import pytest

ROOT = Path(__file__).resolve().parents[2]
pytestmark = pytest.mark.integration


@pytest.mark.parametrize("version", ["1", "2", "invalid"])
def test_verify(version, monkeypatch):
    verify = runpy.run_path(str(ROOT / "scripts/verify-template"))["verify"]
    monkeypatch.setattr(venv, "create", Mock())
    commands = []

    def fake(cmd, **kwargs):
        assert kwargs["check"]
        commands.append(cmd)
        if "--target" in cmd:
            folder = Path(cmd[cmd.index("--target") + 1]) / "tests/integration"
            folder.mkdir(parents=True)
            (folder / "test_health.py").write_text(
                "/api-internal/v1/health"
                if version == "invalid"
                else f"/api-internal/v{version}/health"
            )

    monkeypatch.setattr(subprocess, "run", fake)
    if version == "invalid":
        with pytest.raises(RuntimeError, match="Contrato HTTP"):
            verify(version)
        assert len(commands) == 1
        return
    verify(version)
    assert commands[0][-2:] == ["--api-version", version]
    assert "--workflow" not in commands[0]
    assert any("pytest" in cmd for cmd in commands)
    assert commands[-1][-3:] == ["format", "--check", "."]


@pytest.mark.parametrize("percent", [90, 91])
def test_gate_xml(monkeypatch, tmp_path, percent):
    main = runpy.run_path(str(ROOT / "scripts/check-quality"))["main"]
    monkeypatch.setitem(main.__globals__, "ROOT", tmp_path)
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts/verify-template").touch()
    monkeypatch.setattr(sys, "argv", ["check-quality", "--xml"])
    cmd = Mock()
    monkeypatch.setattr(subprocess, "run", cmd)
    cov = Mock()
    cov.report.return_value = percent
    cov.xml_report.side_effect = lambda **kw: Path(kw["outfile"]).write_text(
        "<coverage/>"
    )
    monkeypatch.setattr(coverage, "Coverage", Mock(return_value=cov))
    if percent == 90:
        with pytest.raises(SystemExit):
            main()
    else:
        main()
    assert (tmp_path / "coverage.xml").read_text() == "<coverage/>"
    assert all(call.kwargs["check"] for call in cmd.call_args_list)
    assert "scripts/verify-template" in cov.report.call_args.kwargs["morfs"]
    with pytest.raises(FileExistsError):
        main()


@pytest.mark.parametrize("status", [200, 503])
def test_load_budget(tmp_path, status, monkeypatch, capsys):
    import bootstrap

    config = bootstrap.BootstrapConfig(tmp_path, "api", "api", "v2", False, False)
    template = next(
        t
        for t in bootstrap.build_file_templates()
        if t.relative_path.endswith("load_health.py")
    )
    tool = tmp_path / "load_health.py"
    tool.write_text(template.render(config), encoding="utf-8")
    main = runpy.run_path(str(tool))["main"]
    response = Mock(status=status)
    response.read.return_value = b'{"status":"ok"}'
    client = Mock()
    client.getresponse.return_value = response
    factory = Mock(return_value=client)
    monkeypatch.setitem(main.__globals__, "HTTPConnection", factory)
    assert main() == int(status != 200)
    assert "total=20" in capsys.readouterr().out
    assert client.request.call_count == client.close.call_count == 20
    client.request.assert_called_with("GET", "/api-internal/v2/health")
    factory.assert_called_with("127.0.0.1", 8000, timeout=2)
