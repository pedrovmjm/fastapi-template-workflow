# OpenAI Agents SDK e LangGraph

## OpenAI Agents SDK

Use esta referencia para agentes criados com OpenAI Agents SDK.

### Fontes oficiais

- Tracing: https://openai.github.io/openai-agents-python/tracing/
- Configuration: https://openai.github.io/openai-agents-python/config/
- Tools: https://openai.github.io/openai-agents-python/tools/
- Guardrails: https://openai.github.io/openai-agents-python/guardrails/
- Context management: https://openai.github.io/openai-agents-python/context/

### Estrutura recomendada

- Crie o agente na camada de service ou em modulo de composicao de agentes; repositories ficam para I/O tecnico e clients configurados.
- Injete clients e settings pela infraestrutura existente do projeto.
- Use contexto local do run para carregar `ActorContext`, `correlation_id` e dependencias que tools precisam.
- Se usar agent-as-tool ou handoff, preserve o mesmo contexto autenticado e nao amplie permissao por padrao.

### Auth e tools

- O endpoint/job autentica antes de chamar `Runner.run`.
- A tool valida scope, role, grupo, tenant e posse antes de executar I/O.
- O modelo nao pode fabricar `ActorContext`; injete via closure, contexto local ou dependencia controlada pela aplicacao.
- Tools destrutivas precisam de confirmacao e autorizacao dentro do handler.

### Guardrails

- Use input guardrails para bloquear abuso antes do custo alto quando o risco for conhecido.
- Use tool guardrails quando precisar validar cada chamada de tool.
- Use output guardrails para impedir resposta que exponha dado sensivel ou formato proibido.
- Guardrail e defesa complementar; autorizacao real fica em service/repository/tool handler.

### Tracing e logging

- O SDK possui tracing ligado por padrao.
- Em producao com dados sensiveis, use `RunConfig(trace_include_sensitive_data=False)` ou `OPENAI_AGENTS_TRACE_INCLUDE_SENSITIVE_DATA=0`.
- Mantenha `OPENAI_AGENTS_DONT_LOG_MODEL_DATA=1` e `OPENAI_AGENTS_DONT_LOG_TOOL_DATA=1` como default seguro.
- Use `workflow_name`, `group_id` e metadata segura para correlacionar run com request, tenant e recurso.
- O SDK define loggers `openai.agents` e `openai.agents.tracing`; eles devem seguir a configuracao de logging da aplicacao.

### Checklist

- [ ] `Runner.run` recebe contexto confiavel.
- [ ] Tool sensivel valida permissao antes do side effect.
- [ ] Guardrails foram escolhidos pelo risco real.
- [ ] Tracing nao captura dados sensiveis em producao.
- [ ] Logs do SDK nao registram dados de modelo/tool sensiveis.

## LangGraph

Use esta referencia para agentes, grafos, nodes e threads com LangGraph/LangSmith.

### Fontes oficiais

- LangGraph Platform auth: https://docs.langchain.com/langgraph-platform/auth
- LangSmith observability para LangGraph: https://docs.langchain.com/oss/python/langgraph/observability
- Trace LangGraph applications: https://docs.langchain.com/langsmith/trace-with-langgraph

### LangGraph Platform

- Autenticacao fica em `@auth.authenticate`: validar credencial e retornar identidade.
- Autorizacao fica em `@auth.on`: filtrar, negar ou marcar metadata de threads, runs, crons e assistants.
- Para recursos single-owner, grave `owner` em metadata na criacao e retorne filtro por `owner` em leitura/listagem.
- Para RBAC/ABAC, derive `permissions`, `roles`, `groups` e `tenant_id` no auth handler e valide nos handlers especificos.
- Self-hosted sem auth default precisa de decisao explicita antes de producao.

### LangGraph embutido em FastAPI

- Reutilize o `ActorContext` autenticado pelo endpoint.
- Passe contexto via `configurable`, contexto do grafo ou dependencia controlada pela aplicacao.
- Nodes/tools que acessam dados chamam services/repositories com `ActorContext`.
- O grafo nao deve carregar dados de outro tenant/owner apenas porque o historico cita um id.

### Observabilidade

- LangSmith tracing pode ser ativado por variaveis como `LANGSMITH_TRACING=true` e `LANGSMITH_PROJECT`.
- Adicione metadata segura: ambiente, versao, `correlation_id`, `tenant_id`, ator publico/hash e recurso publico quando seguro.
- Use anonymizers/callbacks quando mensagens, prompts ou outputs puderem conter dado sensivel.
- Nao envie token, documento completo, segredo ou payload sensivel para traces.

### Checklist

- [ ] AuthN roda em toda request protegida.
- [ ] AuthZ filtra recursos por owner/tenant/grupo.
- [ ] Metadata de thread/run inclui owner/tenant seguro quando necessario.
- [ ] Nodes/tools repetem autorizacao antes de I/O ou mutacao.
- [ ] Tracing LangSmith tem metadata segura e redacao/anonymizer quando aplicavel.
