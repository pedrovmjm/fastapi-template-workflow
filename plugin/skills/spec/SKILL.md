---
name: spec
description: "Especifica, desenha, divide em tarefas, valida e retoma trabalho, ligando requisito, tarefa e prova. Use em mudança de contrato, dado, permissão ou integração, e para retomar trabalho. Não use em correção local de causa clara."
---
# Spec

1. Escreva em `.specs/features/<feature>/` apenas o que o risco pede.
2. Cada tarefa tem requisito, arquivos, critério de aceite e prova.
3. Pare e peça aprovação antes de implementar.
4. Ao retomar, leia `tasks.md`, o estado e os handoffs antes do código.
5. Desvio vira registro novo. Não reescreva o aceite original.

Commit, push e PR exigem autorização própria. Onde uma referência falar em commit, trate como
sugestão de mensagem até o usuário autorizar.

## Quando abrir cada referência

Abra só o que a tarefa pede. Não carregue tudo.

### Uma feature, na ordem

| Quando | Leia |
|---|---|
| Vai decidir a profundidade: quais documentos este trabalho pede. | [process](references/process.md) |
| Vai escrever requisitos, fora de escopo e critérios de aceite. | [specify](references/specify.md) |
| Há decisão de arquitetura, componente novo ou padrão novo. | [design](references/design.md) |
| São mais de três passos ou há dependências entre eles. | [tasks](references/tasks.md) |
| A implementação terminou e falta conferir contra os requisitos. | [validate](references/validate.md) |
| Correção ou ajuste de até três arquivos, sem contrato novo. | [quick-mode](references/quick-mode.md) |
| Vai escrever o plano de implementação e quer os limites de escopo. | [coding-principles](references/coding-principles.md) |

### Continuidade

| Quando | Leia |
|---|---|
| Vai pausar o trabalho ou retomar o de outra sessão. | [session-handoff](references/session-handoff.md) |
| Vai registrar decisão, bloqueio ou pendência que precisa sobreviver à sessão. | [state-management](references/state-management.md) |

### Só em projeto novo ou desconhecido

| Quando | Leia |
|---|---|
| Projeto começando, sem visão nem metas registradas. | [project-init](references/project-init.md) |
| O usuário pediu para planejar várias features ou marcos. | [roadmap](references/roadmap.md) |
| Base existente que ainda não foi documentada. | [brownfield-mapping](references/brownfield-mapping.md) |
| Precisa registrar áreas frágeis e riscos da base. | [concerns](references/concerns.md) |
