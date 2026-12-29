"""Hooks do assistente. Ajudam a evitar acidentes; não são uma barreira de segurança."""

import json
import re
import shutil
import subprocess
import sys
from pathlib import PurePosixPath

PROTECTED = {".github", ".git", ".githooks"}
DENY = [
    (r"\bgit\b[^;&|]*\s--no-verify\b", "--no-verify desativa os hooks."),
    (r"\bgit\b[^;&|]*\bpush\b[^;&|]*\s(--force(?!-with-lease)\b|-f\b)", "force push."),
]
ASK = r"\bgit\b[^;&|]*\s(commit|push)\b|\bgh\s+pr\s+(create|comment|review|merge)\b"


def before(tool, data):
    """Devolve (decisão, motivo) ou None."""
    if tool in {"Bash", "PowerShell"}:
        command = data.get("command", "")
        for pattern, reason in DENY:
            if re.search(pattern, command):
                return "deny", reason
        if re.search(ASK, command):
            return "ask", "Versionar e publicar exigem a sua autorização."
        return None
    path = PurePosixPath(
        str(data.get("file_path") or data.get("notebook_path") or "").replace("\\", "/")
    )
    if PROTECTED & {part.casefold() for part in path.parts}:
        return "deny", f"caminho protegido: {path}"
    name = path.name.casefold()
    if name == ".env" or name.startswith(".env.") and name != ".env.example":
        return "deny", "arquivo de ambiente pode conter segredos."
    return None


def after(data):
    """Devolve os problemas de lint e formato do arquivo Python editado."""
    path = str(data.get("file_path", ""))
    if not path.endswith(".py") or not shutil.which("ruff"):
        return ""
    problems = []
    for args in (["check"], ["format", "--check"]):
        run = subprocess.run(
            ["ruff", *args, path], capture_output=True, text=True, check=False
        )
        if run.returncode:
            problems.append(run.stdout or run.stderr)
    return "\n".join(problems)


def main():
    event = json.load(sys.stdin)
    data = event.get("tool_input") or {}
    if event.get("hook_event_name") == "PostToolUse":
        if problems := after(data):
            print(json.dumps({"decision": "block", "reason": problems}))
        return
    if result := before(event.get("tool_name", ""), data):
        decision, reason = result
        print(
            json.dumps(
                {
                    "hookSpecificOutput": {
                        "hookEventName": "PreToolUse",
                        "permissionDecision": decision,
                        "permissionDecisionReason": reason,
                    }
                }
            )
        )


if __name__ == "__main__":
    main()
