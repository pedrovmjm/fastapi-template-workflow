---
name: review
description: "Revisa diff, branch ou PR procurando falhas de escopo, segurança e testes, com prova para cada achado. Use quando o usuário pedir revisão. Não publica nada sem pedido explícito."
---
# Review

1. Delimite o que será revisado.
2. Faça três passagens: escopo, segurança e testes.
3. Só entra como achado o que tem [prova](references/proof-required.md).
4. Responda no chat. Publicar no PR exige pedido explícito, com destino e conteúdo.

## Quando abrir cada referência

Abra só o que a tarefa pede. Não carregue tudo.

### Sempre

| Quando | Leia |
|---|---|
| Vai registrar um achado. | [proof-required](references/proof-required.md) |

### Pull request no GitHub

| Quando | Leia |
|---|---|
| O pedido é revisar um PR, não só um diff local. | [pr-review](references/pr-review.md) |
| O diff muda rota, contrato, service ou repository. | [personas/backend-developer](references/personas/backend-developer.md) |
| O diff toca autenticação, permissão, dado sensível, upload ou LLM. | [personas/security-engineer](references/personas/security-engineer.md) |
| O diff muda configuração, dependência, pipeline ou observabilidade. | [personas/devops-engineer](references/personas/devops-engineer.md) |
| Vai dar o veredito de merge: conflitos, base, histórico e CI. | [personas/merge-specialist](references/personas/merge-specialist.md) |
