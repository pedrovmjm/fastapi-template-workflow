# Integrations - Clients Externos e Webhooks

Use este guia ao criar ou revisar integrações com APIs externas, webhooks, SDKs, serviços de pagamento, mensageria HTTP, providers de IA ou qualquer dependência fora do processo da aplicação.

## Escopo

Cobre:

- clients HTTP assíncronos;
- timeouts, retries, backoff e circuit breaker;
- contratos de request/response externos;
- mapeamento de erros externos para exceções técnicas internas;
- webhooks, assinatura, idempotência e reprocessamento;
- observabilidade segura de integrações;
- limites de consumo, concorrência e custo.

Não cobre:

- regra de negócio após resposta externa: use `fastapi` (services);
- execução técnica dentro de repository existente: use `fastapi` (repositories);
- criação de settings e singleton de client: use `fastapi` (configs);
- segurança transversal e OWASP: use `security`;
- logs/traces detalhados: use `observability` (logs) e `observability` (traces);
- testes de contrato e integração: use `testing`.

## Regras Obrigatórias

- Toda chamada externa deve ter timeout explícito.
- Client HTTP assíncrono deve usar `httpx.AsyncClient`.
- Timeout do `httpx.AsyncClient` deve ser configurado explicitamente a partir de `settings`.
- Configurações globais de HTTP devem ter value domain próprio, como `src/configs/values_domains/httpx_client.py`.
- Retry deve existir apenas para operações idempotentes ou com idempotency key.
- Client externo deve ser injetado, não criado dentro do método de negócio.
- Erro externo deve ser traduzido para exceção interna conhecida.
- Dados sensíveis de request/response externo não devem ir para logs ou traces.
- Webhook deve validar assinatura quando o provider suportar.
- Operações caras devem ter limite de concorrência, custo ou rate limit.

## Checklist

- [ ] Client é assíncrono e configurado por provider.
- [ ] Client HTTP assíncrono usa `httpx.AsyncClient`.
- [ ] Timeout, retry e backoff foram definidos.
- [ ] Timeout explícito do `httpx.AsyncClient` vem de `settings` e do value domain de `httpx_client`.
- [ ] Idempotência foi considerada para escrita externa.
- [ ] Erros externos são mapeados.
- [ ] Webhooks validam assinatura e duplicidade.
- [ ] Logs/traces registram metadados seguros.
