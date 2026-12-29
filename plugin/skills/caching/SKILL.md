---
name: caching
description: "Cache em memória: se vale a pena, chave, TTL, limite, invalidação e múltiplos workers. Use quando a tarefa falar em cache, memoização, TTL ou LRU."
---
# Caching

- Decida primeiro quanto atraso o negócio aceita.
- A chave inclui o tenant quando o dado for dele.

## Quando abrir cada referência

Abra só o que a tarefa pede. Não carregue tudo.

| Quando | Leia |
|---|---|
| Antes de tudo: vale a pena ter cache aqui? | [decision-gate](references/decision-gate.md) |
| Decidiu usar cache: regras e limites. | [overview](references/overview.md) |
| Vai escrever o código do cache. | [implementation-patterns](references/implementation-patterns.md) |
| Vai definir TTL, tamanho, métricas e testes. | [limits-observability-tests](references/limits-observability-tests.md) |
