# Configs - Settings e Providers

Use este guia ao criar ou revisar arquivos em `src/configs/` e providers de clients técnicos.

## Escopo

Cobre:

- `src/configs/values_domains/`;
- `src/configs/settings.py`;
- leitura de `.env` e variáveis de ambiente;
- modelos de configuração com `Field`;
- providers/singletons de banco, blob e clients externos;
- fechamento de recursos no `lifespan`.

Não cobre:

- uso do client em queries ou chamadas externas: use `fastapi` (repositories);
- regra de negócio: use `fastapi` (services);
- app factory e registro do lifespan: use `fastapi` (app);
- contratos HTTP: use `fastapi` (endpoints) e `fastapi` (data-models).

## Regras Obrigatórias

- Configurações por domínio devem ficar em `src/configs/values_domains/`.
- Cada domínio de configuração deve ser um `BaseModel` com `Field`.
- `settings.py` deve centralizar leitura de `.env` e variáveis de ambiente.
- Variáveis de ambiente devem sobrescrever defaults dos `values_domains`.
- Código de service e repository não deve acessar `os.environ`.
- Providers devem criar clients técnicos de forma centralizada.
- Singletons devem ser protegidos contra criação concorrente quando async.
- Clients com `close`/`aclose` devem ter função de fechamento.
- Segredos não devem ter valor default real.

## Estrutura Recomendada

```text
src/
└── configs/
    ├── __init__.py
    ├── settings.py
    ├── external_api.py
    ├── database.py
    ├── blob.py
    └── values_domains/
        ├── __init__.py
        ├── server.py
        ├── external_api.py
        ├── database.py
        └── blob.py
```

## Checklist

- [ ] `values_domains` define modelos e defaults seguros.
- [ ] `settings.py` lê `.env` quando existir e variáveis de ambiente.
- [ ] Providers criam clients centralizados.
- [ ] Services e repositories recebem dependências, não leem ambiente.
- [ ] Clients assíncronos são fechados no shutdown.
- [ ] Segredos não aparecem em logs, traces ou exemplos reais.

## Aprofundamentos

| Quando | Leia |
|---|---|
| Vai mexer em como as settings são carregadas. | [configs/settings-loader](settings-loader.md) |
| Vai declarar um grupo de configurações e seus defaults. | [configs/values-domains](values-domains.md) |
| O client deve ser criado uma vez e reutilizado. | [configs/provider-singletons](provider-singletons.md) |
| Vai criar o client de um serviço externo. | [configs/external-client-provider](external-client-provider.md) |
