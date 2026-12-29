# Padrão e execução de repositories

## Padrão de Repository

Repository é a camada de execução técnica usada pelo service.

### O Que Um Repository Pode Fazer

- executar query;
- chamar procedure;
- ler ou escrever blob;
- chamar API externa por client já configurado;
- chamar OpenAI por meio de client configurado;
- converter resultado técnico em entidade interna;
- capturar erro técnico e relançar exceção técnica conhecida.

### O Que Um Repository Não Deve Fazer

- decidir regra de negócio;
- montar response público;
- retornar wrapper `data`;
- decidir status HTTP;
- ler `.env`;
- criar client global;
- definir política de timeout, retry, circuit breaker ou webhook;
- aplicar autorização do usuário final.

### Entidades Internas

Entidades internas podem ser dataclasses para desacoplar repository de Pydantic público.

```python
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class UserEntity:
    """Representa usuário como entidade interna de persistência."""

    id: str
    status: str
```

## Queries e Persistência

Use este guia para repositories que executam banco de dados.

### Regras

- Use client ou sessão assíncrona.
- Parametrize queries.
- Não concatene dados do usuário em SQL.
- Retorne entidade interna, primitivo tipado ou `None`.
- Não retorne rows crus para service quando isso vaza detalhe de banco.
- Não abra conexão dentro do método quando a conexão vem de provider.

### Exemplo

```python
class UserRepository:
    """Executa queries de usuários."""

    async def count_active_sessions(self, user_id: str) -> int:
        """Conta sessões ativas de um usuário.

        Parameters
        ----------
        user_id : str
            Identificador público do usuário.

        Returns
        -------
        int
            Quantidade de sessões ativas.
        """

        value = await self._database.fetch_val(
            "SELECT COUNT(*) FROM sessions WHERE user_id = :user_id AND active = TRUE",
            {"user_id": user_id},
        )
        return int(value or 0)
```

## Blob e Storage

Use repository para executar leitura e escrita de blobs quando o service precisa de arquivos ou objetos.

### Regras

- O client de blob entra pelo construtor.
- O repository não decide regra de negócio sobre o conteúdo.
- O repository pode validar existência técnica.
- O repository deve retornar bytes, stream tipado ou metadado interno.
- Não logue conteúdo do blob.

### Exemplo

```python
class UserDocumentRepository:
    """Executa operações técnicas em blobs de documentos de usuário."""

    def __init__(self, blob_client: BlobClient) -> None:
        self._blob_client = blob_client

    async def download_user_document(self, blob_name: str) -> bytes:
        """Baixa um documento armazenado em blob.

        Parameters
        ----------
        blob_name : str
            Nome técnico do blob a ser baixado.

        Returns
        -------
        bytes
            Conteúdo bruto do blob.
        """

        return await self._blob_client.download_blob(name=blob_name)
```
