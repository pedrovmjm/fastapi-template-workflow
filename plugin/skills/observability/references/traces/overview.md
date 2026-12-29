# Traces - Observabilidade

Use este guia ao instrumentar endpoints, services, repositories e integrações externas.

## Regras Obrigatórias

- Crie spans por responsabilidade: endpoint, service, repository e integração externa.
- Não registre dados sensíveis em atributos de trace.
- Inclua `correlation_id`, método HTTP, rota e identificadores públicos quando disponíveis.
- Obtenha `correlation_id` do contexto da requisição; não gere IDs de correlação dentro de spans.
- Use nomes estáveis para spans, como `users.service.create_user`.
- Marque erros no span e relance a exceção para tratamento global.
- Operações assíncronas paralelas devem criar spans próprios quando representarem I/O relevante.
- Crie span onde a falha ou a lentidão precise ser diagnosticada em produção: I/O, integração e caso de uso relevante.

## Exemplo de Instrumentação

```python
from opentelemetry import trace
from opentelemetry.trace import Status, StatusCode

from src.models.users.response.user_response import UserResponse

tracer = trace.get_tracer("app.users")


class UserService:
    """Executa casos de uso de usuário com tracing padronizado."""

    async def get_user_response(
        self,
        user_id: str,
        correlation_id: str | None,
    ) -> UserResponse | None:
        """Busca um usuário com span de observabilidade.

        Parameters
        ----------
        user_id : str
            Identificador público do usuário.
        correlation_id : str | None
            Identificador de correlação da requisição.

        Returns
        -------
        UserResponse | None
            Usuário encontrado ou `None`.

        Raises
        ------
        Exception
            Relança falhas da camada de persistência após registrar o erro no span.
        """

        with tracer.start_as_current_span("users.service.get_user_response") as span:
            span.set_attribute("app.layer", "service")
            span.set_attribute("app.user_id", user_id)
            if correlation_id is not None:
                span.set_attribute("app.correlation_id", correlation_id)

            try:
                user = await self._repository.get_by_id(user_id=user_id)
                if user is None:
                    span.set_attribute("app.result", "not_found")
                    return None

                span.set_attribute("app.result", "found")
                return UserResponse(id=user.id, status=user.status)
            except Exception as error:
                span.record_exception(error)
                span.set_status(Status(StatusCode.ERROR, str(error)))
                raise
```

## Exemplo com `asyncio.gather`

```python
import asyncio


async def load_dashboard(
    user_id: str, correlation_id: str | None
) -> UserDashboardResponse:
    """Carrega dados de painel em paralelo com spans independentes.

    Parameters
    ----------
    user_id : str
        Identificador público do usuário.
    correlation_id : str | None
        Identificador de correlação da requisição.

    Returns
    -------
    UserDashboardResponse
        Dados consolidados para apresentação do painel.
    """

    with tracer.start_as_current_span("users.service.load_dashboard") as span:
        span.set_attribute("app.layer", "service")
        span.set_attribute("app.user_id", user_id)
        if correlation_id is not None:
            span.set_attribute("app.correlation_id", correlation_id)

        profile_task = asyncio.create_task(
            get_user_response(user_id=user_id, correlation_id=correlation_id)
        )
        sessions_task = asyncio.create_task(
            count_active_sessions(user_id=user_id, correlation_id=correlation_id)
        )

        profile, sessions = await asyncio.gather(profile_task, sessions_task)
        return UserDashboardResponse(profile=profile, active_sessions=sessions)
```

## Checklist

- [ ] Span tem nome estável e orientado à responsabilidade.
- [ ] Atributos não expõem dados sensíveis.
- [ ] Erros são registrados no span e relançados.
- [ ] `correlation_id` é propagado quando disponível.
- [ ] Operações paralelas relevantes possuem rastreamento próprio.
- [ ] Services e repositories relevantes possuem spans próprios ou justificativa explícita para ausência de span.


## Nomes de Spans

Use nomes estáveis e orientados à responsabilidade.

### Formato

```text
{dominio}.{camada}.{acao}
```

### Exemplos

- `users.endpoint.get_user`
- `users.service.create_user`
- `users.repository.get_by_id`
- `payments.integration.authorize`

### Regras

- Não inclua IDs no nome do span.
- Não use frases variáveis.
- Não coloque status no nome; use atributos.
- Prefira nomes curtos e consistentes.

## Atributos Seguros em Traces

Use atributos para diagnóstico sem expor dados sensíveis.

### Permitido

- `app.layer`
- `app.operation`
- `app.result`
- `app.correlation_id`
- identificadores públicos não sensíveis;
- contagens;
- duração;
- nome de provider externo;
- status HTTP.

### Proibido

- token;
- senha;
- API key;
- documento;
- cartão;
- payload completo;
- header `Authorization`;
- SQL com valores sensíveis.

### Exemplo

```python
span.set_attribute("app.layer", "service")
span.set_attribute("app.operation", "create_user")
span.set_attribute("app.result", "created")
span.set_attribute("app.correlation_id", correlation_id)
```

## Erros em Traces

Use spans para registrar falhas sem engolir exceções.

### Regras

- Use `span.record_exception(error)` para exceções relevantes.
- Use status `ERROR` quando a operação falhar.
- Relance a exceção depois de registrar no span.
- Não coloque payload sensível como atributo.
- O contrato HTTP do erro pertence a `fastapi` (errors).

### Exemplo

```python
from opentelemetry.trace import Status, StatusCode


try:
    result = await repository.get_by_id(user_id=user_id)
except Exception as error:
    span.record_exception(error)
    span.set_status(Status(StatusCode.ERROR, type(error).__name__))
    raise
```

## Correlação em Traces

Use traces para conectar a execução distribuída com logs, erros e respostas HTTP.

### Regras

- O `correlation_id` deve vir de `request.state.correlation_id`, preenchido pelo middleware de correlação.
- Não gere `correlation_id` dentro de spans, services ou repositories.
- Inclua `app.correlation_id` no span de entrada e nos spans manuais relevantes quando disponível.
- Use `trace_id` e `span_id` do provedor de tracing para investigar a árvore de spans; não substitua esses IDs por `correlation_id`.
- Logs de erro e eventos relevantes devem carregar o mesmo `correlation_id` para permitir busca cruzada.
- Respostas HTTP devem propagar `X-Correlation-Id` conforme `fastapi` (middleware).
- O contrato do body de erro pertence a `fastapi` (errors); não adicione campos de tracing no body sem revisar essa skill.

### Exemplo

```python
from opentelemetry import trace


async def get_user(request: Request, user_id: str) -> UserResponse:
    """Busca usuário propagando o identificador de correlação no span."""

    correlation_id = getattr(request.state, "correlation_id", None)
    tracer = trace.get_tracer("app.users")

    with tracer.start_as_current_span("users.endpoint.get_user") as span:
        span.set_attribute("app.layer", "endpoint")
        span.set_attribute("http.route", "/users/{user_id}")
        span.set_attribute("http.method", request.method)
        span.set_attribute("app.user_id", user_id)
        if correlation_id is not None:
            span.set_attribute("app.correlation_id", correlation_id)

        return await service.get_user_response(
            user_id=user_id,
            correlation_id=correlation_id,
        )
```
