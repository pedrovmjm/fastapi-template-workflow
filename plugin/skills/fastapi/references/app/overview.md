# FastAPI Best Practices - Composição da Aplicação

Use este guia ao criar ou revisar a estrutura principal de uma aplicação FastAPI.

## Escopo

Cobre:

- criação da aplicação (`create_app`);
- organização de routers;
- `lifespan`;
- dependency injection;
- autenticacao/autorizacao como dependencia da aplicacao e propagacao segura de contexto autenticado;
- estrutura transversal de auth em `src/security/` quando o projeto escolher tratar seguranca como capacidade similar a `observability`;
- registro de exception handlers;
- fronteiras assíncronas;
- revisão de acoplamento entre camadas.

Não cobre:

- modelos Pydantic e contratos `data`: use `fastapi` (data-models);
- regras de endpoint e status HTTP: use `fastapi` (endpoints);
- contrato público de erro: use `fastapi` (errors);
- middlewares específicos: use `fastapi` (middleware);
- logs estruturados: use `observability` (logs);
- traces: use `observability` (traces);
- regra de negócio: use `fastapi` (boundaries).

## Regras Obrigatórias

- A aplicação deve ser criada por uma função `async def create_app() -> FastAPI` quando houver inicialização assíncrona.
- `create_app` deve delegar o registro de routers para `_register_routes(app)`.
- `create_app` deve delegar o registro de middlewares para `_register_middlewares(app, settings)`.
- A instância `FastAPI` deve receber metadados e paths públicos a partir de `settings`, como `title`, `description`, `version`, `docs_url`, `redoc_url` e `openapi_url`.
- Routers devem ser registrados em um ponto previsível da aplicação.
- `lifespan` deve concentrar abertura e fechamento de recursos globais.
- Dependências devem ser pequenas, tipadas e testáveis.
- Endpoints autenticados devem validar identidade por dependencia, propagar contexto autenticado para services/repositories e reforcar posse/permissao no servidor.
- Handlers de erro devem transformar exceções conhecidas no contrato definido por `fastapi` (errors).
- Código bloqueante não deve rodar diretamente dentro de endpoints assíncronos.
- Configurações devem ser lidas por uma camada própria, não espalhadas em rotas.
- Cada camada deve depender apenas da camada imediatamente necessária.

## Checklist de Revisão

- [ ] Existe ponto único de criação da aplicação.
- [ ] Routers são registrados sem lógica condicional espalhada.
- [ ] Recursos globais são abertos e fechados no `lifespan`.
- [ ] Dependências são tipadas e substituíveis em testes.
- [ ] Endpoints autenticados validam token e propagam contexto seguro entre camadas.
- [ ] Erros de domínio não vazam como exceções cruas para o cliente.
- [ ] Contratos públicos de erro seguem `fastapi` (errors).
- [ ] Não há I/O bloqueante em fluxo assíncrono.
- [ ] A skill correta foi usada para modelos, endpoints, middlewares, logs e traces.

## Aprofundamentos

| Quando | Leia |
|---|---|
| Vai montar ou reorganizar a inicialização. | [app/application-composition](application-composition.md) |
| Vai criar ou trocar uma dependência `Depends`. | [app/dependency-injection](dependency-injection.md) |
| Vai registrar um exception handler. | [app/error-handling](error-handling.md) |
| Há I/O, código bloqueante ou dúvida entre `def` e `async def`. | [app/async-guidelines](async-guidelines.md) |
