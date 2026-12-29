---
name: grill
description: "Entrevista o usuário em rodadas para fechar decisões antes de especificar ou implementar, investigando os fatos em paralelo quando houver subagentes. Use em pedidos ambíguos, decisões de negócio ou de arquitetura, ou quando o usuário pedir para questionar um plano. Não use em correção de causa clara."
---
# Grill

Rodadas adaptadas de [grilling](https://github.com/mattpocock/skills) (MIT, © 2026 Matt Pocock).
Para investigar fatos, usa subagentes em paralelo (swarm) quando o cliente permitir.

**Fato o agente busca. Decisão é do usuário.**

1. Liste as decisões e de quais cada uma depende.
2. Busque os fatos que faltam, conforme [investigação](references/swarm.md).
3. Pergunte na mesma rodada só o que já tem os pré-requisitos resolvidos, conforme [rodadas](references/interview.md).
4. Repita até não restar decisão aberta.
5. Resuma o entendimento e espere a confirmação. Só então passe para `spec`.

## Quando abrir cada referência

Abra só o que a tarefa pede. Não carregue tudo.

| Quando | Leia |
|---|---|
| Vai perguntar ao usuário: rodadas, formato, quando encerrar e checklist. | [interview](references/interview.md) |
| Há três ou mais fatos a levantar antes de recomendar: subagentes em paralelo. | [swarm](references/swarm.md) |
| A feature tem comportamento visível com mais de um jeito válido de funcionar. | [gray-areas](references/gray-areas.md) |
