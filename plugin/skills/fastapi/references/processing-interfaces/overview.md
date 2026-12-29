# Processing Interfaces

Use este guia ao criar ou revisar fluxos com múltiplos tipos de processamento que precisam de interfaces claras, como processadores por formato de documento, estratégia de análise, tipo de importação, parser, extractor, classificador ou normalizador.

## Escopo

Cobre:

- desenho de interfaces para tipos de processamento;
- desenho de interfaces para services quando houver múltiplas implementações;
- composição de múltiplas estratégias por tipo, formato, MIME type, extensão ou configuração;
- registry ou factory para seleção da implementação correta;
- separação entre orquestração, regra de negócio, implementação técnica e persistência;
- docstrings NumPy em pt-BR para interfaces, registries, services e métodos públicos;
- estratégia de evolução para novos tipos sem alterar endpoints ou chamadores.

Não cobre:

- padrão geral de services: use `fastapi` (services);
- contratos Pydantic públicos: use `fastapi` (data-models);
- endpoints, upload HTTP, query params e status code: use `fastapi` (endpoints);
- execução de storage, blob, OCR, banco, parsing técnico pesado ou chamadas externas: use `fastapi` (repositories) e `integrations`;
- ciclo de vida, providers e `Depends`: use `fastapi` (app);
- contrato público de erro: use `fastapi` (errors);
- regra de docstrings fora deste domínio: use `fastapi` (docstrings).

## Regras Obrigatórias

- O endpoint não deve escolher estratégia nem executar processamento técnico.
- O service de aplicação deve receber registry, factory ou implementações pelo construtor.
- Cada tipo de processamento deve implementar uma interface comum.
- Crie interface de service quando houver múltiplas implementações, boundary entre módulos ou necessidade clara de substituição em testes.
- A escolha da implementação deve ser feita por um registry ou factory injetado.
- Adicione novo tipo criando nova implementação, não alterando regras HTTP.
- Implementações de processamento não devem conhecer `Request`, `Response`, `APIRouter` ou `JSONResponse`.
- Processamento bloqueante deve ser isolado em repository, integração, worker, fila ou executor controlado.
- Métodos públicos devem ser `async def`, tipados e com docstrings NumPy em pt-BR.
- Validações de negócio pertencem ao service; detalhes técnicos pertencem à implementação, repository ou integração.
- Erros conhecidos devem usar exceções de domínio ou de aplicação e serem mapeados por `fastapi` (errors).

## Checklist

- [ ] Existe uma interface comum para cada família de processamento.
- [ ] Cada tipo tem implementação própria e coesa.
- [ ] O service recebe registry, factory, implementações ou repositories pelo construtor.
- [ ] O endpoint delega para o service sem decidir estratégia.
- [ ] O fluxo permite adicionar novo tipo com baixo impacto.
- [ ] Docstrings explicam intenção, I/O, limites e erros conhecidos.
- [ ] Código bloqueante não roda diretamente no fluxo async sem adaptação.
- [ ] A skill correta foi usada para endpoints, modelos, erros, repositories e integrações.

## Aprofundamentos

| Quando | Leia |
|---|---|
| Vai desenhar a interface comum. | [processing-interfaces/processing-type-interfaces](processing-type-interfaces.md) |
| Vai desenhar o contrato de um service substituível. | [processing-interfaces/service-interfaces](service-interfaces.md) |
| Vai montar registry, factory e providers. | [processing-interfaces/composition-and-di](composition-and-di.md) |
| Quer um exemplo completo com `.txt` e `.docx`. | [processing-interfaces/multi-format-example](multi-format-example.md) |
| Vai documentar interfaces e implementações. | [processing-interfaces/docstrings](docstrings.md) |
