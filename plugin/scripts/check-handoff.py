"""Recusa handoff sem os campos que o próximo papel precisa."""

import re
import sys
from pathlib import Path

FIELDS = ("task", "from", "to", "status")
SECTIONS = ("Goal", "Context", "Done", "Evidence", "Open", "Next")
ROLES = {"orchestrator", "implementer", "reviewer", "tester"}
STATUS = {"ready", "done", "blocked", "failed"}


def problems(text):
    match = re.match(r"---\n(.*?)\n---\n(.*)", text.replace("\r\n", "\n"), re.DOTALL)
    if not match:
        return ["cabeçalho ausente"]
    head = dict(re.findall(r"^(\w+):[ \t]*(\S.*?)[ \t]*$", match[1], re.MULTILINE))
    found = [f"campo ausente: {name}" for name in FIELDS if name not in head]
    for name, allowed in (("from", ROLES), ("to", ROLES), ("status", STATUS)):
        if name in head and head[name] not in allowed:
            found.append(f"{name} inválido: {head[name]}")
    parts = re.split(r"^## (\w+)[ \t]*$", match[2], flags=re.MULTILINE)
    sections = dict(zip(parts[1::2], parts[2::2]))
    found += [f"seção vazia: {n}" for n in SECTIONS if not sections.get(n, "").strip()]
    return found


if __name__ == "__main__":
    errors = problems(Path(sys.argv[1]).read_text(encoding="utf-8"))
    if errors:
        raise SystemExit("\n".join(errors))
