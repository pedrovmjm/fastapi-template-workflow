---
name: observability
description: "Logs estruturados, traces, correlation id e proteção de dados sensíveis. Use ao instrumentar código ou revisar o que é registrado."
---
# Observability

- Instrumente o que precisa ser diagnosticado em produção, não todo método.
- Token, senha e segredo não entram em log nem em atributo de trace.

## Quando abrir cada referência

Ache na tabela o que você vai registrar.

| Quando | Leia |
|---|---|
| Vai criar ou revisar um log: eventos, correlação e dados sensíveis. | [logs/overview](references/logs/overview.md) |
| Vai escrever o texto da mensagem. | [logs/log-messages](references/logs/log-messages.md) |
| Precisa escolher o nível, ou separar o log da resposta de erro. | [logs/log-levels-vs-http-errors](references/logs/log-levels-vs-http-errors.md) |
| Vai instrumentar um fluxo: nomes, atributos, erros e propagação. | [traces/overview](references/traces/overview.md) |
