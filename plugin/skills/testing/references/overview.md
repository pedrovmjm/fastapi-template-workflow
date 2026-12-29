# Tests - Unidade, Integração e E2E

Use este guia ao criar ou revisar testes automatizados para endpoints, services, repositories, integrações externas, contratos de erro, envelopes e fluxos completos.

## Escopo

Cobre:

- estratégia de testes unitários, integração e E2E;
- uso de `pytest`, fixtures, `pytest-asyncio` ou equivalente;
- testes de endpoints FastAPI com client assíncrono;
- testes de services com doubles bem delimitados;
- testes de repositories com banco/container/test database quando necessário;
- validação de envelopes `data`, `meta`, `links` e `errors`;
- testes de fluxos ponta a ponta por comportamento de usuário/API.

Não cobre:

- definição de status HTTP esperado: use `fastapi` (endpoints);
- definição de contratos Pydantic: use `fastapi` (data-models) e `fastapi` (errors);
- regra de negócio: use `fastapi` (services);
- queries e persistência: use `fastapi` (repositories) e `database`;
- política de segurança: use `security`;
- processo SPC de cobertura por tarefa: use `spec`.

## Regras Obrigatórias

- Todo comportamento novo deve ter pelo menos um teste no nível adequado.
- Teste unitário valida regra isolada; teste de integração valida fronteiras reais; teste E2E valida fluxo completo.
- Testes devem espelhar a estrutura do arquivo testado para deixar a relação óbvia.
- Para testar `src/services/auth/auth.py`, crie o teste unitário em `tests/unit/services/auth/test_auth.py`.
- Para outros níveis, preserve o mesmo caminho de domínio dentro do diretório do nível: `tests/integration/services/auth/test_auth.py` ou `tests/e2e/services/auth/test_auth.py`, quando fizer sentido.
- A meta mínima para unitários é cerca de 80% de cobertura no escopo testado.
- Cada ponto de comportamento testável deve ter pelo menos 3 testes, combinando cenários felizes e infelizes.
- Não substitua integração ou E2E por mocks quando o risco está na fiação, contrato, banco ou provider.
- Mocks devem representar dependências externas ou cenários difíceis, não esconder bugs de integração interna.
- Testes async devem usar client e fixtures compatíveis com async.
- Erros devem validar envelope `errors[].code/title/message`.
- Listagens devem validar `data`, `meta` e `links`.
- Testes de segurança devem incluir casos negativos de autorização.
- Ao concluir os testes, gere um pequeno relatório em `.spec/tests/<dominio>/<arquivo_testado>.md` descrevendo os cenários exercitados, comandos usados e resultado de cobertura.

## Estrutura de Arquivos de Teste

Clone a estrutura do repositório a partir de `src` dentro do nível de teste escolhido.

```text
src/services/auth/auth.py
tests/unit/services/auth/test_auth.py
.spec/tests/services/auth/auth.md
```

Use o mesmo padrão para endpoints, repositories, clients e módulos auxiliares:

```text
src/routes/health/health.py
tests/integration/routes/health/test_health.py
.spec/tests/routes/health/health.md
```

## Relatório de Testes

Cada arquivo ou componente testado deve ter um relatório curto em `.spec/tests/<dominio>/<arquivo_testado>.md`.

Inclua:

- arquivo testado;
- arquivo(s) de teste criados ou alterados;
- cenários felizes cobertos;
- cenários infelizes cobertos;
- doubles, fixtures ou dependências reais usadas;
- comando executado;
- resultado de cobertura, mirando cerca de 80% de unitários no escopo testado.

Exemplo:

```markdown
# src/services/auth/auth.py

## Testes

- tests/unit/services/auth/test_auth.py

## Cenários

- Login válido retorna usuário autenticado.
- Credenciais inválidas retornam erro de autenticação.
- Usuário inativo é bloqueado.

## Execução

- Comando: `pytest tests/unit/services/auth/test_auth.py --cov=src/services/auth --cov-report=term-missing`
- Cobertura unitária: 82%
```

## Checklist

- [ ] O caminho do teste espelha o caminho do arquivo em `src`.
- [ ] Há teste unitário para regra de negócio relevante.
- [ ] Há pelo menos 3 testes por ponto de comportamento testável.
- [ ] Unitários miram cerca de 80% de cobertura no escopo testado.
- [ ] Há teste de integração para repository, banco, client externo ou endpoint quando a fiação importa.
- [ ] Há teste E2E para fluxo crítico de negócio/API.
- [ ] Mocks são usados apenas onde reduzem custo sem ocultar risco real.
- [ ] Contratos de sucesso e erro são validados.
- [ ] Casos negativos cobrem validação, autorização e recurso inexistente.
- [ ] Relatório curto foi gerado em `.spec/tests/<dominio>/<arquivo_testado>.md`.

## Estratégia de Testes

A cobertura deve seguir o risco do comportamento. Nem tudo precisa de E2E, mas fluxos críticos não devem depender apenas de mocks. Use uma pirâmide pragmática: muitos testes unitários, bons testes de integração nas fronteiras e poucos E2E cobrindo jornadas essenciais.

### Níveis de Teste

- Unitário: valida uma função, método ou service isolado.
- Integração: valida duas ou mais partes reais trabalhando juntas, como endpoint + DI, repository + banco, ou client + contrato externo simulado.
- E2E de fluxo: valida uma jornada completa pela API, com a aplicação montada e dependências realistas ou containers controlados.

### Quando Usar Cada Nível

- Use unitário para regras puras, validações, transformação de dados e decisões de negócio.
- Use integração quando o risco está em DI, serialização, banco, transação, migration, auth, OpenAPI, clients ou mapeamento de erro.
- Use E2E quando o risco está no fluxo completo: criar recurso, consultar, atualizar, autorizar, integrar e observar o resultado final.

### O Que Não Fazer

- Não testar só o mock.
- Não mockar o próprio código que deveria ser verificado.
- Não escrever E2E para toda variação pequena quando um unitário resolveria.
- Não depender de ordem global entre testes.
- Não usar dados reais de produção.

### Matriz Prática

| Área | Unitário | Integração | E2E |
| --- | --- | --- | --- |
| Service | Regras e transformação | Service com repositories fake realistas | Fluxo que passa pelo endpoint |
| Endpoint | Validação leve via client | Router, DI, response model, erro | Jornada API completa |
| Repository | Mappers puros | Banco real/test database | Fluxo com persistência realista |
| Client externo | Mapeamento de request/response | HTTP mock server/transport | Fluxo com sandbox quando existir |
| Segurança | Decisões de permissão | Token/DI/rota | Tentativa permitida e negada no fluxo |

### Checklist

- [ ] O nível de teste corresponde ao risco.
- [ ] Fluxos críticos têm E2E.
- [ ] Fronteiras técnicas têm integração.
- [ ] Regras de negócio têm unitários claros.
- [ ] Testes são determinísticos e independentes.
