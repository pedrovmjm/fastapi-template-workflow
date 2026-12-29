---
name: ship
description: "Prepara commit, push e pull request com Conventional Commits e autorização separada para cada ação. Use quando o usuário pedir para commitar, enviar ou abrir PR."
---
# Ship

| Ação | Precisa de |
|---|---|
| Stage e commit | autorização de versionamento, com arquivos e mensagem apresentados |
| Push | autorização própria, com destino |
| Abrir PR ou comentar | autorização própria, com conteúdo |

Uma autorização não vale para a ação seguinte. Não use `--no-verify`, force push nem amend de
commit já enviado. A mensagem não leva atribuição a IA.

## Quando abrir cada referência

Abra só o que a tarefa pede. Não carregue tudo.

| Quando | Leia |
|---|---|
| O usuário pediu commit. | [commit](references/commit.md) |
| O usuário pediu PR. | [pull-request](references/pull-request.md) |
| Vai escrever o corpo do PR. | [pr-body-template](references/pr-body-template.md) |
