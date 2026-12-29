# Documentação Completa de Endpoint

Use este guia para endpoints com OpenAPI rico: request, response, erro e exemplos.

## Regras

- Todo endpoint deve declarar `response_model`.
- Todo endpoint deve declarar `status_code` quando não for o padrão.
- `responses` deve documentar respostas de sucesso adicionais, `204` e erros esperados.
- Exemplos de request pertencem ao modelo de request em `fastapi` (data-models), usando `Field(examples=...)` e `model_config.json_schema_extra`.
- Exemplos de response de sucesso pertencem ao modelo de response em `fastapi` (data-models), usando `Field(examples=...)` e `model_config.json_schema_extra`.
- Evite duplicar exemplos de sucesso em `Body(...)` ou em `responses.content` quando o modelo Pydantic já documenta o schema.
- Exemplos de erro devem seguir `fastapi` (errors).
- A docstring explica intenção de negócio, contrato do endpoint e limites deliberados da operação; ela não implementa regra de negócio.
- Todo `GET` documentado com body deve expor `data`, `meta` e `links`; a montagem dinâmica desses blocos pertence ao helper assíncrono compartilhado.
- `POST`, `PUT` e `PATCH` documentados com body devem expor apenas `data`, sem `meta` nem `links`.

## Exemplo

```python
from fastapi import APIRouter, Depends, status

from src.models.common.error_response import ErrorResponse
from src.models.users.requests.user_create_request import UserCreateRequest
from src.models.users.response.user_response import UserCreatedResponse
from src.services.users.user_service import UserService

router = APIRouter(prefix="/users", tags=["users"])


@router.post(
    "",
    response_model=UserCreatedResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Cria um usuário.",
    description="Cria um usuário e retorna seus dados públicos.",
    responses={
        201: {
            "description": "Usuário criado com sucesso.",
            "model": UserCreatedResponse,
        },
        409: {
            "description": "Usuário já existe.",
            "model": ErrorResponse,
            "content": {
                "application/json": {
                    "example": {
                        "errors": [
                            {
                                "code": 409,
                                "title": "CONFLICT",
                                "message": "A operação conflita com o estado atual do recurso.",
                            }
                        ]
                    }
                }
            },
        },
    },
)
async def create_user(
    payload: UserCreateRequest,
    service: UserService = Depends(),
) -> UserCreatedResponse:
    """Cria um usuário ativo a partir dos dados públicos recebidos.

    Este endpoint inicia o ciclo de vida de uma conta de usuário no domínio da
    aplicação. A rota apenas recebe o contrato HTTP, delega a operação ao
    service e devolve apenas o recurso criado em `data`.

    Parameters
    ----------
    payload : UserCreateRequest
        Dados validados para criação do usuário.
    service : UserService
        Serviço responsável pela regra de criação.

    Returns
    -------
    UserCreatedResponse
        Envelope contendo apenas o usuário criado.
    """

    user = await service.create_user(payload=payload)
    return UserCreatedResponse(data=user)
```
