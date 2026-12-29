---
name: implement
description: "Implementa tarefas já aprovadas, com um subagente por tarefa, revisão e testes independentes e handoff em arquivo. Use depois da aprovação da especificação ou quando o usuário pedir para executar as tarefas. Não use sem aceite definido."
---
# Implement

1. Confira que as tarefas têm aceite e aprovação.
2. Verifique se há subagentes e diga qual modo vai usar.
3. Para cada tarefa, na ordem das dependências: implementador → revisor → testador.
4. Cada passagem grava um handoff, validado antes da próxima.
5. Integre e rode a verificação completa.

Nenhum subagente faz commit, push, PR ou amplia o próprio escopo.

## Quando abrir cada referência

Abra só o que a tarefa pede. Não carregue tudo.

| Quando | Leia |
|---|---|
| Antes de começar: detectar subagentes, ordenar, paralelizar e passar o handoff. | [orchestration](references/orchestration.md) |
| Você é o implementador de uma tarefa. | [implementer](references/implementer.md) |
| Você é o revisor de uma entrega. | [reviewer](references/reviewer.md) |
| Você é o testador de uma entrega. | [tester](references/tester.md) |
| Vai executar uma tarefa: passos, gates e desvios do plano. | [execution](references/execution.md) |
