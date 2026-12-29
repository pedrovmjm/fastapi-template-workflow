# Clients, resiliência e erros externos

## Clients HTTP Assíncronos

Clients externos devem ser pequenos, tipados e focados no contrato do provider. Eles não devem conter regra de negócio do domínio; essa decisão pertence ao service.

### Regras

- Use `httpx.AsyncClient` como client HTTP assíncrono em aplicação async.
- Configure base URL, headers padrão e timeout no provider.
- Configure `httpx.Timeout` explicitamente, usando valores vindos de `settings`.
- Defina configurações globais do HTTP client em um value domain dedicado, como `src/configs/values_domains/httpx_client.py`.
- Injete o client no repository ou integration client.
- Tipar request e response com modelos internos quando o contrato for relevante.
- Não retorne response crua do HTTP client para o service.
- Não monte URL com concatenação insegura de entrada do usuário.

### Estrutura Recomendada

- `src/integrations/{provider}/client.py` para client dedicado, quando existir camada de integração.
- `src/repository/{dominio}/` quando a integração é tratada como execução técnica de um caso de uso.
- `src/configs/providers/` para singleton, settings e factory.

### Checklist

- [ ] Client tem base URL controlada.
- [ ] Timeout está configurado.
- [ ] Request/response são tipados quando necessário.
- [ ] Headers sensíveis não são logados.
- [ ] Service não conhece detalhes de HTTP externo.

## Timeout, Retry e Circuit Breaker

Integrações falham. O padrão deve limitar espera, custo e efeito cascata. Retry sem critério pode duplicar operações e piorar incidentes.

### Timeout

- Defina timeout explícito por integração.
- Separe connect/read/write/pool quando a biblioteca suportar.
- Use timeout menor para endpoints síncronos de usuário e maior para jobs controlados.
- Não deixe request externo sem limite.

### Retry

- Use retry para falhas transitórias: timeout, conexão, `429`, `502`, `503`, `504`.
- Não retry em `400`, `401`, `403`, validação ou erro permanente.
- Use backoff com jitter.
- Limite tentativas.
- Faça retry de escrita apenas com idempotency key ou garantia equivalente.

### Circuit Breaker e Bulkhead

- Use circuit breaker em providers instáveis ou críticos.
- Use limite de concorrência para proteger pool e custo.
- Defina fallback somente quando o domínio aceita resposta degradada.
- Exponha estado degradado em logs/traces/metrics sem vazar dados.

### Checklist

- [ ] Timeout explícito existe.
- [ ] Retry é limitado e idempotente.
- [ ] Backoff com jitter foi considerado.
- [ ] Escritas externas não duplicam efeito.
- [ ] Falha do provider não derruba fluxo além do necessário.

## Mapeamento de Erros Externos

Erro externo não deve vazar cru para o contrato público. Traduza status, códigos e timeouts do provider para exceções internas conhecidas, depois deixe `fastapi` (errors) cuidar do envelope público.

### Regras

- Capture timeout, erro de conexão e status HTTP inesperado.
- Preserve metadados seguros: provider, operação, status externo, código externo e correlation id.
- Não inclua token, payload sensível ou response completa em exceção.
- Diferencie erro transitório de erro permanente.
- Mapeie rate limit externo para exceção específica.
- Mapeie autenticação/configuração inválida como falha técnica operacional.

### Categorias

- `ExternalTimeoutError`
- `ExternalConnectionError`
- `ExternalRateLimitError`
- `ExternalAuthenticationError`
- `ExternalValidationError`
- `ExternalUnexpectedError`

Os nomes concretos podem variar por projeto, mas a categorização deve ficar clara.

### Checklist

- [ ] Timeout e conexão são tratados.
- [ ] Status externo vira exceção interna conhecida.
- [ ] Dados sensíveis são omitidos.
- [ ] Erro transitório é distinguido de permanente.
- [ ] Service recebe erro técnico, não response crua.
