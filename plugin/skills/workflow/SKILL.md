---
name: workflow
description: "Ponto de entrada para tarefas de engenharia que mudam código ou decisão técnica. Dimensiona pelo risco e indica qual skill usar. Não use para perguntas que só pedem uma explicação."
---
# Workflow

1. Reafirme em uma frase o objetivo e a menor mudança que o atende.
2. Busque os fatos no repositório antes de perguntar.
3. Dimensione pelo risco, não pelo número de arquivos:

| Tamanho | Sinais | Caminho |
|---|---|---|
| Direto | causa clara, sem mudar contrato, dado ou autorização | corrigir, provar, revisar o diff |
| Especificado | rota, contrato, entidade, permissão, integração | `spec` → aprovação → `implement` → `review` |
| Ambíguo | há decisão de negócio em aberto | `grill` antes da `spec` |

4. Use as skills de domínio do escopo: `fastapi`, `database`, `integrations`, `security`,
   `testing`, `observability`, `caching`, `llm-agents`.
5. Para commit, push ou PR, use `ship`.

Autorizações do usuário e instruções do projeto (`AGENTS.md`, `CLAUDE.md`) valem acima deste plugin.

## Quando abrir cada referência

Abra só o que a tarefa pede. Não carregue tudo.

| Quando | Leia |
|---|---|
| Vai decidir como mudar algo: objetivo, causa raiz, o que remover e o que conta como prova. | [principles](references/principles.md) |
| O usuário corrigiu o mesmo ponto de novo ou pediu para guardar uma regra. | [learning-from-corrections](references/learning-from-corrections.md) |
| A sessão está longa ou você precisa localizar usos num código grande. | [context-and-code](references/context-and-code.md) |
