# Domain - Fronteiras de Domínio

Regras para decidir em qual camada uma responsabilidade fica: transporte HTTP, regra de negócio, persistência ou configuração.

| Responsabilidade | Camada |
|---|---|
| Rota, status, query param, documentação HTTP | [endpoints](../endpoints/overview.md) |
| Contrato de entrada e saída | [data-models](../data-models/overview.md) |
| Regra de negócio e orquestração | [services](../services/overview.md) |
| Acesso a banco, storage e APIs | [repositories](../repositories/overview.md) |
| Ambiente e clients | [configs](../configs/overview.md) |

## Regras Obrigatórias

- Cada camada deve ter uma responsabilidade principal.
- Services não devem importar `Request`, `Response`, `APIRouter` ou outros detalhes HTTP.
- Repositories não devem conhecer modelos de resposta HTTP.
- Configs/providers não devem conter regra de negócio.
- Entidades internas podem ser dataclasses, modelos de ORM ou tipos próprios.
- Contratos Pydantic públicos pertencem a `fastapi` (data-models).
- Evite misturar regra de negócio, persistência e transporte HTTP no mesmo arquivo.

## Estrutura Recomendada

```text
src/
├── models/
│   └── users/
│       ├── requests/
│       │   └── user_create_request.py
│       ├── response/
│       │   └── user_create_response.py
│       ├── persistence/
│       │   └── user_record.py
│       └── commons/
├── repository/
│   └── users/
│       └── user_repository.py
├── services/
│   └── users/
│       └── user_service.py
└── routes/
   └── users/
       └── users.py
```

## Checklist

- [ ] Cada camada possui uma responsabilidade clara.
- [ ] Código de domínio não depende de `Request`, `Response` ou detalhes de rota.
- [ ] Services seguem `fastapi` (services).
- [ ] Repositories seguem `fastapi` (repositories).
- [ ] Configurações e providers seguem `fastapi` (configs).

## Aprofundamentos

| Quando | Leia |
|---|---|
| A regra está entre o service e o repository. | [boundaries/service-repository-boundaries](service-repository-boundaries.md) |
| Um caso de uso coordena várias chamadas assíncronas. | [boundaries/async-orchestration](async-orchestration.md) |
