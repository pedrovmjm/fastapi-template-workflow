---
name: fastapi
description: "Organiza código FastAPI por camadas: composição, endpoints, contratos, erros, services, repositories, configuração, middlewares e docstrings. Use ao criar ou alterar código de uma aplicação FastAPI."
---
# FastAPI

- Siga o padrão que o projeto já usa. Divergência com a referência é decisão a registrar.
- Abra só as referências da camada que vai mudar.

## Quando abrir cada referência

Ache na tabela o que você vai mexer e abra só aquelas linhas. O `overview` de cada camada traz as regras; os demais arquivos, o detalhe.

### Onde colocar o código

| Quando | Leia |
|---|---|
| Não sabe em qual camada a responsabilidade fica. | [boundaries/overview](references/boundaries/overview.md) |
| A regra está entre o service e o repository. | [boundaries/service-repository-boundaries](references/boundaries/service-repository-boundaries.md) |
| Um caso de uso coordena várias chamadas assíncronas. | [boundaries/async-orchestration](references/boundaries/async-orchestration.md) |

### Aplicação

| Quando | Leia |
|---|---|
| Vai mexer em app factory, lifespan ou registro de routers. | [app/overview](references/app/overview.md) |
| Vai montar ou reorganizar a inicialização. | [app/application-composition](references/app/application-composition.md) |
| Vai criar ou trocar uma dependência `Depends`. | [app/dependency-injection](references/app/dependency-injection.md) |
| Vai registrar um exception handler. | [app/error-handling](references/app/error-handling.md) |
| Há I/O, código bloqueante ou dúvida entre `def` e `async def`. | [app/async-guidelines](references/app/async-guidelines.md) |

### Endpoints

| Quando | Leia |
|---|---|
| Vai criar ou alterar uma rota. | [endpoints/overview](references/endpoints/overview.md) |
| Vai criar ou dividir um router. | [endpoints/router-patterns](references/endpoints/router-patterns.md) |
| Precisa escolher o status, inclusive resposta vazia. | [endpoints/status-codes](references/endpoints/status-codes.md) |
| A rota recebe filtro, ordenação ou paginação. | [endpoints/query-params](references/endpoints/query-params.md) |
| Vai documentar a rota no OpenAPI. | [endpoints/endpoint-documentation](references/endpoints/endpoint-documentation.md) |

### Contratos de dados

| Quando | Leia |
|---|---|
| Vai criar ou alterar um modelo Pydantic. | [data-models/overview](references/data-models/overview.md) |
| Vai definir a entrada e a saída de uma rota. | [data-models/request-response-contracts](references/data-models/request-response-contracts.md) |
| Vai definir limites e validação de campos. | [data-models/field-rules](references/data-models/field-rules.md) |
| A resposta usa `data`, `links` e `meta`. | [data-models/open-finance-envelope](references/data-models/open-finance-envelope.md) |
| O modelo representa o que está no banco. | [data-models/persistence-data-models](references/data-models/persistence-data-models.md) |

### Erros

| Quando | Leia |
|---|---|
| Uma rota pode falhar e o cliente precisa saber como. | [errors/overview](references/errors/overview.md) |
| Vai definir o corpo da resposta de erro. | [errors/error-contract](references/errors/error-contract.md) |
| Vai criar uma exceção e convertê-la em status. | [errors/exception-mapping](references/errors/exception-mapping.md) |
| Vai tratar o erro 422 do FastAPI ou Pydantic. | [errors/validation-errors](references/errors/validation-errors.md) |

### Services

| Quando | Leia |
|---|---|
| Vai criar ou alterar regra de negócio. | [services/overview](references/services/overview.md) |
| Vai criar um service novo. | [services/service-pattern](references/services/service-pattern.md) |
| O service precisa de repository, provider ou client. | [services/service-dependency-injection](references/services/service-dependency-injection.md) |
| O service combina ou transforma dados. | [services/data-manipulation](references/services/data-manipulation.md) |

### Repositories

| Quando | Leia |
|---|---|
| Vai acessar banco, storage ou API a partir da aplicação. | [repositories/overview](references/repositories/overview.md) |
| Vai criar um repository, escrever query ou mexer em storage. | [repositories/execution](references/repositories/execution.md) |
| Vai chamar a API da OpenAI. | [repositories/openai-execution](references/repositories/openai-execution.md) |

### Configuração

| Quando | Leia |
|---|---|
| Vai adicionar variável de ambiente ou client técnico. | [configs/overview](references/configs/overview.md) |
| Vai mexer em como as settings são carregadas. | [configs/settings-loader](references/configs/settings-loader.md) |
| Vai declarar um grupo de configurações e seus defaults. | [configs/values-domains](references/configs/values-domains.md) |
| O client deve ser criado uma vez e reutilizado. | [configs/provider-singletons](references/configs/provider-singletons.md) |
| Vai criar o client de um serviço externo. | [configs/external-client-provider](references/configs/external-client-provider.md) |

### Middlewares

| Quando | Leia |
|---|---|
| Vai criar um middleware: ordem, correlation id e cabeçalhos de segurança. | [middleware/overview](references/middleware/overview.md) |

### Vários formatos ou estratégias

| Quando | Leia |
|---|---|
| O mesmo fluxo tem mais de uma implementação, por tipo ou formato. | [processing-interfaces/overview](references/processing-interfaces/overview.md) |
| Vai desenhar a interface comum. | [processing-interfaces/processing-type-interfaces](references/processing-interfaces/processing-type-interfaces.md) |
| Vai desenhar o contrato de um service substituível. | [processing-interfaces/service-interfaces](references/processing-interfaces/service-interfaces.md) |
| Vai montar registry, factory e providers. | [processing-interfaces/composition-and-di](references/processing-interfaces/composition-and-di.md) |
| Quer um exemplo completo com `.txt` e `.docx`. | [processing-interfaces/multi-format-example](references/processing-interfaces/multi-format-example.md) |
| Vai documentar interfaces e implementações. | [processing-interfaces/docstrings](references/processing-interfaces/docstrings.md) |

### Documentação do código

| Quando | Leia |
|---|---|
| Vai escrever ou revisar docstrings. | [docstrings/overview](references/docstrings/overview.md) |
| Precisa do formato NumPy seção por seção. | [docstrings/numpy-docstrings](references/docstrings/numpy-docstrings.md) |
