# Orquestração e handoff

O agente principal é o orquestrador: planeja a ordem, entrega o trabalho, confere e fala com o usuário.

## Há subagentes?

Olhe a própria lista de ferramentas. Delegação costuma aparecer como `Agent` (Claude Code),
`spawn_agent` (Codex) ou `agent`/`runSubagent` (Copilot).

| Situação | Modo |
|---|---|
| Há a ferramenta e a primeira chamada funciona | delegado |
| Não há, está negada ou a primeira chamada falha | sequencial |

No modo sequencial o mesmo agente cumpre um papel por vez, grava o mesmo handoff e, ao trocar de
papel, relê só o handoff e o diff. Informe que a revisão não foi independente. Instrução do cliente ou
do projeto que proíba delegar prevalece.

## Ordem

1. Monte o grafo de dependências das tarefas.
2. Duas tarefas só rodam em paralelo se não dependem uma da outra, não tocam o mesmo arquivo e não
   disputam estado (banco, porta, migration). Cada uma em seu worktree. Sem worktree, em sequência.
3. Por tarefa: implementador, revisor, testador.
4. Achado ou falha volta ao implementador no máximo duas vezes. Depois, leve ao usuário.
5. Só o orquestrador integra, marca a tarefa como concluída e roda a verificação completa.

## Handoff

O subagente não vê a conversa. O que não estiver no arquivo, ele não sabe.

Caminho: `.specs/features/<feature>/handoffs/<tarefa>-<sequência>-<papel>.md`, por exemplo
`T02-1-orchestrator.md`, `T02-2-implementer.md`, `T02-3-reviewer.md`, `T02-4-tester.md`.

```markdown
---
task: T02
from: implementer
to: reviewer
status: done
---
## Goal
O que a tarefa precisa entregar e o critério de aceite.
## Context
Arquivos relevantes, decisões já tomadas e restrições.
## Done
O que foi feito, com os arquivos alterados.
## Evidence
Comandos executados e resultado. "Não executado" e o motivo, quando for o caso.
## Open
Riscos, dúvidas e o que ficou de fora. "Nada" quando não houver.
## Next
O que o próximo papel deve fazer.
```

`status`: `ready`, `done`, `blocked` ou `failed`.

Valide antes de passar adiante, a partir da raiz do plugin:

```
python scripts/check-handoff.py <arquivo>
```

Sem Python, confira os campos à mão. Handoff incompleto volta para quem escreveu. Não coloque segredo,
token ou dado pessoal no arquivo.

## Quando algo sai do plano

| Situação | O que fazer |
|---|---|
| `status: blocked` por decisão de negócio | parar essa tarefa e perguntar ao usuário |
| Arquivo fora do escopo precisa mudar | registrar, ajustar a tarefa e só então seguir |
| Duas tarefas paralelas tocaram o mesmo arquivo | refazer a segunda sobre o resultado da primeira |
| Subagente não devolveu handoff | tratar como falha, não presumir que fez |
