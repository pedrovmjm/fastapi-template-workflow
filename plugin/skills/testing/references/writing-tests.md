# Escrevendo testes

## Testes Unitários

Teste unitário deve ser pequeno, determinístico e focado em comportamento. Ele deve explicar a regra, não reproduzir a implementação linha a linha.

### Onde Aplicar

- services com regra de negócio;
- funções de manipulação de dados;
- validações puras;
- mappers entre entidade interna e modelo público;
- cálculo de paginação, status interno ou decisões de domínio.

### Estrutura

Testes unitários devem espelhar o caminho do arquivo testado a partir de `src`.

```text
src/services/auth/auth.py
tests/unit/services/auth/test_auth.py
.spec/tests/services/auth/auth.md
```

Esse espelhamento torna explícito qual módulo está sendo validado e evita arquivos genéricos de teste difíceis de navegar.

### Doubles Permitidos

- fake repository em memória quando a regra precisa de dados;
- stub para retorno previsível;
- spy simples para validar chamada relevante;
- mock para exceção difícil de produzir.

Evite mock profundo de várias camadas. Se o teste precisa simular muita coisa, provavelmente ele é de integração ou o design está acoplado demais.

### Padrão de Escrita

- Nomeie o teste pelo comportamento esperado.
- Organize em arrange, act e assert.
- Valide resultado e efeito observável.
- Inclua caso feliz, caso vazio e caso de erro relevante.
- Para cada ponto de comportamento testável, escreva pelo menos 3 testes cobrindo cenários felizes e infelizes.
- Mire cerca de 80% de cobertura unitária no escopo testado.
- Prefira dados mínimos e explícitos.

### Relatório

Ao concluir, gere um relatório curto em `.spec/tests/<dominio>/<arquivo_testado>.md` com:

- arquivo testado;
- arquivo de teste;
- cenários felizes;
- cenários infelizes;
- doubles ou fixtures usados;
- comando executado;
- cobertura obtida.

### Checklist

- [ ] O teste espelha a estrutura do arquivo em `src`.
- [ ] O teste cobre uma regra clara.
- [ ] Há pelo menos 3 testes por ponto de comportamento testável.
- [ ] A cobertura unitária mira cerca de 80% no escopo testado.
- [ ] O teste não depende de banco, rede ou relógio real sem controle.
- [ ] O double é pequeno e compreensível.
- [ ] O assert valida comportamento, não detalhe acidental.
- [ ] Casos de erro relevantes foram cobertos.
- [ ] O relatório foi gerado em `.spec/tests/<dominio>/<arquivo_testado>.md`.

## Testes de Integração

Teste de integração valida se partes reais conversam corretamente. Em FastAPI, isso é essencial para DI, response models, exception handlers, banco, transações, migrations, clients externos e segurança.

### Tipos de Integração

- Endpoint + app factory + DI.
- Endpoint + service + repository fake realista.
- Repository + banco real de teste.
- Migration + schema.
- Client HTTP + mock server/transport.
- Autenticação/autorização + rota protegida.

### Banco de Dados

- Use banco de teste isolado, container ou instância efêmera.
- Aplique migrations antes dos testes quando o risco inclui schema.
- Limpe dados entre testes por transação, truncate ou database temporário.
- Não use banco compartilhado manualmente entre desenvolvedores.

### APIs Externas

- Use mock server, `httpx.MockTransport`, respx ou equivalente.
- Valide método, URL, headers permitidos, timeout e payload.
- Teste mapeamento de status externo para exceção interna.
- Não chame API real em CI comum, salvo sandbox controlado e marcado.

### FastAPI

- Use client assíncrono quando a aplicação é async.
- Monte a aplicação como em produção, com overrides explícitos.
- Valide status code, body, headers relevantes e envelope.
- Teste exception handlers e validation errors.

### Checklist

- [ ] A fronteira real sob risco está incluída.
- [ ] Dependências externas são controladas e determinísticas.
- [ ] Banco/schema é isolado.
- [ ] Contrato público é validado.
- [ ] Erros técnicos são mapeados corretamente.

## Testes E2E de Fluxos

Teste E2E de fluxo valida uma jornada completa observável pela API. Ele não deve ser usado para cada detalhe, mas deve proteger caminhos críticos que quebram quando camadas corretas individualmente não funcionam juntas.

### O Que É Um Fluxo

Um fluxo é uma sequência com intenção de negócio, por exemplo:

- criar usuário, autenticar e consultar perfil;
- criar recurso, listar coleção e buscar item por id;
- iniciar pagamento, receber webhook e consultar status;
- enviar solicitação, processar job e observar resultado;
- tentar acessar recurso de outro tenant e receber erro seguro.

### Regras

- Execute pela borda pública da aplicação sempre que possível.
- Use app montada com middlewares, exception handlers e DI realistas.
- Use banco/container/test database quando o fluxo depende de persistência.
- Use providers externos simulados por contrato ou sandbox marcada.
- Valide estados intermediários somente quando forem parte do contrato do fluxo.
- Teste também uma negação importante: autorização, validação ou recurso inexistente.

### Dados e Ambiente

- Cada teste deve criar seus próprios dados.
- Use ids previsíveis apenas dentro do teste.
- Limpe estado ao final ou use ambiente descartável.
- Não dependa de ordem entre fluxos.
- Marque testes lentos quando necessário para separar CI rápido e completo.

### Checklist

- [ ] O teste cobre uma jornada crítica.
- [ ] O fluxo passa por endpoint, service e persistência quando aplicável.
- [ ] Autenticação/autorização realista foi aplicada.
- [ ] Integrações externas foram simuladas por contrato ou sandbox.
- [ ] Resultado final e envelopes foram validados.
- [ ] Há pelo menos um caso negativo para fluxo sensível.

## Fixtures, Dados e Doubles

Fixtures e doubles devem deixar testes mais claros, não esconder comportamento. Prefira fábricas pequenas e explícitas, com defaults seguros e overrides por teste.

### Fixtures

- Separe fixtures de app, client, settings, banco e usuário autenticado.
- Use escopo curto por padrão.
- Evite fixture que cria muitos dados invisíveis.
- Nomeie fixtures pelo papel no teste.
- Centralize tokens e usuários de teste sem usar segredo real.

### Dados de Teste

- Use builders/factories para payloads repetidos.
- Use dados mínimos para o comportamento.
- Evite snapshots enormes.
- Não use documentos pessoais, tokens ou payloads reais.

### Doubles

- Fake: implementação simples em memória.
- Stub: retorno fixo para cenário específico.
- Spy: registra chamada para assert.
- Mock: simula comportamento ou exceção de dependência.

Use fake para regras de service quando ele deixa o teste mais legível. Use mock para dependências externas, falhas raras ou quando o contrato já é coberto em integração.

### Checklist

- [ ] Fixture não cria estado surpresa.
- [ ] Dados sensíveis não aparecem no teste.
- [ ] Double representa uma fronteira clara.
- [ ] Mock não substitui o comportamento principal sob teste.
- [ ] Factories têm defaults válidos e overrides simples.
