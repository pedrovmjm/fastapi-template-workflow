---
name: integrations
description: "Integrações externas: clientes HTTP, timeout, retry, idempotência, mapeamento de erro e webhooks. Use ao chamar ou receber chamadas de outro sistema."
---
# Integrations

- Não repita operação não idempotente sem chave de idempotência.
- Erro do provedor não chega cru a quem chama.

## Quando abrir cada referência

Abra só o que a tarefa pede. Não carregue tudo.

| Quando | Leia |
|---|---|
| Vai começar ou revisar uma integração. | [overview](references/overview.md) |
| Vai chamar um provedor: client HTTP, timeout, retry e erro externo. | [clients](references/clients.md) |
| Outro sistema chama a sua API, ou você precisa medir a integração. | [webhooks-and-observability](references/webhooks-and-observability.md) |
