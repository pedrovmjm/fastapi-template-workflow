"""Gera o scaffolding inicial de uma aplicacao FastAPI.

O script mantem a decisao de bootstrap em um unico ponto de entrada, mas
gera a aplicacao em arquivos separados para facilitar manutencao futura.
"""

from __future__ import annotations

import argparse
import os
import re
import stat
import tempfile
import textwrap
from dataclasses import dataclass
from pathlib import Path
from string import Template


@dataclass(frozen=True)
class BootstrapConfig:
    """Agrupa opcoes usadas para renderizar o projeto."""

    target_path: Path
    project_name: str
    project_domain: str
    api_version: str
    force: bool
    dry_run: bool


@dataclass(frozen=True)
class FileTemplate:
    """Representa um arquivo que sera criado pelo bootstrap."""

    relative_path: str
    content: str

    def render(self, config: BootstrapConfig) -> str:
        """Renderiza o conteudo do arquivo usando a configuracao informada."""

        return Template(_normalize_template(self.content)).safe_substitute(
            project_name=config.project_name,
            project_domain=config.project_domain,
            api_version=config.api_version,
        )


def _normalize_template(content: str) -> str:
    """Remove indentacao artificial e garante quebra de linha final."""

    return textwrap.dedent(content).strip() + "\n"


def _normalize_name(value: str) -> str:
    """Normaliza nomes livres para um identificador curto de projeto."""

    normalized = re.sub(r"[^a-zA-Z0-9._-]+", "-", value.strip()).strip("-")
    return normalized or "fastapi-app"


def _normalize_api_version(value: str) -> str:
    """Normaliza a versao publica da API para o formato `vN`."""

    normalized = value.strip().lower()
    if re.fullmatch(r"[0-9]+", normalized):
        normalized = f"v{normalized}"

    if not re.fullmatch(r"v[0-9]+", normalized):
        raise ValueError(
            "A versao da API deve seguir o formato 'v1', 'v2' ou numero inteiro."
        )

    return normalized


def build_file_templates() -> list[FileTemplate]:
    """Monta os templates de arquivos gerados pelo bootstrap."""

    return [
        FileTemplate(
            "pyproject.toml",
            """
            [project]
            name = "$project_name"
            version = "0.1.0"
            description = "Aplicacao FastAPI gerada pelo bootstrap."
            requires-python = ">=3.10"
            dependencies = [
                "fastapi>=0.115.0",
                "httpx>=0.27.0",
                "opentelemetry-api>=1.25.0",
                "opentelemetry-exporter-otlp-proto-http>=1.25.0",
                "opentelemetry-instrumentation-fastapi>=0.46b0",
                "opentelemetry-instrumentation-httpx>=0.46b0",
                "opentelemetry-instrumentation-pymongo>=0.46b0",
                "opentelemetry-instrumentation-sqlalchemy>=0.46b0",
                "opentelemetry-sdk>=1.25.0",
                "pydantic>=2.0.0",
                "pymongo>=4.9.0",
                "PyJWT[crypto]>=2.9.0",
                "python-dotenv>=1.0.0",
                "SQLAlchemy>=2.0.0",
                "aiosqlite>=0.19.0",
                "uvicorn[standard]>=0.30.0",
            ]

            [tool.pytest.ini_options]
            pythonpath = ["."]
            testpaths = ["tests"]
            addopts = "--strict-markers"
            markers = ["unit: unidade isolada", "integration: integração HTTP", "regression: falha anterior"]

            [project.optional-dependencies]
            dev = ["pytest>=8", "ruff>=0.9", "coverage>=7.10.6"]
            object-storage-azure = [
                "azure-storage-blob>=12.20.0",
                "aiohttp>=3.9.0",
            ]
            object-storage-aws = [
                "aiobotocore>=2.13.0",
            ]
            object-storage = [
                "azure-storage-blob>=12.20.0",
                "aiohttp>=3.9.0",
                "aiobotocore>=2.13.0",
            ]
            """,
        ),
        FileTemplate(
            ".env.example",
            """
            APP__NAME=$project_name
            APP__DOMAIN=$project_domain
            APP__DESCRIPTION=API FastAPI gerada pelo bootstrap.
            APP__VERSION=0.1.0
            APP__ENVIRONMENT=local
            APP__DEFAULT_API_VERSION=$api_version
            APP__API_ROUTE_BASE_PREFIX=/api-internal
            APP__API_VERSION_HEADER_NAME=X-API-Version
            APP__CORRELATION_ID_HEADER_NAME=X-Correlation-Id
            APP__DOCS_URL=/docs
            APP__REDOC_URL=/redoc
            APP__OPENAPI_URL=/openapi.json

            TIME__TIMEZONE=America/Sao_Paulo

            SERVER__HOST=0.0.0.0
            SERVER__PORT=8000
            SERVER__RELOAD=false
            SERVER__WORKERS=1
            SERVER__LOOP=auto
            SERVER__LOG_LEVEL=info
            SERVER__PROXY_HEADERS=true
            SERVER__FORWARDED_ALLOW_IPS=*
            SERVER__TIMEOUT_KEEP_ALIVE_SECONDS=5
            SERVER__LIMIT_CONCURRENCY=0

            CORS__ENABLED=true
            CORS__ALLOW_ORIGINS=http://localhost:3000,http://127.0.0.1:3000,http://localhost:5173,http://127.0.0.1:5173
            CORS__ALLOW_CREDENTIALS=true
            CORS__ALLOW_METHODS=GET,POST,PUT,PATCH,DELETE,OPTIONS,HEAD
            CORS__ALLOW_HEADERS=Authorization,Content-Type,Accept,X-Correlation-Id,X-API-Version
            CORS__EXPOSE_HEADERS=X-Correlation-Id,X-API-Version
            CORS__MAX_AGE=600

            HTTPX_CLIENT__TIMEOUT_SECONDS=30
            HTTPX_CLIENT__CONNECT_TIMEOUT_SECONDS=10
            HTTPX_CLIENT__MAX_CONNECTIONS=100
            HTTPX_CLIENT__MAX_KEEPALIVE_CONNECTIONS=20

            AUTH__ENABLED=false
            AUTH__TENANT_ID=
            AUTH__AUDIENCE=
            AUTH__ISSUER=
            AUTH__METADATA_URL=
            AUTH__JWKS_URL=
            AUTH__ALLOWED_ALGORITHMS=RS256
            AUTH__GRAPH_ENRICHMENT_ENABLED=false
            AUTH__GRAPH_CLIENT_ID=
            AUTH__GRAPH_CLIENT_SECRET=
            AUTH__GRAPH_SCOPE=https://graph.microsoft.com/.default
            AUTH__GRAPH_BASE_URL=https://graph.microsoft.com/v1.0
            AUTH__GRAPH_USER_SELECT=id,displayName,mail,userPrincipalName,department,jobTitle,officeLocation,mobilePhone,businessPhones
            AUTH__GRAPH_INCLUDE_MANAGER=true
            AUTH__GRAPH_INCLUDE_GROUPS=true
            AUTH__GRAPH_INCLUDE_PHOTO=true
            AUTH__GRAPH_MAX_GROUP_PAGES=5

            LOGGING__LEVEL=INFO
            LOGGING__JSON_ENABLED=true

            TELEMETRY__ENABLED=true
            TELEMETRY__SERVICE_NAME=$project_name
            TELEMETRY__SERVICE_NAMESPACE=$project_domain
            TELEMETRY__EXPORTER=console
            TELEMETRY__SAMPLE_RATE=1.0
            TELEMETRY__EXCLUDED_URLS=/api-internal/$api_version/health
            TELEMETRY__INSTRUMENT_FASTAPI=true
            TELEMETRY__FASTAPI_EXCLUDE_INTERNAL_SPANS=true
            TELEMETRY__INSTRUMENT_HTTPX=true
            TELEMETRY__HTTPX_INSTRUMENTATION_MODE=managed_client
            TELEMETRY__INSTRUMENT_MONGO=true
            TELEMETRY__INSTRUMENT_SQLALCHEMY=true
            TELEMETRY__CAPTURE_REQUEST_HEADERS=x-request-id,x-correlation-id,x-api-version
            TELEMETRY__CAPTURE_RESPONSE_HEADERS=x-request-id,x-correlation-id,x-api-version
            TELEMETRY__SANITIZE_FIELDS=authorization,cookie,set-cookie,password,token,api_key,access_token,refresh_token
            TELEMETRY__OTLP_TRACES_ENDPOINT=http://localhost:4318/v1/traces
            TELEMETRY__OTLP_HEADERS=
            TELEMETRY__OTLP_TIMEOUT_SECONDS=10
            TELEMETRY__DYNATRACE_ENDPOINT=
            TELEMETRY__DYNATRACE_API_TOKEN=

            MONGO__ENABLED=false
            MONGO__URL=mongodb://localhost:27017
            MONGO__DATABASE_NAME=$project_name
            MONGO__CONNECT_TIMEOUT_MS=10000
            MONGO__SERVER_SELECTION_TIMEOUT_MS=10000
            MONGO__MAX_POOL_SIZE=100

            SQL_DATABASE__ENABLED=true
            SQL_DATABASE__URL=sqlite+aiosqlite:///:memory:
            SQL_DATABASE__ECHO=false

            OBJECT_STORAGE__ENABLED=false
            OBJECT_STORAGE__PROVIDER=azure_blob
            OBJECT_STORAGE__CONTAINER_NAME=
            OBJECT_STORAGE__BUCKET_NAME=
            OBJECT_STORAGE__BASE_PREFIX=
            OBJECT_STORAGE__URL_EXPIRES_SECONDS=3600
            OBJECT_STORAGE__MAX_URL_EXPIRES_SECONDS=86400
            OBJECT_STORAGE__CONNECT_TIMEOUT_SECONDS=10
            OBJECT_STORAGE__READ_TIMEOUT_SECONDS=60
            OBJECT_STORAGE__AZURE_CONNECTION_STRING=
            OBJECT_STORAGE__AZURE_ACCOUNT_URL=
            OBJECT_STORAGE__AZURE_ACCOUNT_NAME=
            OBJECT_STORAGE__AZURE_ACCOUNT_KEY=
            OBJECT_STORAGE__AWS_REGION_NAME=us-east-1
            OBJECT_STORAGE__AWS_ACCESS_KEY_ID=
            OBJECT_STORAGE__AWS_SECRET_ACCESS_KEY=
            OBJECT_STORAGE__AWS_SESSION_TOKEN=
            OBJECT_STORAGE__AWS_ENDPOINT_URL=
            """,
        ),
        FileTemplate(
            "src/__init__.py",
            '"""Pacote principal da aplicacao FastAPI."""\n',
        ),
        FileTemplate(
            "start.py",
            '''
            """Inicia a aplicacao FastAPI via Uvicorn."""

            import uvicorn

            from src.configs.settings import get_settings, print_settings_variables
            from src.observability.logging.logging import configure_logging


            def main() -> None:
                """Carrega configuracoes operacionais e executa o Uvicorn.

                Notes
                -----
                Este entrypoint fica fora de `src` de proposito: ele pertence ao
                startup do processo, nao a composicao HTTP da aplicacao.
                """

                settings = get_settings()
                print_settings_variables(settings=settings)
                configure_logging(settings=settings)
                workers = 1 if settings.server.reload else settings.server.workers

                uvicorn.run(
                    "src.main:app",
                    host=settings.server.host,
                    port=settings.server.port,
                    reload=settings.server.reload,
                    workers=workers,
                    loop=settings.server.loop,
                    log_level=settings.server.log_level,
                    log_config=None,
                    proxy_headers=settings.server.proxy_headers,
                    forwarded_allow_ips=settings.server.forwarded_allow_ips,
                    timeout_keep_alive=settings.server.timeout_keep_alive_seconds,
                    limit_concurrency=settings.server.limit_concurrency or None,
                )


            if __name__ == "__main__":
                main()
            ''',
        ),
        FileTemplate(
            "src/main.py",
            '''
            """Compoe a aplicacao FastAPI e registra recursos globais."""

            import logging
            from collections.abc import AsyncIterator
            from contextlib import asynccontextmanager

            from fastapi import FastAPI
            from fastapi.middleware.cors import CORSMiddleware

            from src.configs.httpx_client import close_httpx_client, get_httpx_client
            from src.configs.mongo import close_mongo_client, get_mongo_client
            from src.configs.object_storage import (
                close_object_storage_client,
                get_object_storage_client,
            )
            from src.configs.settings import Settings, get_settings
            from src.configs.sql_database import close_sql_engine, get_sql_engine
            from src.middlewares.api_version import ApiVersionMiddleware
            from src.middlewares.correlation_id import CorrelationIdMiddleware
            from src.observability.logging.logging import configure_logging
            from src.observability.telemetry.setup import configure_telemetry
            from src.routes.exception_handlers import register_exception_handlers
            from src.routes.health import health

            logger = logging.getLogger("app.main")


            async def open_resources(app: FastAPI) -> None:
                """Abre recursos globais usados pela aplicacao.

                Parameters
                ----------
                app : FastAPI
                    Instancia FastAPI que recebera recursos compartilhados.

                Notes
                -----
                Esta funcao cria o singleton HTTPX de forma assincrona para que
                o fechamento fique centralizado no ciclo de vida da aplicacao.
                """

                settings = get_settings()
                app.state.settings = settings
                app.state.httpx_client = await get_httpx_client(settings=settings)
                app.state.mongo_client = (
                    await get_mongo_client(settings=settings) if settings.mongo.enabled else None
                )
                app.state.sql_engine = (
                    await get_sql_engine(settings=settings)
                    if settings.sql_database.enabled
                    else None
                )
                app.state.object_storage_client = (
                    await get_object_storage_client(settings=settings)
                    if settings.object_storage.enabled
                    else None
                )
                logger.info(
                    "Aplicacao iniciada.",
                    extra={
                        "event": "application.started",
                        "layer": "application",
                        "app_name": settings.app.name,
                        "api_version": settings.app.default_api_version,
                    },
                )


            async def close_resources(app: FastAPI) -> None:
                """Fecha recursos globais usados pela aplicacao.

                Parameters
                ----------
                app : FastAPI
                    Instancia FastAPI que contem recursos compartilhados.
                """

                await close_httpx_client()
                await close_mongo_client()
                await close_sql_engine()
                await close_object_storage_client()
                logger.info(
                    "Aplicacao encerrada.",
                    extra={
                        "event": "application.stopped",
                        "layer": "application",
                    },
                )


            @asynccontextmanager
            async def lifespan(app: FastAPI) -> AsyncIterator[None]:
                """Gerencia abertura e fechamento de recursos globais.

                Parameters
                ----------
                app : FastAPI
                    Instancia FastAPI em execucao.

                Yields
                ------
                None
                    Controle devolvido ao FastAPI enquanto a aplicacao esta ativa.
                """

                await open_resources(app=app)
                try:
                    yield
                finally:
                    await close_resources(app=app)


            def _register_middlewares(app: FastAPI, settings: Settings) -> None:
                """Registra middlewares globais da aplicacao.

                Parameters
                ----------
                app : FastAPI
                    Instancia FastAPI que recebera middlewares.
                settings : Settings
                    Configuracoes usadas para parametrizar middlewares.
                """

                app.add_middleware(
                    ApiVersionMiddleware,
                    default_api_version=settings.app.default_api_version,
                    header_name=settings.app.api_version_header_name,
                    api_route_base_prefix=settings.app.api_route_base_prefix,
                )
                app.add_middleware(
                    CorrelationIdMiddleware,
                    header_name=settings.app.correlation_id_header_name,
                )

                if settings.cors.enabled:
                    app.add_middleware(
                        CORSMiddleware,
                        allow_origins=settings.cors.allow_origins,
                        allow_credentials=settings.cors.allow_credentials,
                        allow_methods=settings.cors.allow_methods,
                        allow_headers=settings.cors.allow_headers,
                        expose_headers=settings.cors.expose_headers,
                        max_age=settings.cors.max_age,
                    )


            def _register_routes(app: FastAPI, settings: Settings) -> None:
                """Registra routers publicos da aplicacao.

                Parameters
                ----------
                app : FastAPI
                    Instancia FastAPI que recebera rotas.
                settings : Settings
                    Configuracoes usadas para montar o prefixo versionado das rotas.
                """

                app.include_router(
                    health.router,
                    prefix=settings.app.resolve_api_router_prefix(),
                )


            def create_app() -> FastAPI:
                """Cria e configura a aplicacao FastAPI.

                Returns
                -------
                FastAPI
                    Aplicacao configurada com settings, middlewares, rotas e lifespan.
                """

                settings = get_settings()
                configure_logging(settings=settings)

                app = FastAPI(
                    title=settings.app.name,
                    description=settings.app.description,
                    version=settings.app.version,
                    docs_url=settings.app.docs_url,
                    redoc_url=settings.app.redoc_url,
                    openapi_url=settings.app.openapi_url,
                    lifespan=lifespan,
                )
                app.state.settings = settings
                configure_telemetry(app=app, settings=settings)

                _register_middlewares(app=app, settings=settings)
                _register_routes(app=app, settings=settings)
                register_exception_handlers(app=app)
                return app


            app = create_app()
            ''',
        ),
        FileTemplate(
            "src/configs/__init__.py",
            '"""Configuracoes e providers tecnicos da aplicacao."""\n',
        ),
        FileTemplate(
            "src/configs/settings.py",
            '''
            """Carrega settings a partir de defaults, `.env` e ambiente."""

            from __future__ import annotations

            import json
            import os
            import re
            import sys
            from collections.abc import Iterator
            from functools import lru_cache
            from pathlib import Path
            from typing import Any, get_args, get_origin

            from dotenv import dotenv_values
            from pydantic import BaseModel, ConfigDict, Field

            from src.configs.values_domains.app import AppValues
            from src.configs.values_domains.auth import AuthValues
            from src.configs.values_domains.cors import CorsValues
            from src.configs.values_domains.httpx_client import HttpxClientValues
            from src.configs.values_domains.logging import LoggingValues
            from src.configs.values_domains.mongo import MongoValues
            from src.configs.values_domains.object_storage import ObjectStorageValues
            from src.configs.values_domains.server import ServerValues
            from src.configs.values_domains.sql_database import SqlDatabaseValues
            from src.configs.values_domains.telemetry import TelemetryValues
            from src.configs.values_domains.time import TimeValues

            _RESET = "\\033[0m"
            _BOLD = "\\033[1m"
            _DIM = "\\033[2m"
            _DOMAIN_COLORS = {
                "app": "\\033[36m",
                "server": "\\033[35m",
                "cors": "\\033[37m",
                "time": "\\033[32m",
                "httpx_client": "\\033[34m",
                "auth": "\\033[91m",
                "logging": "\\033[33m",
                "telemetry": "\\033[95m",
                "mongo": "\\033[92m",
                "sql_database": "\\033[96m",
                "object_storage": "\\033[94m",
            }
            _LOCAL_COLOR = "\\033[32m"
            _PRD_COLOR = "\\033[31m"
            _STAGE_COLOR = "\\033[33m"


            class Settings(BaseModel):
                """Agrupa as configuracoes finais da aplicacao.

                Parameters
                ----------
                is_local : bool
                    Indica se um arquivo `.env` local foi carregado.
                app : AppValues
                    Configuracoes publicas e operacionais da aplicacao.
                server : ServerValues
                    Configuracoes operacionais do processo Uvicorn.
                cors : CorsValues
                    Configuracoes de CORS para browsers e clientes web.
                time : TimeValues
                    Configuracoes de timezone usadas por respostas e agendamentos.
                httpx_client : HttpxClientValues
                    Configuracoes globais do client HTTP assicrono.
                auth : AuthValues
                    Configuracoes de autenticacao, autorizacao e enriquecimento Graph.
                logging : LoggingValues
                    Configuracoes de logging estruturado.
                telemetry : TelemetryValues
                    Configuracoes de instrumentacao OpenTelemetry.
                mongo : MongoValues
                    Configuracoes do provider MongoDB.
                sql_database : SqlDatabaseValues
                    Configuracoes do banco SQL da aplicacao.
                object_storage : ObjectStorageValues
                    Configuracoes do provider de object storage.
                """

                model_config = ConfigDict(extra="forbid")

                is_local: bool = Field(
                    False,
                    description="Indica se a aplicacao carregou um arquivo `.env` local.",
                )
                app: AppValues = Field(
                    default_factory=AppValues,
                    description="Configuracoes publicas e operacionais da aplicacao.",
                )
                server: ServerValues = Field(
                    default_factory=ServerValues,
                    description="Configuracoes operacionais do processo Uvicorn.",
                )
                cors: CorsValues = Field(
                    default_factory=CorsValues,
                    description="Configuracoes de CORS para browsers e clientes web.",
                )
                time: TimeValues = Field(
                    default_factory=TimeValues,
                    description="Configuracoes de timezone usadas pela aplicacao.",
                )
                httpx_client: HttpxClientValues = Field(
                    default_factory=HttpxClientValues,
                    description="Configuracoes globais do client HTTP assincrono.",
                )
                auth: AuthValues = Field(
                    default_factory=AuthValues,
                    description="Configuracoes de autenticacao, autorizacao e Graph.",
                )
                logging: LoggingValues = Field(
                    default_factory=LoggingValues,
                    description="Configuracoes de logging estruturado.",
                )
                telemetry: TelemetryValues = Field(
                    default_factory=TelemetryValues,
                    description="Configuracoes de instrumentacao OpenTelemetry.",
                )
                mongo: MongoValues = Field(
                    default_factory=MongoValues,
                    description="Configuracoes do provider MongoDB.",
                )
                sql_database: SqlDatabaseValues = Field(
                    default_factory=SqlDatabaseValues,
                    description="Configuracoes do banco SQL da aplicacao.",
                )
                object_storage: ObjectStorageValues = Field(
                    default_factory=ObjectStorageValues,
                    description="Configuracoes do provider de object storage.",
                )


            def _find_env_file(start_path: Path | None = None) -> Path | None:
                """Procura `.env` no diretorio atual e nos diretorios pais.

                Parameters
                ----------
                start_path : Path | None
                    Caminho inicial usado na busca. Quando omitido, usa `Path.cwd()`.

                Returns
                -------
                Path | None
                    Caminho do `.env` encontrado ou `None`.
                """

                current_path = start_path or Path.cwd()
                if current_path.is_file():
                    current_path = current_path.parent

                for directory in (current_path, *current_path.parents):
                    env_path = directory / ".env"
                    if env_path.exists():
                        return env_path

                return None


            def _iter_env_settings_paths() -> Iterator[tuple[str, tuple[str, ...]]]:
                """Deriva nomes de ambiente a partir dos dominios de `Settings`.

                Yields
                ------
                tuple[str, tuple[str, ...]]
                    Nome da variavel de ambiente e caminho dentro de `Settings`.
                """

                for domain_name, domain_field in Settings.model_fields.items():
                    domain_type = domain_field.annotation
                    if not isinstance(domain_type, type) or not issubclass(domain_type, BaseModel):
                        continue

                    for value_name in domain_type.model_fields:
                        env_name = f"{domain_name}__{value_name}".upper()
                        yield env_name, (domain_name, value_name)


            def _set_nested_value(
                payload: dict[str, Any],
                path: tuple[str, ...],
                value: Any,
            ) -> None:
                """Define um valor em um dicionario aninhado.

                Parameters
                ----------
                payload : dict[str, Any]
                    Payload acumulado para validacao do Pydantic.
                path : tuple[str, ...]
                    Caminho aninhado do campo em `Settings`.
                value : Any
                    Valor bruto vindo de `.env` ou ambiente.
                """

                current = payload
                for key in path[:-1]:
                    current = current.setdefault(key, {})

                current[path[-1]] = value


            def _coerce_env_value(
                domain_type: type[BaseModel],
                value_name: str,
                value: Any,
            ) -> Any:
                """Converte valores textuais de ambiente para contratos compostos."""

                if not isinstance(value, str):
                    return value

                field_annotation = domain_type.model_fields[value_name].annotation
                if not value.strip() and type(None) in get_args(field_annotation):
                    return None

                if get_origin(field_annotation) is list:
                    stripped_value = value.strip()
                    if not stripped_value:
                        return []

                    if stripped_value.startswith("["):
                        return json.loads(stripped_value)

                    return [item.strip() for item in stripped_value.split(",") if item.strip()]

                return value


            def _colorize(value: str, color: str, enabled: bool) -> str:
                """Aplica cor ANSI quando a saida colorida estiver habilitada."""

                if not enabled:
                    return value

                return f"{color}{value}{_RESET}"


            def _server_runtime_label(settings: Settings) -> tuple[str, str]:
                """Resolve o rotulo visual do ambiente do servidor."""

                environment = settings.app.environment.lower()
                if environment == "production":
                    return "PRD SERVER", _PRD_COLOR

                if settings.is_local or environment in {"local", "development", "test"}:
                    return "LOCAL SERVER", _LOCAL_COLOR

                return f"{environment.upper()} SERVER", _STAGE_COLOR


            def _iter_settings_domains(settings: Settings) -> Iterator[tuple[str, BaseModel]]:
                """Itera apenas dominios Pydantic aninhados em `Settings`."""

                for domain_name in Settings.model_fields:
                    domain_value = getattr(settings, domain_name)
                    if isinstance(domain_value, BaseModel):
                        yield domain_name, domain_value


            _SECRET_FIELDS = frozenset(
                {
                    "graph_client_secret",
                    "azure_connection_string",
                    "azure_account_key",
                    "aws_access_key_id",
                    "aws_secret_access_key",
                    "aws_session_token",
                    "otlp_headers",
                    "dynatrace_api_token",
                }
            )


            def _mask_value(value_name: str, value: Any) -> Any:
                """Oculta segredos e credenciais embutidas em URLs antes de imprimir."""

                if value_name in _SECRET_FIELDS:
                    return "***" if value else value
                if not isinstance(value, str) or "://" not in value:
                    return value
                address, separator, _ = re.sub("(?<=://).*@", "***@", value).partition("?")
                return f"{address}?***" if separator else address


            def print_settings_variables(
                settings: Settings | None = None,
                *,
                use_colors: bool | None = None,
            ) -> None:
                """Imprime variaveis carregadas no terminal, agrupadas por dominio.

                Parameters
                ----------
                settings : Settings | None
                    Settings ja carregadas. Quando omitido, usa `get_settings()`.
                use_colors : bool | None
                    Controla cores ANSI. Quando omitido, usa cores apenas em TTY.
                """

                effective_settings = settings or get_settings()
                colors_enabled = sys.stdout.isatty() if use_colors is None else use_colors
                runtime_label, runtime_color = _server_runtime_label(effective_settings)
                environment = effective_settings.app.environment
                source = ".env + ambiente" if effective_settings.is_local else "ambiente/defaults"

                print(_colorize(runtime_label, f"{_BOLD}{runtime_color}", colors_enabled))
                print(f"{_colorize('environment', _DIM, colors_enabled)} = {environment}")
                print(f"{_colorize('source', _DIM, colors_enabled)}      = {source}")

                for domain_name, domain_value in _iter_settings_domains(effective_settings):
                    color = _DOMAIN_COLORS.get(domain_name, _BOLD)
                    domain_title = domain_name.upper()
                    print()
                    print(_colorize(domain_title, f"{_BOLD}{color}", colors_enabled))

                    for value_name, value in domain_value.model_dump().items():
                        env_name = f"{domain_name}__{value_name}".upper()
                        shown = _mask_value(value_name, value)
                        print(f"  {_colorize(env_name, color, colors_enabled)}={shown}")


            def load_settings(env_path: Path | None = None) -> Settings:
                """Carrega settings com precedencia `.env` menor que ambiente.

                Parameters
                ----------
                env_path : Path | None
                    Caminho opcional do arquivo `.env`. Quando omitido, o loader
                    procura automaticamente no diretorio atual e pais.

                Returns
                -------
                Settings
                    Configuracoes finais validadas.
                """

                requested_env_path = env_path or _find_env_file()
                discovered_env_path = (
                    requested_env_path
                    if requested_env_path is not None and requested_env_path.exists()
                    else None
                )
                env_file_values = dotenv_values(discovered_env_path) if discovered_env_path else {}
                source = {**env_file_values, **os.environ}
                payload: dict[str, Any] = {"is_local": discovered_env_path is not None}

                for env_name, settings_path in _iter_env_settings_paths():
                    value = source.get(env_name)
                    if value is not None:
                        domain_name, value_name = settings_path
                        domain_type = Settings.model_fields[domain_name].annotation
                        parsed_value = _coerce_env_value(
                            domain_type=domain_type,
                            value_name=value_name,
                            value=value,
                        )
                        _set_nested_value(payload=payload, path=settings_path, value=parsed_value)

                return Settings.model_validate(payload)


            @lru_cache(maxsize=1)
            def get_settings() -> Settings:
                """Retorna settings cacheadas para uso por rotas e providers.

                Returns
                -------
                Settings
                    Instancia unica de configuracao validada.
                """

                return load_settings()


            if __name__ == "__main__":
                print_settings_variables()
            ''',
        ),
        FileTemplate(
            "src/configs/httpx_client.py",
            '''
            """Provider singleton para o client HTTPX assincrono."""

            from __future__ import annotations

            import asyncio

            import httpx

            from src.configs.settings import Settings, get_settings
            from src.observability.telemetry.instrumentations import instrument_httpx_client

            _httpx_client: httpx.AsyncClient | None = None
            _streaming_httpx_client: httpx.AsyncClient | None = None
            _httpx_client_lock = asyncio.Lock()
            _streaming_httpx_client_lock = asyncio.Lock()


            async def get_httpx_client(settings: Settings | None = None) -> httpx.AsyncClient:
                """Retorna o singleton assincrono do client HTTPX.

                Parameters
                ----------
                settings : Settings | None
                    Configuracoes da aplicacao. Quando omitidas, usa `get_settings()`.

                Returns
                -------
                httpx.AsyncClient
                    Client HTTP assincrono com timeout e limites explicitos.
                """

                global _httpx_client

                effective_settings = settings or get_settings()
                if _httpx_client is None:
                    async with _httpx_client_lock:
                        if _httpx_client is None:
                            timeout = httpx.Timeout(
                                timeout=effective_settings.httpx_client.timeout_seconds,
                                connect=effective_settings.httpx_client.connect_timeout_seconds,
                            )
                            limits = httpx.Limits(
                                max_connections=effective_settings.httpx_client.max_connections,
                                max_keepalive_connections=(
                                    effective_settings.httpx_client.max_keepalive_connections
                                ),
                            )
                            _httpx_client = httpx.AsyncClient(timeout=timeout, limits=limits)
                            instrument_httpx_client(
                                client=_httpx_client, settings=effective_settings
                            )

                return _httpx_client


            async def get_streaming_httpx_client(
                settings: Settings | None = None,
            ) -> httpx.AsyncClient:
                """Retorna um client HTTPX dedicado a SSE e streaming.

                Parameters
                ----------
                settings : Settings | None
                    Configuracoes da aplicacao. Quando omitidas, usa `get_settings()`.

                Returns
                -------
                httpx.AsyncClient
                    Client HTTP sem spans por chunk, pensado para span manual de inicio/fim.
                """

                global _streaming_httpx_client

                effective_settings = settings or get_settings()
                if _streaming_httpx_client is None:
                    async with _streaming_httpx_client_lock:
                        if _streaming_httpx_client is None:
                            timeout = httpx.Timeout(
                                timeout=effective_settings.httpx_client.timeout_seconds,
                                connect=effective_settings.httpx_client.connect_timeout_seconds,
                            )
                            limits = httpx.Limits(
                                max_connections=effective_settings.httpx_client.max_connections,
                                max_keepalive_connections=(
                                    effective_settings.httpx_client.max_keepalive_connections
                                ),
                            )
                            _streaming_httpx_client = httpx.AsyncClient(
                                timeout=timeout,
                                limits=limits,
                            )

                return _streaming_httpx_client


            async def close_httpx_client() -> None:
                """Fecha os singletons HTTPX quando eles ja foram criados."""

                global _httpx_client, _streaming_httpx_client

                if _httpx_client is not None:
                    await _httpx_client.aclose()
                    _httpx_client = None
                if _streaming_httpx_client is not None:
                    await _streaming_httpx_client.aclose()
                    _streaming_httpx_client = None
            ''',
        ),
        FileTemplate(
            "src/configs/azure_ad.py",
            '''
            """Helpers de configuracao para Azure AD e Microsoft Graph."""

            from src.configs.settings import Settings


            def resolve_azure_ad_metadata_url(settings: Settings) -> str:
                """Resolve a URL OIDC discovery usada para validar tokens Azure AD.

                Parameters
                ----------
                settings : Settings
                    Configuracoes finais da aplicacao.

                Returns
                -------
                str
                    URL OIDC discovery configurada ou derivada do tenant.
                """

                if settings.auth.metadata_url:
                    return settings.auth.metadata_url

                return (
                    "https://login.microsoftonline.com/"
                    f"{settings.auth.tenant_id}/v2.0/.well-known/openid-configuration"
                )


            def resolve_azure_ad_issuer(settings: Settings) -> str:
                """Resolve o issuer esperado para tokens Azure AD v2.0."""

                if settings.auth.issuer:
                    return settings.auth.issuer

                return f"https://login.microsoftonline.com/{settings.auth.tenant_id}/v2.0"


            def resolve_graph_token_url(settings: Settings) -> str:
                """Resolve a URL de token client credentials para Microsoft Graph."""

                return (
                    f"https://login.microsoftonline.com/{settings.auth.tenant_id}/oauth2/v2.0/token"
                )
            ''',
        ),
        FileTemplate(
            "src/configs/mongo.py",
            '''
            """Provider singleton para MongoDB."""

            from __future__ import annotations

            import asyncio
            from typing import Any

            from src.configs.settings import Settings, get_settings

            _mongo_client: Any | None = None
            _mongo_client_lock = asyncio.Lock()


            async def get_mongo_client(settings: Settings | None = None) -> Any:
                """Retorna o singleton do client MongoDB.

                Parameters
                ----------
                settings : Settings | None
                    Configuracoes da aplicacao. Quando omitidas, usa `get_settings()`.

                Returns
                -------
                Any
                    Instancia `AsyncIOMotorClient` configurada.

                Raises
                ------
                RuntimeError
                    Quando a dependencia `motor` nao estiver instalada.
                """

                global _mongo_client

                effective_settings = settings or get_settings()
                if _mongo_client is None:
                    async with _mongo_client_lock:
                        if _mongo_client is None:
                            try:
                                from pymongo import AsyncMongoClient
                            except ImportError as exc:
                                raise RuntimeError(
                                    "Instale as dependencias do pyproject para usar MongoDB.",
                                ) from exc

                            _mongo_client = AsyncMongoClient(
                                effective_settings.mongo.url,
                                connectTimeoutMS=effective_settings.mongo.connect_timeout_ms,
                                serverSelectionTimeoutMS=(
                                    effective_settings.mongo.server_selection_timeout_ms
                                ),
                                maxPoolSize=effective_settings.mongo.max_pool_size,
                            )

                return _mongo_client


            async def get_mongo_database(settings: Settings | None = None) -> Any:
                """Retorna o database MongoDB configurado.

                Parameters
                ----------
                settings : Settings | None
                    Configuracoes da aplicacao. Quando omitidas, usa `get_settings()`.

                Returns
                -------
                Any
                    Database assincrono do Motor.
                """

                effective_settings = settings or get_settings()
                client = await get_mongo_client(settings=effective_settings)
                return client[effective_settings.mongo.database_name]


            async def close_mongo_client() -> None:
                """Fecha o singleton MongoDB quando ele ja foi criado."""

                global _mongo_client

                if _mongo_client is not None:
                    await _mongo_client.close()
                    _mongo_client = None
            ''',
        ),
        FileTemplate(
            "src/configs/sql_database.py",
            '''
            """Provider singleton para banco SQLAlchemy assincrono."""

            from __future__ import annotations

            import asyncio
            from typing import Any

            from src.configs.settings import Settings, get_settings
            from src.observability.telemetry.instrumentations import instrument_sqlalchemy_engine

            _sql_engine: Any | None = None
            _sql_engine_lock = asyncio.Lock()


            def _is_sqlite_memory_url(url: str) -> bool:
                """Indica se a URL usa SQLite em memoria."""

                return url.startswith("sqlite+aiosqlite:///:memory:")


            async def get_sql_engine(settings: Settings | None = None) -> Any:
                """Retorna o singleton do engine SQLAlchemy assincrono.

                Parameters
                ----------
                settings : Settings | None
                    Configuracoes da aplicacao. Quando omitidas, usa `get_settings()`.

                Returns
                -------
                Any
                    Engine assincrono SQLAlchemy configurado.

                Raises
                ------
                RuntimeError
                    Quando as dependencias SQLAlchemy/aiosqlite nao estiverem instaladas.
                """

                global _sql_engine

                effective_settings = settings or get_settings()
                if _sql_engine is None:
                    async with _sql_engine_lock:
                        if _sql_engine is None:
                            try:
                                from sqlalchemy.ext.asyncio import create_async_engine
                                from sqlalchemy.pool import StaticPool
                            except ImportError as exc:
                                raise RuntimeError(
                                    "Instale as dependencias do pyproject para usar SQLAlchemy.",
                                ) from exc

                            engine_kwargs: dict[str, Any] = {
                                "echo": effective_settings.sql_database.echo
                            }
                            if _is_sqlite_memory_url(effective_settings.sql_database.url):
                                engine_kwargs["poolclass"] = StaticPool
                                engine_kwargs["connect_args"] = {"check_same_thread": False}

                            _sql_engine = create_async_engine(
                                effective_settings.sql_database.url,
                                **engine_kwargs,
                            )
                            instrument_sqlalchemy_engine(
                                engine=_sql_engine.sync_engine,
                                settings=effective_settings,
                            )

                return _sql_engine


            async def close_sql_engine() -> None:
                """Fecha o singleton SQLAlchemy quando ele ja foi criado."""

                global _sql_engine

                if _sql_engine is not None:
                    await _sql_engine.dispose()
                    _sql_engine = None
            ''',
        ),
        FileTemplate(
            "src/configs/object_storage.py",
            '''
            """Provider singleton para object storage assincrono."""

            from __future__ import annotations

            import asyncio
            from typing import Any

            from src.configs.settings import Settings, get_settings

            _object_storage_client: Any | None = None
            _object_storage_client_context: Any | None = None
            _object_storage_client_lock = asyncio.Lock()


            async def get_object_storage_client(settings: Settings | None = None) -> Any:
                """Retorna o singleton assincrono do client de object storage.

                Parameters
                ----------
                settings : Settings | None
                    Configuracoes da aplicacao. Quando omitidas, usa `get_settings()`.

                Returns
                -------
                Any
                    Client assincrono do provider configurado.

                Raises
                ------
                RuntimeError
                    Quando o provider estiver desabilitado ou a dependencia opcional
                    do provider escolhido nao estiver instalada.
                """

                global _object_storage_client

                effective_settings = settings or get_settings()
                if not effective_settings.object_storage.enabled:
                    raise RuntimeError("Object storage esta desabilitado nas configuracoes.")

                if _object_storage_client is None:
                    async with _object_storage_client_lock:
                        if _object_storage_client is None:
                            if effective_settings.object_storage.provider == "azure_blob":
                                _object_storage_client = _create_azure_blob_client(
                                    settings=effective_settings,
                                )
                            else:
                                _object_storage_client = await _create_aws_s3_client(
                                    settings=effective_settings,
                                )

                return _object_storage_client


            def _create_azure_blob_client(settings: Settings) -> Any:
                """Cria client assincrono Azure Blob usando dependencia opcional."""

                try:
                    from azure.storage.blob.aio import BlobServiceClient
                except ImportError as exc:
                    raise RuntimeError(
                        "Instale o extra `object-storage-azure` para usar Azure Blob.",
                    ) from exc

                storage_settings = settings.object_storage
                client_kwargs = {
                    "connection_timeout": storage_settings.connect_timeout_seconds,
                    "read_timeout": storage_settings.read_timeout_seconds,
                }

                if storage_settings.azure_connection_string:
                    return BlobServiceClient.from_connection_string(
                        storage_settings.azure_connection_string,
                        **client_kwargs,
                    )

                if not storage_settings.azure_account_url:
                    raise RuntimeError(
                        "Configure OBJECT_STORAGE__AZURE_ACCOUNT_URL ou "
                        "OBJECT_STORAGE__AZURE_CONNECTION_STRING para usar Azure Blob.",
                    )

                return BlobServiceClient(
                    account_url=storage_settings.azure_account_url,
                    credential=storage_settings.azure_account_key,
                    **client_kwargs,
                )


            async def _create_aws_s3_client(settings: Settings) -> Any:
                """Cria client assincrono AWS S3 usando dependencia opcional."""

                global _object_storage_client_context

                try:
                    from aiobotocore.session import get_session
                    from botocore.config import Config
                except ImportError as exc:
                    raise RuntimeError(
                        "Instale o extra `object-storage-aws` para usar AWS S3.",
                    ) from exc

                storage_settings = settings.object_storage
                session = get_session()
                client_kwargs: dict[str, Any] = {
                    "region_name": storage_settings.aws_region_name,
                    "config": Config(
                        connect_timeout=storage_settings.connect_timeout_seconds,
                        read_timeout=storage_settings.read_timeout_seconds,
                    ),
                }

                if storage_settings.aws_endpoint_url:
                    client_kwargs["endpoint_url"] = storage_settings.aws_endpoint_url
                if storage_settings.aws_access_key_id:
                    client_kwargs["aws_access_key_id"] = storage_settings.aws_access_key_id
                if storage_settings.aws_secret_access_key:
                    client_kwargs["aws_secret_access_key"] = storage_settings.aws_secret_access_key
                if storage_settings.aws_session_token:
                    client_kwargs["aws_session_token"] = storage_settings.aws_session_token

                _object_storage_client_context = session.create_client("s3", **client_kwargs)
                return await _object_storage_client_context.__aenter__()


            async def close_object_storage_client() -> None:
                """Fecha o singleton de object storage quando ele ja foi criado."""

                global _object_storage_client, _object_storage_client_context

                if _object_storage_client_context is not None:
                    await _object_storage_client_context.__aexit__(None, None, None)
                    _object_storage_client_context = None
                    _object_storage_client = None
                    return

                if _object_storage_client is not None:
                    close = getattr(_object_storage_client, "close", None)
                    if close is not None:
                        result = close()
                        if result is not None:
                            await result
                    _object_storage_client = None
            ''',
        ),
        FileTemplate(
            "src/configs/values_domains/__init__.py",
            '"""Dominios de valores usados pelo loader de settings."""\n',
        ),
        FileTemplate(
            "src/configs/values_domains/app.py",
            '''
            """Define valores de configuracao da aplicacao."""

            from pydantic import BaseModel, ConfigDict, Field


            class AppValues(BaseModel):
                """Define metadados publicos e operacionais da aplicacao."""

                model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

                name: str = Field(
                    "$project_name",
                    description="Nome publico da aplicacao usado no OpenAPI.",
                    min_length=1,
                    max_length=80,
                )
                domain: str = Field(
                    "$project_domain",
                    description="Dominio funcional principal atendido pela aplicacao.",
                    min_length=1,
                    max_length=80,
                )
                description: str = Field(
                    "API FastAPI gerada pelo bootstrap.",
                    description="Descricao publica exibida na documentacao OpenAPI.",
                    min_length=1,
                    max_length=240,
                )
                version: str = Field(
                    "0.1.0",
                    description="Versao semantica da aplicacao.",
                    min_length=1,
                    max_length=32,
                )
                environment: str = Field(
                    "local",
                    description="Ambiente operacional atual da aplicacao.",
                    min_length=4,
                    max_length=11,
                    pattern="^(local|development|staging|production|test)$",
                )
                default_api_version: str = Field(
                    "$api_version",
                    description="Versao padrao da API quando path e header nao informam uma versao.",
                    min_length=2,
                    max_length=8,
                    pattern="^v[0-9]+$",
                )
                api_route_base_prefix: str = Field(
                    "/api-internal",
                    description="Prefixo base das rotas HTTP internas, sem o segmento de versao.",
                    min_length=2,
                    max_length=128,
                    pattern="^/[a-zA-Z0-9/_-]+$",
                )
                api_version_header_name: str = Field(
                    "X-API-Version",
                    description="Header HTTP opcional que complementa a versao quando o path nao a informa.",
                    min_length=1,
                    max_length=64,
                )
                correlation_id_header_name: str = Field(
                    "X-Correlation-Id",
                    description="Header HTTP usado para propagar o correlation id da requisicao.",
                    min_length=1,
                    max_length=64,
                )
                docs_url: str | None = Field(
                    "/docs",
                    description="Path publico da documentacao Swagger UI ou `None` para desativar.",
                    min_length=1,
                    max_length=128,
                )
                redoc_url: str | None = Field(
                    "/redoc",
                    description="Path publico da documentacao ReDoc ou `None` para desativar.",
                    min_length=1,
                    max_length=128,
                )
                openapi_url: str | None = Field(
                    "/openapi.json",
                    description="Path publico do schema OpenAPI ou `None` para desativar.",
                    min_length=1,
                    max_length=128,
                )

                def resolve_api_router_prefix(self) -> str:
                    """Monta o prefixo versionado usado no registro dos routers internos."""

                    base = self.api_route_base_prefix.strip("/")
                    version = self.default_api_version.strip("/")
                    return f"/{base}/{version}"
            ''',
        ),
        FileTemplate(
            "src/configs/values_domains/server.py",
            '''
            """Define valores operacionais do servidor Uvicorn."""

            from pydantic import BaseModel, ConfigDict, Field, field_validator


            class ServerValues(BaseModel):
                """Define configuracoes de startup do processo HTTP."""

                model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

                host: str = Field(
                    "0.0.0.0",
                    description="Interface em que o servidor HTTP deve escutar.",
                    min_length=7,
                    max_length=45,
                )
                port: int = Field(
                    8000,
                    description="Porta HTTP usada pelo servidor.",
                    ge=1,
                    le=65535,
                )
                reload: bool = Field(
                    False,
                    description="Indica se o servidor deve reiniciar em alteracoes locais.",
                )
                workers: int = Field(
                    1,
                    description="Quantidade de processos worker do Uvicorn.",
                    ge=1,
                    le=64,
                )
                loop: str = Field(
                    "auto",
                    description="Implementacao de event loop usada pelo Uvicorn.",
                    min_length=4,
                    max_length=7,
                    pattern="^(auto|asyncio|uvloop)$",
                )
                log_level: str = Field(
                    "info",
                    description="Nivel de log usado pelo Uvicorn.",
                    min_length=4,
                    max_length=8,
                    pattern="^(debug|info|warning|error|critical)$",
                )
                proxy_headers: bool = Field(
                    True,
                    description="Indica se headers de proxy devem ser considerados pelo Uvicorn.",
                )
                forwarded_allow_ips: str = Field(
                    "*",
                    description="Lista de IPs autorizados para headers encaminhados por proxy.",
                    min_length=1,
                    max_length=512,
                )
                timeout_keep_alive_seconds: int = Field(
                    5,
                    description="Tempo maximo em segundos para manter conexoes HTTP ociosas.",
                    ge=1,
                    le=300,
                )
                limit_concurrency: int = Field(
                    0,
                    description="Limite de requisicoes concorrentes; `0` desativa o limite.",
                    ge=0,
                    le=100_000,
                )

                @field_validator("log_level", mode="before")
                @classmethod
                def normalize_log_level(cls, value: str) -> str:
                    """Normaliza o nivel de log do Uvicorn para o formato aceito."""

                    if isinstance(value, str):
                        return value.lower()
                    return value
            ''',
        ),
        FileTemplate(
            "src/configs/values_domains/cors.py",
            '''
            """Define valores de CORS da aplicacao."""

            from pydantic import BaseModel, ConfigDict, Field, model_validator


            class CorsValues(BaseModel):
                """Define a politica de CORS aplicada pela aplicacao."""

                model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

                enabled: bool = Field(
                    False,
                    description="Indica se o middleware de CORS deve ser registrado.",
                )
                allow_origins: list[str] = Field(
                    default_factory=lambda: [
                        "http://localhost:3000",
                        "http://127.0.0.1:3000",
                        "http://localhost:5173",
                        "http://127.0.0.1:5173",
                    ],
                    description="Origens explicitamente autorizadas a consumir a API.",
                    min_length=0,
                    max_length=50,
                )
                allow_credentials: bool = Field(
                    True,
                    description="Indica se cookies e credenciais podem ser enviados em requisicoes cross-origin.",
                )
                allow_methods: list[str] = Field(
                    default_factory=lambda: [
                        "GET",
                        "POST",
                        "PUT",
                        "PATCH",
                        "DELETE",
                        "OPTIONS",
                        "HEAD",
                    ],
                    description="Metodos HTTP liberados em requisicoes cross-origin.",
                    min_length=1,
                    max_length=20,
                )
                allow_headers: list[str] = Field(
                    default_factory=lambda: [
                        "Authorization",
                        "Content-Type",
                        "Accept",
                        "X-Correlation-Id",
                        "X-API-Version",
                    ],
                    description="Headers de request liberados em preflight.",
                    min_length=1,
                    max_length=50,
                )
                expose_headers: list[str] = Field(
                    default_factory=lambda: [
                        "X-Correlation-Id",
                        "X-API-Version",
                    ],
                    description="Headers de response expostos ao browser.",
                    min_length=0,
                    max_length=50,
                )
                max_age: int = Field(
                    600,
                    description="Tempo em segundos para cache de preflight no browser.",
                    ge=0,
                    le=86_400,
                )

                @model_validator(mode="after")
                def validate_credentials_with_wildcard_origin(self) -> "CorsValues":
                    """Impede `*` em origens quando credenciais estao habilitadas."""

                    if self.allow_credentials and "*" in self.allow_origins:
                        raise ValueError(
                            "CORS nao permite allow_origins='*' com allow_credentials=true."
                        )
                    return self
            ''',
        ),
        FileTemplate(
            "src/configs/values_domains/time.py",
            '''
            """Define valores de tempo e timezone da aplicacao."""

            from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

            from pydantic import BaseModel, ConfigDict, Field, field_validator


            class TimeValues(BaseModel):
                """Define o timezone usado por respostas e tarefas da aplicacao."""

                model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

                timezone: str = Field(
                    "America/Sao_Paulo",
                    description="Timezone IANA usado para gerar datetimes publicos da aplicacao.",
                    min_length=1,
                    max_length=64,
                    examples=["America/Sao_Paulo"],
                )

                @field_validator("timezone")
                @classmethod
                def validate_timezone(cls, value: str) -> str:
                    """Valida se o timezone existe na base IANA local."""

                    try:
                        ZoneInfo(value)
                    except ZoneInfoNotFoundError as exc:
                        raise ValueError(f"Timezone invalido: {value}") from exc

                    return value
            ''',
        ),
        FileTemplate(
            "src/configs/values_domains/httpx_client.py",
            '''
            """Define valores globais para clients HTTPX."""

            from pydantic import BaseModel, ConfigDict, Field


            class HttpxClientValues(BaseModel):
                """Define limites e timeouts do client HTTP assincrono."""

                model_config = ConfigDict(extra="forbid")

                timeout_seconds: float = Field(
                    30.0,
                    description="Timeout maximo total em segundos para chamadas HTTP externas.",
                    gt=0.0,
                    le=300.0,
                )
                connect_timeout_seconds: float = Field(
                    10.0,
                    description="Timeout maximo em segundos para abertura de conexao HTTP.",
                    gt=0.0,
                    le=120.0,
                )
                max_connections: int = Field(
                    100,
                    description="Quantidade maxima de conexoes HTTP simultaneas.",
                    ge=1,
                    le=10_000,
                )
                max_keepalive_connections: int = Field(
                    20,
                    description="Quantidade maxima de conexoes HTTP mantidas em keep-alive.",
                    ge=0,
                    le=10_000,
                )
            ''',
        ),
        FileTemplate(
            "src/configs/values_domains/auth.py",
            '''
            """Define valores de autenticacao e autorizacao."""

            from pydantic import BaseModel, ConfigDict, Field, model_validator


            class AuthValues(BaseModel):
                """Define configuracoes de Azure AD e enriquecimento via Microsoft Graph."""

                model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

                enabled: bool = Field(
                    False,
                    description="Indica se autenticacao Azure AD esta habilitada.",
                )
                tenant_id: str | None = Field(
                    None,
                    description="Tenant ID esperado nos tokens Azure AD.",
                    min_length=1,
                    max_length=128,
                )
                audience: str | None = Field(
                    None,
                    description="Audience esperada no token, normalmente client ID ou App ID URI da API.",
                    min_length=1,
                    max_length=512,
                )
                issuer: str | None = Field(
                    None,
                    description="Issuer esperado. Quando ausente, e derivado do tenant v2.0.",
                    min_length=1,
                    max_length=1024,
                )
                metadata_url: str | None = Field(
                    None,
                    description="URL OIDC discovery. Quando ausente, e derivada do tenant v2.0.",
                    min_length=1,
                    max_length=2048,
                )
                jwks_url: str | None = Field(
                    None,
                    description="URL JWKS. Quando ausente, e obtida do OIDC discovery.",
                    min_length=1,
                    max_length=2048,
                )
                allowed_algorithms: list[str] = Field(
                    default_factory=lambda: ["RS256"],
                    description="Algoritmos JWT aceitos para validar assinatura.",
                    min_length=1,
                    max_length=10,
                )
                graph_enrichment_enabled: bool = Field(
                    False,
                    description="Indica se o UserContext deve ser enriquecido via Microsoft Graph.",
                )
                graph_client_id: str | None = Field(
                    None,
                    description="Client ID da service principal usada para Microsoft Graph.",
                    min_length=1,
                    max_length=128,
                )
                graph_client_secret: str | None = Field(
                    None,
                    description="Client secret da service principal usada para Microsoft Graph.",
                    min_length=1,
                    max_length=4096,
                )
                graph_scope: str = Field(
                    "https://graph.microsoft.com/.default",
                    description="Escopo OAuth client credentials usado para Microsoft Graph.",
                    min_length=1,
                    max_length=512,
                )
                graph_base_url: str = Field(
                    "https://graph.microsoft.com/v1.0",
                    description="Base URL do Microsoft Graph.",
                    min_length=1,
                    max_length=2048,
                )
                graph_user_select: list[str] = Field(
                    default_factory=lambda: [
                        "id",
                        "displayName",
                        "mail",
                        "userPrincipalName",
                        "department",
                        "jobTitle",
                        "officeLocation",
                        "mobilePhone",
                        "businessPhones",
                    ],
                    description="Campos do usuario buscados no Microsoft Graph.",
                    min_length=1,
                    max_length=50,
                )
                graph_include_manager: bool = Field(
                    True,
                    description="Indica se o enriquecimento deve buscar superior direto.",
                )
                graph_include_groups: bool = Field(
                    True,
                    description="Indica se o enriquecimento deve buscar grupos diretos do usuario.",
                )
                graph_include_photo: bool = Field(
                    True,
                    description="Indica se o enriquecimento deve verificar metadata da foto do usuario.",
                )
                graph_max_group_pages: int = Field(
                    5,
                    description="Quantidade maxima de paginas de grupos diretos lidas no Graph.",
                    ge=1,
                    le=50,
                )

                @model_validator(mode="after")
                def validate_enabled_auth(self) -> "AuthValues":
                    """Valida campos obrigatorios quando auth ou Graph estao habilitados."""

                    if self.enabled and (not self.tenant_id or not self.audience):
                        raise ValueError("AUTH__TENANT_ID e AUTH__AUDIENCE sao obrigatorios.")

                    if self.graph_enrichment_enabled:
                        missing_graph_credentials = (
                            not self.graph_client_id or not self.graph_client_secret
                        )
                        if not self.tenant_id or missing_graph_credentials:
                            raise ValueError(
                                "AUTH__TENANT_ID, AUTH__GRAPH_CLIENT_ID e "
                                "AUTH__GRAPH_CLIENT_SECRET sao obrigatorios para Graph.",
                            )

                    return self
            ''',
        ),
        FileTemplate(
            "src/configs/values_domains/logging.py",
            '''
            """Define valores de logging da aplicacao."""

            from pydantic import BaseModel, ConfigDict, Field, field_validator


            class LoggingValues(BaseModel):
                """Define configuracoes do logging estruturado."""

                model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

                level: str = Field(
                    "INFO",
                    description="Nivel minimo de log emitido pela aplicacao.",
                    min_length=4,
                    max_length=8,
                    pattern="^(DEBUG|INFO|WARNING|ERROR|CRITICAL)$",
                )
                json_enabled: bool = Field(
                    True,
                    description=(
                        "Indica se os logs devem ser emitidos em JSON estruturado. "
                        "Quando desativado, usa formato legivel no terminal mantendo campos estruturados."
                    ),
                )

                @field_validator("level", mode="before")
                @classmethod
                def normalize_level(cls, value: str) -> str:
                    """Normaliza o nivel de log da aplicacao para o formato do logging."""

                    if isinstance(value, str):
                        return value.upper()
                    return value
            ''',
        ),
        FileTemplate(
            "src/configs/values_domains/telemetry.py",
            '''
            """Define valores de instrumentacao OpenTelemetry."""

            from pydantic import BaseModel, ConfigDict, Field


            class TelemetryValues(BaseModel):
                """Define exportadores, sampling e instrumentacoes automaticas."""

                model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

                enabled: bool = Field(
                    True,
                    description="Indica se a instrumentacao OpenTelemetry deve ser configurada.",
                )
                service_name: str = Field(
                    "$project_name",
                    description="Nome do servico usado como atributo `service.name`.",
                    min_length=1,
                    max_length=128,
                )
                service_namespace: str = Field(
                    "$project_domain",
                    description="Namespace funcional usado para agrupar servicos relacionados.",
                    min_length=1,
                    max_length=128,
                )
                exporter: str = Field(
                    "console",
                    description="Exportador de traces usado pela aplicacao.",
                    min_length=4,
                    max_length=16,
                    pattern="^(none|console|otlp_http|dynatrace)$",
                )
                sample_rate: float = Field(
                    1.0,
                    description="Percentual de traces amostrados, entre 0.0 e 1.0.",
                    ge=0.0,
                    le=1.0,
                )
                excluded_urls: list[str] = Field(
                    default_factory=lambda: ["/api-internal/$api_version/health"],
                    description="Paths ou regexes separados por virgula que nao devem gerar spans FastAPI.",
                    min_length=0,
                    max_length=100,
                )
                instrument_fastapi: bool = Field(
                    True,
                    description="Indica se a aplicacao FastAPI deve ser instrumentada automaticamente.",
                )
                fastapi_exclude_internal_spans: bool = Field(
                    True,
                    description="Indica se spans internos ASGI de receive/send devem ser omitidos.",
                )
                instrument_httpx: bool = Field(
                    True,
                    description="Indica se clients HTTPX devem gerar spans automaticamente.",
                )
                httpx_instrumentation_mode: str = Field(
                    "managed_client",
                    description="Modo de instrumentacao HTTPX: desativado, global ou apenas client gerenciado.",
                    min_length=6,
                    max_length=14,
                    pattern="^(disabled|global|managed_client)$",
                )
                instrument_mongo: bool = Field(
                    True,
                    description="Indica se operacoes PyMongo/Mongo devem ser instrumentadas.",
                )
                instrument_sqlalchemy: bool = Field(
                    True,
                    description="Indica se engines SQLAlchemy devem ser instrumentadas.",
                )
                capture_request_headers: list[str] = Field(
                    default_factory=lambda: [
                        "x-request-id",
                        "x-correlation-id",
                        "x-api-version",
                    ],
                    description="Headers seguros de request capturados em spans HTTP.",
                    min_length=0,
                    max_length=100,
                )
                capture_response_headers: list[str] = Field(
                    default_factory=lambda: [
                        "x-request-id",
                        "x-correlation-id",
                        "x-api-version",
                    ],
                    description="Headers seguros de response capturados em spans HTTP.",
                    min_length=0,
                    max_length=100,
                )
                sanitize_fields: list[str] = Field(
                    default_factory=lambda: [
                        "authorization",
                        "cookie",
                        "set-cookie",
                        "password",
                        "token",
                        "api_key",
                        "access_token",
                        "refresh_token",
                    ],
                    description="Campos e headers que devem ser mascarados pela instrumentacao.",
                    min_length=0,
                    max_length=100,
                )
                otlp_traces_endpoint: str = Field(
                    "http://localhost:4318/v1/traces",
                    description="Endpoint OTLP HTTP/protobuf usado para exportar traces.",
                    min_length=1,
                    max_length=2048,
                )
                otlp_headers: str | None = Field(
                    None,
                    description="Headers OTLP no formato `chave=valor,chave2=valor2`, quando necessarios.",
                    min_length=1,
                    max_length=2048,
                )
                otlp_timeout_seconds: float = Field(
                    10.0,
                    description="Timeout maximo em segundos para exportacao OTLP.",
                    gt=0.0,
                    le=120.0,
                )
                dynatrace_endpoint: str | None = Field(
                    None,
                    description="Base URL OTLP da Dynatrace, sem segredo embutido.",
                    min_length=1,
                    max_length=2048,
                )
                dynatrace_api_token: str | None = Field(
                    None,
                    description="Token Dynatrace usado apenas no header Authorization.",
                    min_length=1,
                    max_length=4096,
                )
            ''',
        ),
        FileTemplate(
            "src/configs/values_domains/mongo.py",
            '''
            """Define valores de configuracao do MongoDB."""

            from pydantic import BaseModel, ConfigDict, Field


            class MongoValues(BaseModel):
                """Define configuracoes do provider MongoDB."""

                model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

                enabled: bool = Field(
                    False,
                    description="Indica se o provider MongoDB deve ser inicializado no lifespan.",
                )
                url: str = Field(
                    "mongodb://localhost:27017",
                    description="URL de conexao MongoDB sem credenciais reais no codigo.",
                    min_length=1,
                    max_length=2048,
                )
                database_name: str = Field(
                    "$project_name",
                    description="Nome do database MongoDB usado pela aplicacao.",
                    min_length=1,
                    max_length=128,
                )
                connect_timeout_ms: int = Field(
                    10_000,
                    description="Timeout maximo em milissegundos para abrir conexoes MongoDB.",
                    ge=100,
                    le=300_000,
                )
                server_selection_timeout_ms: int = Field(
                    10_000,
                    description="Timeout maximo em milissegundos para selecionar servidor MongoDB.",
                    ge=100,
                    le=300_000,
                )
                max_pool_size: int = Field(
                    100,
                    description="Quantidade maxima de conexoes MongoDB no pool.",
                    ge=1,
                    le=10_000,
                )
            ''',
        ),
        FileTemplate(
            "src/configs/values_domains/sql_database.py",
            '''
            """Define valores de configuracao do banco SQL."""

            from pydantic import BaseModel, ConfigDict, Field


            class SqlDatabaseValues(BaseModel):
                """Define configuracoes do provider SQLAlchemy."""

                model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

                enabled: bool = Field(
                    True,
                    description="Indica se o banco SQL deve ser inicializado no lifespan.",
                )
                url: str = Field(
                    "sqlite+aiosqlite:///:memory:",
                    description="URL SQLAlchemy do banco SQL, com SQLite em memoria por default.",
                    min_length=1,
                    max_length=2048,
                )
                echo: bool = Field(
                    False,
                    description="Indica se o SQLAlchemy deve emitir statements SQL em log.",
                )
            ''',
        ),
        FileTemplate(
            "src/configs/values_domains/object_storage.py",
            '''
            """Define valores de configuracao do object storage."""

            from typing import Literal

            from pydantic import BaseModel, ConfigDict, Field


            class ObjectStorageValues(BaseModel):
                """Define configuracoes dos providers Azure Blob e AWS S3."""

                model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

                enabled: bool = Field(
                    False,
                    description="Indica se object storage deve ser inicializado no lifespan.",
                )
                provider: Literal["azure_blob", "aws_s3"] = Field(
                    "azure_blob",
                    description="Provider de object storage usado pela aplicacao.",
                )
                container_name: str | None = Field(
                    None,
                    description="Container padrao usado pelo Azure Blob.",
                    min_length=1,
                    max_length=256,
                )
                bucket_name: str | None = Field(
                    None,
                    description="Bucket padrao usado pelo AWS S3.",
                    min_length=1,
                    max_length=256,
                )
                base_prefix: str | None = Field(
                    None,
                    description="Prefixo base aplicado aos objetos da aplicacao.",
                    min_length=1,
                    max_length=1024,
                )
                url_expires_seconds: int = Field(
                    3_600,
                    description="Duracao padrao de URLs assinadas, em segundos.",
                    ge=1,
                    le=604_800,
                )
                max_url_expires_seconds: int = Field(
                    86_400,
                    description="Duracao maxima permitida para URLs assinadas.",
                    ge=1,
                    le=604_800,
                )
                connect_timeout_seconds: int = Field(
                    10,
                    description="Timeout maximo para conectar ao provider.",
                    ge=1,
                    le=300,
                )
                read_timeout_seconds: int = Field(
                    60,
                    description="Timeout maximo para leitura no provider.",
                    ge=1,
                    le=3_600,
                )
                azure_connection_string: str | None = Field(
                    None,
                    description="Connection string Azure Blob vinda de variavel segura.",
                    min_length=1,
                    max_length=4096,
                )
                azure_account_url: str | None = Field(
                    None,
                    description="URL da conta Azure Blob.",
                    min_length=1,
                    max_length=2048,
                )
                azure_account_name: str | None = Field(
                    None,
                    description="Nome da conta Azure usado para gerar SAS URL.",
                    min_length=1,
                    max_length=128,
                )
                azure_account_key: str | None = Field(
                    None,
                    description="Chave da conta Azure usada para autenticar e gerar SAS URL.",
                    min_length=1,
                    max_length=2048,
                )
                aws_region_name: str = Field(
                    "us-east-1",
                    description="Regiao AWS usada pelo client S3.",
                    min_length=1,
                    max_length=64,
                )
                aws_access_key_id: str | None = Field(
                    None,
                    description="Access key AWS vinda de variavel segura.",
                    min_length=1,
                    max_length=256,
                )
                aws_secret_access_key: str | None = Field(
                    None,
                    description="Secret key AWS vinda de variavel segura.",
                    min_length=1,
                    max_length=512,
                )
                aws_session_token: str | None = Field(
                    None,
                    description="Token de sessao AWS opcional.",
                    min_length=1,
                    max_length=4096,
                )
                aws_endpoint_url: str | None = Field(
                    None,
                    description="Endpoint S3 customizado, util para LocalStack ou MinIO.",
                    min_length=1,
                    max_length=2048,
                )
            ''',
        ),
        FileTemplate(
            "src/middlewares/__init__.py",
            '"""Middlewares HTTP globais da aplicacao."""\n',
        ),
        FileTemplate(
            "src/middlewares/correlation_id.py",
            '''
            """Middleware para propagar correlation id em requests, logs e traces."""

            from __future__ import annotations

            from collections.abc import Awaitable, Callable
            from uuid import uuid4

            from starlette.middleware.base import BaseHTTPMiddleware
            from starlette.requests import Request
            from starlette.responses import Response

            from src.observability.correlation import set_correlation_id


            class CorrelationIdMiddleware(BaseHTTPMiddleware):
                """Propaga correlation id entre request, contexto local e response.

                Parameters
                ----------
                app : object
                    Aplicacao ASGI decorada pelo middleware.
                header_name : str
                    Nome do header HTTP usado para entrada e saida do correlation id.

                Notes
                -----
                O identificador fica em `request.state.correlation_id`, no contexto
                local assíncrono e no header de resposta.
                """

                def __init__(self, app: object, header_name: str = "X-Correlation-Id") -> None:
                    super().__init__(app)
                    self._header_name = header_name

                async def dispatch(
                    self,
                    request: Request,
                    call_next: Callable[[Request], Awaitable[Response]],
                ) -> Response:
                    """Adiciona correlation id ao ciclo da requisicao.

                    Parameters
                    ----------
                    request : Request
                        Requisicao HTTP recebida pela aplicacao.
                    call_next : Callable[[Request], Awaitable[Response]]
                        Proximo handler da cadeia ASGI.

                    Returns
                    -------
                    Response
                        Resposta HTTP com header de correlation id preenchido.
                    """

                    correlation_id = request.headers.get(self._header_name) or str(uuid4())
                    request.state.correlation_id = correlation_id
                    token = set_correlation_id(correlation_id=correlation_id)
                    try:
                        response = await call_next(request)
                    finally:
                        set_correlation_id(correlation_id=None, token=token)

                    response.headers[self._header_name] = correlation_id
                    return response
            ''',
        ),
        FileTemplate(
            "src/middlewares/api_version.py",
            '''
            """Middleware para identificar e propagar a versao da API."""

            from __future__ import annotations

            import re
            from collections.abc import Awaitable, Callable

            from starlette.middleware.base import BaseHTTPMiddleware
            from starlette.requests import Request
            from starlette.responses import Response

            _API_VERSION_PATTERN = re.compile(r"^v[0-9]+$")


            class ApiVersionMiddleware(BaseHTTPMiddleware):
                """Identifica a versao da API para cada requisicao.

                Parameters
                ----------
                app : object
                    Aplicacao ASGI decorada pelo middleware.
                default_api_version : str
                    Versao usada quando path e header nao informam uma versao valida.
                api_route_base_prefix : str
                    Prefixo base das rotas internas usado para localizar `vN` no path.
                header_name : str
                    Nome do header HTTP usado como complemento e para eco na resposta.

                Notes
                -----
                A resolucao prioriza o path (`/api-internal/vN/...`), usa o header apenas
                quando o path nao informa versao e devolve o valor identificado na resposta.
                """

                def __init__(
                    self,
                    app: object,
                    default_api_version: str,
                    api_route_base_prefix: str = "/api-internal",
                    header_name: str = "X-API-Version",
                ) -> None:
                    super().__init__(app)
                    self._default_api_version = default_api_version
                    self._api_route_base_prefix = api_route_base_prefix.strip("/").lower()
                    self._header_name = header_name

                async def dispatch(
                    self,
                    request: Request,
                    call_next: Callable[[Request], Awaitable[Response]],
                ) -> Response:
                    """Adiciona a versao identificada ao ciclo da requisicao.

                    Parameters
                    ----------
                    request : Request
                        Requisicao HTTP recebida pela aplicacao.
                    call_next : Callable[[Request], Awaitable[Response]]
                        Proximo handler da cadeia ASGI.

                    Returns
                    -------
                    Response
                        Resposta HTTP com header de versao preenchido.
                    """

                    api_version = self._resolve_api_version(request=request)
                    request.state.api_version = api_version

                    response = await call_next(request)
                    response.headers[self._header_name] = api_version
                    return response

                def _resolve_api_version(self, request: Request) -> str:
                    """Resolve a versao por path, header complementar ou fallback configurado."""

                    path_version = self._extract_path_version(path=request.url.path)
                    if path_version is not None:
                        return path_version

                    header_version = request.headers.get(self._header_name)
                    if header_version:
                        normalized_header_version = header_version.strip().lower()
                        if _API_VERSION_PATTERN.fullmatch(normalized_header_version):
                            return normalized_header_version

                    return self._default_api_version

                def _extract_path_version(self, path: str) -> str | None:
                    """Extrai `vN` do path apos o prefixo base ou no primeiro segmento."""

                    segments = [
                        segment.lower() for segment in path.strip("/").split("/") if segment
                    ]
                    if not segments:
                        return None

                    if self._api_route_base_prefix:
                        base_segments = [
                            segment for segment in self._api_route_base_prefix.split("/") if segment
                        ]
                        if (
                            len(segments) > len(base_segments)
                            and segments[: len(base_segments)] == base_segments
                        ):
                            candidate = segments[len(base_segments)]
                            if _API_VERSION_PATTERN.fullmatch(candidate):
                                return candidate
                        return None

                    first_segment = segments[0]
                    if _API_VERSION_PATTERN.fullmatch(first_segment):
                        return first_segment

                    return None
            ''',
        ),
        FileTemplate(
            "src/models/__init__.py",
            '"""Modelos publicos e internos da aplicacao."""\n',
        ),
        FileTemplate(
            "src/models/auth/__init__.py",
            '"""Modelos internos de autenticacao e autorizacao."""\n',
        ),
        FileTemplate(
            "src/models/auth/user.py",
            '''
            """Define contratos internos do usuario autenticado."""

            from pydantic import BaseModel, ConfigDict, Field


            class UserGroup(BaseModel):
                """Representa um grupo do Microsoft Entra usado para autorizacao."""

                model_config = ConfigDict(extra="forbid", frozen=True, str_strip_whitespace=True)

                id: str = Field(
                    ...,
                    description="Identificador do grupo no Microsoft Entra ID.",
                    min_length=1,
                    max_length=128,
                )
                display_name: str = Field(
                    ...,
                    description="Nome de exibicao do grupo no Microsoft Entra ID.",
                    min_length=1,
                    max_length=256,
                )


            class UserManager(BaseModel):
                """Representa superior direto do usuario no Microsoft Graph."""

                model_config = ConfigDict(extra="forbid", frozen=True, str_strip_whitespace=True)

                id: str = Field(
                    ...,
                    description="Identificador do superior direto no Microsoft Graph.",
                    min_length=1,
                    max_length=128,
                )
                display_name: str | None = Field(
                    None,
                    description="Nome de exibicao do superior direto.",
                    min_length=1,
                    max_length=256,
                )
                mail: str | None = Field(
                    None,
                    description="Email corporativo do superior direto.",
                    min_length=3,
                    max_length=320,
                )


            class UserContext(BaseModel):
                """Representa o usuario autenticado propagado entre camadas."""

                model_config = ConfigDict(extra="forbid", frozen=True, str_strip_whitespace=True)

                user_id: str = Field(
                    ...,
                    description="Identificador interno derivado de tenant e oid.",
                    min_length=3,
                    max_length=260,
                )
                oid: str = Field(
                    ...,
                    description="Object ID do usuario no Microsoft Entra ID.",
                    min_length=1,
                    max_length=128,
                )
                tenant_id: str = Field(
                    ...,
                    description="Tenant ID que emitiu o token.",
                    min_length=1,
                    max_length=128,
                )
                scopes: frozenset[str] = Field(
                    default_factory=frozenset,
                    description="Scopes recebidos na claim `scp`.",
                )
                roles: frozenset[str] = Field(
                    default_factory=frozenset,
                    description="Roles recebidas na claim `roles`.",
                )
                group_ids: frozenset[str] = Field(
                    default_factory=frozenset,
                    description="IDs de grupos conhecidos do usuario.",
                )
                group_names: frozenset[str] = Field(
                    default_factory=frozenset,
                    description="Display names de grupos conhecidos do usuario.",
                )
                groups_overage: bool = Field(
                    False,
                    description="Indica se o token sinalizou overage de grupos.",
                )
                display_name: str | None = Field(
                    None,
                    description="Nome de exibicao enriquecido.",
                    min_length=1,
                    max_length=256,
                )
                mail: str | None = Field(
                    None,
                    description="Email corporativo enriquecido.",
                    min_length=3,
                    max_length=320,
                )
                user_principal_name: str | None = Field(
                    None,
                    description="User principal name retornado pelo Microsoft Graph.",
                    min_length=1,
                    max_length=320,
                )
                department: str | None = Field(
                    None,
                    description="Departamento do usuario.",
                    min_length=1,
                    max_length=256,
                )
                job_title: str | None = Field(
                    None,
                    description="Cargo do usuario.",
                    min_length=1,
                    max_length=256,
                )
                office_location: str | None = Field(
                    None,
                    description="Localizacao ou escritorio do usuario.",
                    min_length=1,
                    max_length=256,
                )
                mobile_phone: str | None = Field(
                    None,
                    description="Telefone movel corporativo do usuario.",
                    min_length=1,
                    max_length=64,
                )
                business_phones: tuple[str, ...] = Field(
                    default_factory=tuple,
                    description="Telefones corporativos retornados pelo Microsoft Graph.",
                    max_length=20,
                )
                manager: UserManager | None = Field(
                    None,
                    description="Superior direto enriquecido via Microsoft Graph.",
                )
                photo_available: bool = Field(
                    False,
                    description="Indica se o Microsoft Graph possui foto para o usuario.",
                )
                enrichment_enabled: bool = Field(
                    False,
                    description="Indica se enriquecimento estava habilitado.",
                )
                enrichment_succeeded: bool = Field(
                    False,
                    description="Indica se enriquecimento executou com sucesso.",
                )
                enrichment_error_type: str | None = Field(
                    None,
                    description="Tipo seguro da falha de enriquecimento.",
                    min_length=1,
                    max_length=128,
                )
                correlation_id: str | None = Field(
                    None,
                    description="Correlation id da requisicao.",
                    min_length=1,
                    max_length=128,
                )
            ''',
        ),
        FileTemplate(
            "src/models/errors/__init__.py",
            '"""Modelos do contrato publico de erro da API."""\n',
        ),
        FileTemplate(
            "src/models/errors/error_response.py",
            '''
            """Define o envelope padrao de erros HTTP retornado pela API."""

            from pydantic import BaseModel, ConfigDict, Field


            class ErrorResponseItem(BaseModel):
                """Representa um erro publico retornado pela API."""

                model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

                code: int = Field(
                    ...,
                    description="Codigo HTTP/status numerico retornado pela resposta.",
                    ge=100,
                    le=599,
                    examples=[404],
                )
                title: str = Field(
                    ...,
                    description="Identificador estavel e legivel por maquina que classifica o erro.",
                    min_length=1,
                    max_length=80,
                    pattern="^[A-Z][A-Z0-9_]*$",
                    examples=["RESOURCE_NOT_FOUND"],
                )
                message: str = Field(
                    ...,
                    description="Mensagem segura que explica a falha sem expor detalhes internos.",
                    min_length=1,
                    max_length=500,
                    examples=["O recurso solicitado nao foi encontrado."],
                )


            class ErrorResponse(BaseModel):
                """Envelope padrao para respostas de erro da API."""

                model_config = ConfigDict(extra="forbid")

                errors: list[ErrorResponseItem] = Field(
                    ...,
                    description="Lista de erros retornados pela operacao.",
                    min_length=1,
                )
            ''',
        ),
        FileTemplate(
            "src/models/health/__init__.py",
            '"""Modelos do endpoint de health check."""\n',
        ),
        FileTemplate(
            "src/models/health/response/__init__.py",
            '"""Contratos de resposta do health check."""\n',
        ),
        FileTemplate(
            "src/models/utils/__init__.py",
            '"""Modelos utilitarios compartilhados por contratos HTTP."""\n',
        ),
        FileTemplate(
            "src/models/utils/meta.py",
            '''
            """Define metadados reutilizaveis para respostas HTTP."""

            from pydantic import BaseModel, ConfigDict, Field


            class ResponseMeta(BaseModel):
                """Representa metadados de paginacao no padrao Open Finance."""

                model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

                total_records: int | None = Field(
                    None,
                    description="Quantidade total de registros disponiveis; ausente quando a resposta nao e paginada.",
                    ge=0,
                    le=1_000_000,
                    examples=[150],
                )
                total_pages: int | None = Field(
                    None,
                    description="Quantidade total de paginas disponiveis; ausente quando a resposta nao e paginada.",
                    ge=0,
                    le=100_000,
                    examples=[6],
                )
                page: int | None = Field(
                    None,
                    description="Pagina atual solicitada; ausente quando a resposta nao e paginada.",
                    ge=1,
                    le=100_000,
                    examples=[1],
                )
                page_size: int | None = Field(
                    None,
                    description="Quantidade maxima de itens por pagina; ausente quando a resposta nao e paginada.",
                    ge=1,
                    le=200,
                    examples=[25],
                )
            ''',
        ),
        FileTemplate(
            "src/models/utils/links.py",
            '''
            """Define links reutilizaveis para respostas HTTP."""

            from pydantic import BaseModel, ConfigDict, Field


            class ResponseLinks(BaseModel):
                """Representa links publicos associados a uma resposta HTTP."""

                model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

                self: str = Field(
                    ...,
                    description="URL do recurso ou endpoint que produziu a resposta.",
                    min_length=1,
                    max_length=2048,
                    examples=["http://localhost:8000/api-internal/$api_version/health"],
                )
                first: str | None = Field(
                    None,
                    description="URL da primeira pagina; ausente quando a resposta nao e paginada.",
                    max_length=2048,
                    examples=["http://localhost:8000/users?page=1&page_size=25"],
                )
                prev: str | None = Field(
                    None,
                    description="URL da pagina anterior; ausente quando nao existe pagina anterior.",
                    max_length=2048,
                    examples=["http://localhost:8000/users?page=1&page_size=25"],
                )
                next: str | None = Field(
                    None,
                    description="URL da proxima pagina; ausente quando nao existe proxima pagina.",
                    max_length=2048,
                    examples=["http://localhost:8000/users?page=3&page_size=25"],
                )
                last: str | None = Field(
                    None,
                    description="URL da ultima pagina; ausente quando a resposta nao e paginada.",
                    max_length=2048,
                    examples=["http://localhost:8000/users?page=6&page_size=25"],
                )
            ''',
        ),
        FileTemplate(
            "src/models/utils/response_context.py",
            '''
            """Monta metadados e links compartilhados por respostas HTTP GET."""

            from dataclasses import dataclass
            from math import ceil

            from fastapi import Request

            from src.models.utils.links import ResponseLinks
            from src.models.utils.meta import ResponseMeta


            @dataclass(frozen=True)
            class ResponseContext:
                """Agrupa metadados e links calculados para uma resposta HTTP GET."""

                meta: ResponseMeta
                links: ResponseLinks


            def _resolve_total_pages(
                total_records: int | None, page_size: int | None
            ) -> int | None:
                """Calcula total de paginas quando dados de paginacao estao disponiveis."""

                if total_records is None or page_size is None:
                    return None

                if total_records == 0:
                    return 0

                return ceil(total_records / page_size)


            def _build_page_url(request: Request, *, page: int, page_size: int) -> str:
                """Monta URL absoluta para uma pagina especifica."""

                return str(request.url.include_query_params(page=page, page_size=page_size))


            async def build_response_context(
                *,
                request: Request,
                total_records: int | None = None,
                total_pages: int | None = None,
                page: int | None = None,
                page_size: int | None = None,
            ) -> ResponseContext:
                """Monta metadados e links dinamicos para uma resposta HTTP GET.

                Parameters
                ----------
                request : Request
                    Requisicao HTTP usada para obter URL e links navegacionais.
                total_records : int | None
                    Quantidade total de registros quando a resposta for paginada.
                total_pages : int | None
                    Quantidade total de paginas quando ja calculada pelo service.
                page : int | None
                    Pagina atual quando a resposta for paginada.
                page_size : int | None
                    Tamanho da pagina quando a resposta for paginada.

                Returns
                -------
                ResponseContext
                    Contexto contendo `meta` e `links` prontos para o envelope de resposta.
                """

                resolved_total_pages = total_pages
                if resolved_total_pages is None:
                    resolved_total_pages = _resolve_total_pages(
                        total_records=total_records,
                        page_size=page_size,
                    )

                first_url: str | None = None
                prev_url: str | None = None
                next_url: str | None = None
                last_url: str | None = None
                if page is not None and page_size is not None and resolved_total_pages is not None:
                    if resolved_total_pages > 0:
                        first_url = _build_page_url(request, page=1, page_size=page_size)
                        last_url = _build_page_url(
                            request,
                            page=resolved_total_pages,
                            page_size=page_size,
                        )
                    if page > 1:
                        prev_url = _build_page_url(request, page=page - 1, page_size=page_size)
                    if resolved_total_pages > 0 and page < resolved_total_pages:
                        next_url = _build_page_url(request, page=page + 1, page_size=page_size)

                return ResponseContext(
                    meta=ResponseMeta(
                        total_records=total_records,
                        total_pages=resolved_total_pages,
                        page=page,
                        page_size=page_size,
                    ),
                    links=ResponseLinks(
                        self=str(request.url),
                        first=first_url,
                        prev=prev_url,
                        next=next_url,
                        last=last_url,
                    ),
                )
            ''',
        ),
        FileTemplate(
            "src/models/health/response/health_response.py",
            '''
            """Define contratos de resposta do health check."""

            from pydantic import BaseModel, ConfigDict, Field


            class HealthResponse(BaseModel):
                """Representa dados publicos de saude da aplicacao.

                Notes
                -----
                Health check e um endpoint operacional isolado. Ele nao usa
                envelope Open Finance com `data`, `meta` nem `links`.
                """

                model_config = ConfigDict(
                    extra="forbid",
                    str_strip_whitespace=True,
                    json_schema_extra={"examples": [{"status": "ok"}]},
                )

                status: str = Field(
                    ...,
                    description="Estado operacional publico da aplicacao.",
                    min_length=2,
                    max_length=2,
                    pattern="^ok$",
                    examples=["ok"],
                )
            ''',
        ),
        FileTemplate(
            "src/observability/__init__.py",
            '"""Configuracoes de observabilidade da aplicacao."""\n',
        ),
        FileTemplate(
            "src/observability/correlation.py",
            '''
            """Mantem correlation id no contexto assincrono atual."""

            from __future__ import annotations

            from contextvars import ContextVar, Token

            _correlation_id: ContextVar[str | None] = ContextVar(
                "correlation_id",
                default=None,
            )


            def get_current_correlation_id() -> str | None:
                """Retorna o correlation id associado ao contexto atual.

                Returns
                -------
                str | None
                    Identificador da requisicao atual ou `None` fora de request.
                """

                return _correlation_id.get()


            def set_correlation_id(
                *,
                correlation_id: str | None,
                token: Token[str | None] | None = None,
            ) -> Token[str | None] | None:
                """Define ou restaura o correlation id do contexto atual.

                Parameters
                ----------
                correlation_id : str | None
                    Identificador a associar ao contexto quando `token` nao for informado.
                token : Token[str | None] | None
                    Token retornado por chamada anterior, usado para restaurar o contexto.

                Returns
                -------
                Token[str | None] | None
                    Token de restauracao quando um novo valor e definido.
                """

                if token is not None:
                    _correlation_id.reset(token)
                    return None

                return _correlation_id.set(correlation_id)
            ''',
        ),
        FileTemplate(
            "src/observability/logging/__init__.py",
            '"""Logging estruturado da aplicacao."""\n',
        ),
        FileTemplate(
            "src/observability/telemetry/__init__.py",
            '"""Instrumentacao OpenTelemetry da aplicacao."""\n',
        ),
        FileTemplate(
            "src/observability/telemetry/exporters.py",
            '''
            """Cria exportadores OpenTelemetry a partir de settings."""

            from __future__ import annotations

            from typing import Any

            from src.configs.settings import Settings


            def _parse_headers(raw_headers: str | None) -> dict[str, str] | None:
                """Converte headers textuais para o formato aceito pelo exporter OTLP."""

                if raw_headers is None or not raw_headers.strip():
                    return None

                headers: dict[str, str] = {}
                for item in raw_headers.replace(";", ",").split(","):
                    if not item.strip() or "=" not in item:
                        continue

                    key, value = item.split("=", maxsplit=1)
                    headers[key.strip()] = value.strip()

                return headers or None


            def _dynatrace_traces_endpoint(base_endpoint: str) -> str:
                """Normaliza a URL Dynatrace para o endpoint de traces OTLP HTTP."""

                normalized_endpoint = base_endpoint.rstrip("/")
                if normalized_endpoint.endswith("/v1/traces"):
                    return normalized_endpoint

                return f"{normalized_endpoint}/v1/traces"


            def create_span_processor(settings: Settings) -> Any | None:
                """Cria o processador de spans configurado.

                Parameters
                ----------
                settings : Settings
                    Configuracoes finais contendo exporter e credenciais.

                Returns
                -------
                Any | None
                    Processador de spans pronto para o `TracerProvider` ou `None`.
                """

                exporter_name = settings.telemetry.exporter
                if exporter_name == "none":
                    return None

                from opentelemetry.sdk.trace.export import (
                    BatchSpanProcessor,
                    ConsoleSpanExporter,
                )

                if exporter_name == "console":
                    return BatchSpanProcessor(ConsoleSpanExporter())

                from opentelemetry.exporter.otlp.proto.http.trace_exporter import (
                    OTLPSpanExporter,
                )

                if exporter_name == "otlp_http":
                    exporter = OTLPSpanExporter(
                        endpoint=settings.telemetry.otlp_traces_endpoint,
                        headers=_parse_headers(settings.telemetry.otlp_headers),
                        timeout=settings.telemetry.otlp_timeout_seconds,
                    )
                    return BatchSpanProcessor(exporter)

                if exporter_name == "dynatrace":
                    if not settings.telemetry.dynatrace_endpoint:
                        raise ValueError(
                            "Configure TELEMETRY__DYNATRACE_ENDPOINT para usar Dynatrace."
                        )
                    if not settings.telemetry.dynatrace_api_token:
                        raise ValueError(
                            "Configure TELEMETRY__DYNATRACE_API_TOKEN para usar Dynatrace."
                        )

                    exporter = OTLPSpanExporter(
                        endpoint=_dynatrace_traces_endpoint(
                            settings.telemetry.dynatrace_endpoint,
                        ),
                        headers={
                            "Authorization": (
                                f"Api-Token {settings.telemetry.dynatrace_api_token}"
                            ),
                        },
                        timeout=settings.telemetry.otlp_timeout_seconds,
                    )
                    return BatchSpanProcessor(exporter)

                raise ValueError(f"Exporter OpenTelemetry nao suportado: {exporter_name}")
            ''',
        ),
        FileTemplate(
            "src/observability/telemetry/instrumentations.py",
            '''
            """Registra instrumentacoes automaticas OpenTelemetry."""

            from __future__ import annotations

            import logging
            from typing import Any

            from src.configs.settings import Settings

            logger = logging.getLogger("app.telemetry")
            _httpx_global_instrumented = False
            _mongo_instrumented = False
            _instrumented_httpx_clients: set[int] = set()
            _instrumented_sql_engines: set[int] = set()


            def _excluded_urls(settings: Settings) -> str | None:
                """Retorna URLs excluidas no formato esperado pelos instrumentadores."""

                if not settings.telemetry.excluded_urls:
                    return None

                return ",".join(settings.telemetry.excluded_urls)


            def instrument_fastapi_application(
                app: Any,
                settings: Settings,
                tracer_provider: Any,
            ) -> None:
                """Instrumenta a aplicacao FastAPI quando habilitado."""

                if not settings.telemetry.enabled or not settings.telemetry.instrument_fastapi:
                    return

                try:
                    from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
                except ImportError:
                    logger.warning(
                        "Instrumentacao FastAPI indisponivel.",
                        extra={"event": "telemetry.fastapi.unavailable", "layer": "observability"},
                    )
                    return

                kwargs = {
                    "tracer_provider": tracer_provider,
                    "excluded_urls": _excluded_urls(settings=settings),
                    "http_capture_headers_server_request": (
                        settings.telemetry.capture_request_headers
                    ),
                    "http_capture_headers_server_response": (
                        settings.telemetry.capture_response_headers
                    ),
                    "http_capture_headers_sanitize_fields": settings.telemetry.sanitize_fields,
                }
                if settings.telemetry.fastapi_exclude_internal_spans:
                    kwargs["exclude_spans"] = ["receive", "send"]

                try:
                    FastAPIInstrumentor.instrument_app(app, **kwargs)
                except TypeError:
                    FastAPIInstrumentor.instrument_app(
                        app,
                        tracer_provider=tracer_provider,
                        excluded_urls=_excluded_urls(settings=settings),
                    )


            def instrument_httpx_global(settings: Settings, tracer_provider: Any) -> None:
                """Instrumenta todos os clients HTTPX quando o modo global estiver ativo."""

                global _httpx_global_instrumented

                if (
                    not settings.telemetry.enabled
                    or not settings.telemetry.instrument_httpx
                    or settings.telemetry.httpx_instrumentation_mode != "global"
                    or _httpx_global_instrumented
                ):
                    return

                try:
                    from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
                except ImportError:
                    logger.warning(
                        "Instrumentacao HTTPX indisponivel.",
                        extra={"event": "telemetry.httpx.unavailable", "layer": "observability"},
                    )
                    return

                try:
                    HTTPXClientInstrumentor().instrument(tracer_provider=tracer_provider)
                except TypeError:
                    HTTPXClientInstrumentor().instrument()
                _httpx_global_instrumented = True


            def instrument_httpx_client(client: Any, settings: Settings) -> None:
                """Instrumenta apenas o client HTTPX gerenciado pela aplicacao."""

                client_id = id(client)
                if (
                    not settings.telemetry.enabled
                    or not settings.telemetry.instrument_httpx
                    or settings.telemetry.httpx_instrumentation_mode != "managed_client"
                    or client_id in _instrumented_httpx_clients
                ):
                    return

                try:
                    from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
                except ImportError:
                    logger.warning(
                        "Instrumentacao HTTPX indisponivel.",
                        extra={"event": "telemetry.httpx.unavailable", "layer": "observability"},
                    )
                    return

                HTTPXClientInstrumentor.instrument_client(client)
                _instrumented_httpx_clients.add(client_id)


            def instrument_mongo_global(settings: Settings, tracer_provider: Any) -> None:
                """Instrumenta operacoes PyMongo/Mongo quando habilitado."""

                global _mongo_instrumented

                if (
                    not settings.telemetry.enabled
                    or not settings.telemetry.instrument_mongo
                    or _mongo_instrumented
                ):
                    return

                try:
                    from opentelemetry.instrumentation.pymongo import PymongoInstrumentor
                except ImportError:
                    logger.warning(
                        "Instrumentacao Mongo indisponivel.",
                        extra={"event": "telemetry.mongo.unavailable", "layer": "observability"},
                    )
                    return

                PymongoInstrumentor().instrument(tracer_provider=tracer_provider)
                _mongo_instrumented = True


            def instrument_sqlalchemy_engine(engine: Any, settings: Settings) -> None:
                """Instrumenta um engine SQLAlchemy especifico."""

                engine_id = id(engine)
                if (
                    not settings.telemetry.enabled
                    or not settings.telemetry.instrument_sqlalchemy
                    or engine_id in _instrumented_sql_engines
                ):
                    return

                try:
                    from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
                except ImportError:
                    logger.warning(
                        "Instrumentacao SQLAlchemy indisponivel.",
                        extra={"event": "telemetry.sql.unavailable", "layer": "observability"},
                    )
                    return

                SQLAlchemyInstrumentor().instrument(engine=engine)
                _instrumented_sql_engines.add(engine_id)
            ''',
        ),
        FileTemplate(
            "src/observability/telemetry/setup.py",
            '''
            """Configura OpenTelemetry para a aplicacao FastAPI."""

            from __future__ import annotations

            import logging
            from typing import Any

            from src.configs.settings import Settings
            from src.observability.telemetry.exporters import create_span_processor
            from src.observability.telemetry.instrumentations import (
                instrument_fastapi_application,
                instrument_httpx_global,
                instrument_mongo_global,
            )

            logger = logging.getLogger("app.telemetry")
            _telemetry_configured = False


            def _resource_attributes(settings: Settings) -> dict[str, Any]:
                """Monta atributos seguros do recurso OpenTelemetry."""

                return {
                    "service.name": settings.telemetry.service_name,
                    "service.namespace": settings.telemetry.service_namespace,
                    "service.version": settings.app.version,
                    "deployment.environment": settings.app.environment,
                    "app.domain": settings.app.domain,
                }


            def configure_telemetry(app: Any, settings: Settings) -> None:
                """Configura provider, exporter e instrumentacoes OpenTelemetry.

                Parameters
                ----------
                app : Any
                    Aplicacao FastAPI que sera instrumentada.
                settings : Settings
                    Configuracoes finais da aplicacao.
                """

                global _telemetry_configured

                if not settings.telemetry.enabled or _telemetry_configured:
                    return

                try:
                    from opentelemetry import trace
                    from opentelemetry.sdk.resources import Resource
                    from opentelemetry.sdk.trace import TracerProvider
                    from opentelemetry.sdk.trace.sampling import (
                        ParentBased,
                        TraceIdRatioBased,
                    )
                except ImportError:
                    logger.warning(
                        "OpenTelemetry indisponivel; instrumentacao nao configurada.",
                        extra={"event": "telemetry.unavailable", "layer": "observability"},
                    )
                    return

                resource = Resource.create(_resource_attributes(settings=settings))
                tracer_provider = TracerProvider(
                    resource=resource,
                    sampler=ParentBased(TraceIdRatioBased(settings.telemetry.sample_rate)),
                )

                try:
                    span_processor = create_span_processor(settings=settings)
                except ImportError:
                    logger.warning(
                        "Exporter OpenTelemetry indisponivel.",
                        extra={"event": "telemetry.exporter.unavailable", "layer": "observability"},
                    )
                    span_processor = None

                if span_processor is not None:
                    tracer_provider.add_span_processor(span_processor)

                trace.set_tracer_provider(tracer_provider)
                instrument_fastapi_application(
                    app=app,
                    settings=settings,
                    tracer_provider=tracer_provider,
                )
                instrument_httpx_global(settings=settings, tracer_provider=tracer_provider)
                instrument_mongo_global(settings=settings, tracer_provider=tracer_provider)
                _telemetry_configured = True
            ''',
        ),
        FileTemplate(
            "src/observability/telemetry/streaming.py",
            '''
            """Helpers para instrumentar SSE e streaming sem span por chunk."""

            from __future__ import annotations

            from collections.abc import AsyncIterator, Mapping
            from contextlib import asynccontextmanager
            from typing import Any
            from urllib.parse import urlparse


            def _get_tracer() -> Any | None:
                """Retorna o tracer ativo quando OpenTelemetry estiver disponivel."""

                try:
                    from opentelemetry import trace
                except ImportError:
                    return None

                return trace.get_tracer("app.httpx.streaming")


            def _safe_url_attributes(url: str) -> dict[str, str]:
                """Extrai atributos de URL sem expor query string."""

                parsed_url = urlparse(url)
                return {
                    "url.scheme": parsed_url.scheme,
                    "server.address": parsed_url.hostname or "",
                    "url.path": parsed_url.path or "/",
                }


            def _merge_headers(headers: Any | None) -> dict[str, str]:
                """Normaliza headers para permitir injecao de contexto distribuido."""

                if headers is None:
                    return {}

                if isinstance(headers, Mapping):
                    return {str(key): str(value) for key, value in headers.items()}

                return {str(key): str(value) for key, value in dict(headers).items()}


            @asynccontextmanager
            async def stream_request_with_telemetry(
                client: Any,
                method: str,
                url: str,
                **kwargs: Any,
            ) -> AsyncIterator[Any]:
                """Executa streaming HTTPX com um span unico de inicio e fim.

                Parameters
                ----------
                client : Any
                    Client HTTPX assincrono usado para abrir o stream.
                method : str
                    Metodo HTTP usado na requisicao.
                url : str
                    URL de destino. Query string nao e registrada em atributos.
                **kwargs : Any
                    Argumentos repassados para `client.stream`.

                Yields
                ------
                Any
                    Response HTTPX aberta para consumo incremental pelo chamador.

                Notes
                -----
                Esta funcao nao cria spans por evento SSE ou chunk. O span recebe
                apenas um evento de inicio e um evento de fim da conexao.
                """

                tracer = _get_tracer()
                if tracer is None:
                    async with client.stream(method=method, url=url, **kwargs) as response:
                        yield response
                    return

                from opentelemetry import propagate
                from opentelemetry.trace import Status, StatusCode

                headers = _merge_headers(kwargs.pop("headers", None))
                propagate.inject(headers)
                kwargs["headers"] = headers

                with tracer.start_as_current_span("httpx.stream") as span:
                    span.set_attribute("http.request.method", method.upper())
                    span.set_attribute("http.stream", True)
                    for key, value in _safe_url_attributes(url=url).items():
                        span.set_attribute(key, value)
                    span.add_event("httpx.stream.start")

                    try:
                        async with client.stream(method=method, url=url, **kwargs) as response:
                            span.set_attribute("http.response.status_code", response.status_code)
                            yield response
                    except Exception as exc:
                        span.record_exception(exc)
                        span.set_status(Status(StatusCode.ERROR))
                        raise
                    finally:
                        span.add_event("httpx.stream.end")
            ''',
        ),
        FileTemplate(
            "src/observability/logging/logging.py",
            '''
            """Configura logging estruturado da aplicacao."""

            from __future__ import annotations

            import json
            import logging
            from typing import Any

            from src.configs.settings import Settings
            from src.observability.correlation import get_current_correlation_id

            _INVALID_TRACE_ID = 0


            _STANDARD_LOG_RECORD_ATTRS = {
                "args",
                "asctime",
                "created",
                "exc_info",
                "exc_text",
                "filename",
                "funcName",
                "levelname",
                "levelno",
                "lineno",
                "module",
                "msecs",
                "message",
                "msg",
                "name",
                "pathname",
                "process",
                "processName",
                "relativeCreated",
                "stack_info",
                "thread",
                "threadName",
            }
            _SENSITIVE_LOG_KEYS = {
                "authorization",
                "password",
                "secret",
                "token",
                "api_key",
                "access_token",
                "refresh_token",
                "account_key",
                "access_key",
                "access_key_id",
                "connection_string",
                "otlp_headers",
            }
            _PRIORITY_FIELD_ORDER = (
                "event",
                "layer",
                "correlation_id",
                "trace_id",
                "span_id",
            )


            def _is_sensitive(key: str) -> bool:
                """Reconhece o nome sensível sozinho ou como sufixo, como `client_secret`."""

                name = key.lower()
                return any(
                    name == item or name.endswith(f"_{item}") for item in _SENSITIVE_LOG_KEYS
                )


            def _format_field_value(value: Any) -> str:
                """Representa um valor de campo de log de forma segura para leitura humana."""

                if isinstance(value, str):
                    if any(character in value for character in (" ", "=", "[", "]")):
                        return json.dumps(value, ensure_ascii=False)
                    return value
                return str(value)


            def _current_trace_fields() -> dict[str, str]:
                """Retorna trace id e span id do span OpenTelemetry ativo, quando disponiveis."""

                try:
                    from opentelemetry import trace
                except ImportError:
                    return {}

                span = trace.get_current_span()
                span_context = span.get_span_context()
                if not span_context.is_valid or span_context.trace_id == _INVALID_TRACE_ID:
                    return {}

                return {
                    "trace_id": trace.format_trace_id(span_context.trace_id),
                    "span_id": trace.format_span_id(span_context.span_id),
                }


            def _collect_extra_fields(record: logging.LogRecord) -> dict[str, Any]:
                """Extrai campos estruturados do registro, excluindo atributos padrao e sensiveis."""

                fields: dict[str, Any] = {
                    "event": getattr(record, "event", "application.log"),
                    "layer": getattr(record, "layer", "application"),
                }

                correlation_id = getattr(record, "correlation_id", None)
                if correlation_id is None:
                    correlation_id = get_current_correlation_id()
                if correlation_id:
                    fields["correlation_id"] = correlation_id

                fields.update(_current_trace_fields())

                for key, value in record.__dict__.items():
                    if key in _STANDARD_LOG_RECORD_ATTRS or key in fields:
                        continue
                    if _is_sensitive(key):
                        continue
                    fields[key] = value

                return fields


            def _ordered_field_items(fields: dict[str, Any]) -> list[tuple[str, Any]]:
                """Ordena campos com chaves de correlacao primeiro para leitura em terminal."""

                ordered: list[tuple[str, Any]] = []
                remaining = dict(fields)
                for key in _PRIORITY_FIELD_ORDER:
                    if key in remaining:
                        ordered.append((key, remaining.pop(key)))
                for key in sorted(remaining):
                    ordered.append((key, remaining[key]))
                return ordered


            class JsonLogFormatter(logging.Formatter):
                """Formata registros de log em JSON estruturado."""

                def format(self, record: logging.LogRecord) -> str:
                    """Serializa um registro de log em JSON seguro.

                    Parameters
                    ----------
                    record : logging.LogRecord
                        Registro emitido pela biblioteca `logging`.

                    Returns
                    -------
                    str
                        Linha JSON pronta para escrita no handler configurado.
                    """

                    payload: dict[str, Any] = {
                        "timestamp": self.formatTime(record, "%Y-%m-%dT%H:%M:%S%z"),
                        "level": record.levelname,
                        "logger": record.name,
                        "message": record.getMessage(),
                    }
                    payload.update(_collect_extra_fields(record))

                    if record.exc_info:
                        payload["exception"] = self.formatException(record.exc_info)

                    return json.dumps(payload, default=str, ensure_ascii=False)


            class ReadableLogFormatter(logging.Formatter):
                """Formata logs para leitura humana no terminal com campos estruturados."""

                def format(self, record: logging.LogRecord) -> str:
                    """Monta uma linha de log textual com contexto estruturado entre colchetes.

                    Parameters
                    ----------
                    record : logging.LogRecord
                        Registro emitido pela biblioteca `logging`.

                    Returns
                    -------
                    str
                        Linha pronta para escrita no handler configurado.
                    """

                    fields = _collect_extra_fields(record)
                    context = ""
                    if fields:
                        pairs = [
                            f"{key}={_format_field_value(value)}"
                            for key, value in _ordered_field_items(fields)
                        ]
                        context = f" [{' '.join(pairs)}]"

                    message = record.getMessage()
                    if record.exc_info:
                        message = f"{message}\\n{self.formatException(record.exc_info)}"

                    return (
                        f"{self.formatTime(record, self.datefmt)} "
                        f"{record.levelname} {record.name}{context} {message}"
                    )


            def configure_logging(settings: Settings) -> None:
                """Configura handlers e formato de logging da aplicacao.

                Parameters
                ----------
                settings : Settings
                    Configuracoes finais contendo nivel e formato de log.
                """

                root_logger = logging.getLogger()
                root_logger.handlers.clear()

                handler = logging.StreamHandler()
                if settings.logging.json_enabled:
                    handler.setFormatter(JsonLogFormatter())
                else:
                    handler.setFormatter(
                        ReadableLogFormatter(
                            datefmt="%Y-%m-%d %H:%M:%S",
                        ),
                    )

                root_logger.addHandler(handler)
                root_logger.setLevel(settings.logging.level)

                server_log_level = settings.server.log_level.upper()
                logging.getLogger("uvicorn.error").setLevel(server_log_level)
                logging.getLogger("uvicorn.access").setLevel(server_log_level)
            ''',
        ),
        FileTemplate(
            "src/repository/__init__.py",
            '"""Repositories da aplicacao."""\n',
        ),
        FileTemplate(
            "src/repository/microsoft_graph/__init__.py",
            '"""Repositories para Microsoft Graph."""\n',
        ),
        FileTemplate(
            "src/repository/microsoft_graph/entities.py",
            '''
            """Entidades internas retornadas pelo Microsoft Graph repository."""

            from pydantic import BaseModel, ConfigDict, Field


            class MicrosoftGraphGroupEntity(BaseModel):
                """Representa grupo direto do usuario no Microsoft Graph."""

                model_config = ConfigDict(extra="forbid", frozen=True, str_strip_whitespace=True)

                id: str = Field(
                    ...,
                    description="Identificador do grupo no Microsoft Graph.",
                    min_length=1,
                    max_length=128,
                )
                display_name: str = Field(
                    ...,
                    description="Nome de exibicao do grupo.",
                    min_length=1,
                    max_length=256,
                )


            class MicrosoftGraphManagerEntity(BaseModel):
                """Representa superior direto retornado pelo Microsoft Graph."""

                model_config = ConfigDict(extra="forbid", frozen=True, str_strip_whitespace=True)

                id: str = Field(
                    ...,
                    description="Identificador do superior direto no Microsoft Graph.",
                    min_length=1,
                    max_length=128,
                )
                display_name: str | None = Field(
                    None,
                    description="Nome de exibicao do superior direto.",
                    min_length=1,
                    max_length=256,
                )
                mail: str | None = Field(
                    None,
                    description="Email corporativo do superior direto.",
                    min_length=3,
                    max_length=320,
                )


            class MicrosoftGraphUserProfileEntity(BaseModel):
                """Representa propriedades de usuario retornadas pelo Microsoft Graph."""

                model_config = ConfigDict(extra="forbid", frozen=True, str_strip_whitespace=True)

                id: str = Field(..., description="Identificador do usuario no Microsoft Graph.")
                display_name: str | None = Field(None, description="Nome de exibicao do usuario.")
                mail: str | None = Field(None, description="Email corporativo do usuario.")
                user_principal_name: str | None = Field(None, description="User principal name.")
                department: str | None = Field(None, description="Departamento do usuario.")
                job_title: str | None = Field(None, description="Cargo do usuario.")
                office_location: str | None = Field(None, description="Escritorio do usuario.")
                mobile_phone: str | None = Field(None, description="Telefone movel do usuario.")
                business_phones: tuple[str, ...] = Field(
                    default_factory=tuple,
                    description="Telefones corporativos do usuario.",
                )
            ''',
        ),
        FileTemplate(
            "src/repository/microsoft_graph/client.py",
            '''
            """Repository tecnico para chamadas ao Microsoft Graph."""

            from __future__ import annotations

            import logging
            import time
            from typing import Any

            import httpx
            from opentelemetry import trace
            from opentelemetry.trace import Status, StatusCode

            from src.configs.azure_ad import resolve_graph_token_url
            from src.configs.settings import Settings
            from src.observability.correlation import get_current_correlation_id
            from src.repository.microsoft_graph.entities import (
                MicrosoftGraphGroupEntity,
                MicrosoftGraphManagerEntity,
                MicrosoftGraphUserProfileEntity,
            )

            logger = logging.getLogger("app.repository.microsoft_graph")
            tracer = trace.get_tracer("app.repository.microsoft_graph")
            _graph_access_token: str | None = None
            _graph_access_token_expires_at: float = 0.0


            class MicrosoftGraphRepository:
                """Executa chamadas tecnicas ao Microsoft Graph.

                Parameters
                ----------
                client : httpx.AsyncClient
                    Client HTTP assincrono configurado pela aplicacao.
                settings : Settings
                    Configuracoes finais da aplicacao.
                """

                def __init__(self, client: httpx.AsyncClient, settings: Settings) -> None:
                    self._client = client
                    self._settings = settings

                async def _get_access_token(self) -> str:
                    """Obtem access token app-only para Microsoft Graph."""

                    global _graph_access_token, _graph_access_token_expires_at

                    now = time.monotonic()
                    if _graph_access_token and now < _graph_access_token_expires_at:
                        return _graph_access_token

                    response = await self._client.post(
                        resolve_graph_token_url(settings=self._settings),
                        data={
                            "client_id": self._settings.auth.graph_client_id,
                            "client_secret": self._settings.auth.graph_client_secret,
                            "grant_type": "client_credentials",
                            "scope": self._settings.auth.graph_scope,
                        },
                    )
                    response.raise_for_status()
                    payload = response.json()
                    access_token = payload["access_token"]
                    expires_in = int(payload.get("expires_in", 300))
                    _graph_access_token = access_token
                    _graph_access_token_expires_at = now + max(60, expires_in - 60)
                    return access_token

                async def _authorization_headers(self) -> dict[str, str]:
                    """Monta headers seguros para chamadas ao Microsoft Graph."""

                    access_token = await self._get_access_token()
                    return {"Authorization": f"Bearer {access_token}"}

                async def get_user_profile(self, user_oid: str) -> MicrosoftGraphUserProfileEntity:
                    """Busca propriedades de perfil do usuario no Microsoft Graph."""

                    correlation_id = get_current_correlation_id()
                    with tracer.start_as_current_span(
                        "microsoft_graph.repository.get_user_profile"
                    ) as span:
                        span.set_attribute("app.layer", "repository")
                        span.set_attribute("app.provider", "microsoft_graph")
                        span.set_attribute("app.operation", "get_user_profile")
                        span.set_attribute("app.user_oid", user_oid)
                        if correlation_id is not None:
                            span.set_attribute("app.correlation_id", correlation_id)

                        try:
                            response = await self._client.get(
                                f"{self._settings.auth.graph_base_url}/users/{user_oid}",
                                headers=await self._authorization_headers(),
                                params={"$$select": ",".join(self._settings.auth.graph_user_select)},
                            )
                            response.raise_for_status()
                            payload = response.json()
                            return MicrosoftGraphUserProfileEntity(
                                id=payload["id"],
                                display_name=payload.get("displayName"),
                                mail=payload.get("mail"),
                                user_principal_name=payload.get("userPrincipalName"),
                                department=payload.get("department"),
                                job_title=payload.get("jobTitle"),
                                office_location=payload.get("officeLocation"),
                                mobile_phone=payload.get("mobilePhone"),
                                business_phones=tuple(payload.get("businessPhones") or ()),
                            )
                        except Exception as error:
                            span.record_exception(error)
                            span.set_status(Status(StatusCode.ERROR, type(error).__name__))
                            logger.error(
                                "Falha ao buscar perfil no Microsoft Graph.",
                                extra={
                                    "event": "microsoft_graph.user_profile_failed",
                                    "layer": "repository",
                                    "provider": "microsoft_graph",
                                    "operation": "get_user_profile",
                                    "error_type": type(error).__name__,
                                    "correlation_id": correlation_id,
                                },
                            )
                            raise

                async def get_user_manager(
                    self, user_oid: str
                ) -> MicrosoftGraphManagerEntity | None:
                    """Busca superior direto do usuario no Microsoft Graph."""

                    response = await self._client.get(
                        f"{self._settings.auth.graph_base_url}/users/{user_oid}/manager",
                        headers=await self._authorization_headers(),
                        params={"$$select": "id,displayName,mail,userPrincipalName"},
                    )
                    if response.status_code == httpx.codes.NOT_FOUND:
                        return None

                    response.raise_for_status()
                    payload: dict[str, Any] = response.json()
                    return MicrosoftGraphManagerEntity(
                        id=payload["id"],
                        display_name=payload.get("displayName"),
                        mail=payload.get("mail") or payload.get("userPrincipalName"),
                    )

                async def list_user_groups(
                    self, user_oid: str
                ) -> tuple[MicrosoftGraphGroupEntity, ...]:
                    """Lista grupos diretos do usuario por ID e display name."""

                    groups: list[MicrosoftGraphGroupEntity] = []
                    next_url: str | None = (
                        f"{self._settings.auth.graph_base_url}/users/{user_oid}/memberOf/"
                        "microsoft.graph.group"
                    )
                    params: dict[str, str] | None = {"$$select": "id,displayName"}
                    pages = 0
                    while next_url and pages < self._settings.auth.graph_max_group_pages:
                        response = await self._client.get(
                            next_url,
                            headers=await self._authorization_headers(),
                            params=params,
                        )
                        response.raise_for_status()
                        payload = response.json()
                        for item in payload.get("value", []):
                            group_id = item.get("id")
                            display_name = item.get("displayName")
                            if isinstance(group_id, str) and isinstance(display_name, str):
                                groups.append(
                                    MicrosoftGraphGroupEntity(
                                        id=group_id,
                                        display_name=display_name,
                                    )
                                )
                        next_url = payload.get("@odata.nextLink")
                        params = None
                        pages += 1

                    return tuple(groups)

                async def has_user_photo(self, user_oid: str) -> bool:
                    """Verifica se o usuario possui foto cadastrada no Microsoft Graph."""

                    response = await self._client.get(
                        f"{self._settings.auth.graph_base_url}/users/{user_oid}/photo",
                        headers=await self._authorization_headers(),
                    )
                    if response.status_code == httpx.codes.NOT_FOUND:
                        return False

                    response.raise_for_status()
                    return True
            ''',
        ),
        FileTemplate(
            "src/repository/object_storage/__init__.py",
            '"""Repositories para object storage."""\n',
        ),
        FileTemplate(
            "src/repository/object_storage/models.py",
            '''
            """Modelos internos usados pelos repositories de object storage."""

            from __future__ import annotations

            from dataclasses import dataclass
            from datetime import datetime
            from typing import Literal

            ObjectStorageAccessPermission = Literal["read", "write"]


            @dataclass(frozen=True, slots=True)
            class ObjectStorageMetadata:
                """Representa metadados tecnicos de um objeto armazenado."""

                key: str
                size: int
                content_type: str | None = None
                etag: str | None = None
                last_modified: datetime | None = None
                metadata: dict[str, str] | None = None


            @dataclass(frozen=True, slots=True)
            class ObjectStorageItem:
                """Representa um item listado em object storage."""

                key: str
                size: int
                etag: str | None = None
                last_modified: datetime | None = None
            ''',
        ),
        FileTemplate(
            "src/repository/object_storage/exceptions.py",
            '''
            """Excecoes tecnicas comuns para repositories de object storage."""


            class ObjectStorageError(RuntimeError):
                """Erro base para falhas tecnicas de object storage."""


            class ObjectStorageConfigurationError(ObjectStorageError):
                """Indica configuracao ausente ou invalida para object storage."""


            class ObjectStorageNotFoundError(ObjectStorageError):
                """Indica que o objeto solicitado nao foi encontrado."""


            class ObjectStoragePermissionError(ObjectStorageError):
                """Indica falha de permissao no provider de object storage."""


            class ObjectStorageConflictError(ObjectStorageError):
                """Indica conflito tecnico ao executar operacao de object storage."""


            class ObjectStorageTransientError(ObjectStorageError):
                """Indica falha transiente do provider de object storage."""
            ''',
        ),
        FileTemplate(
            "src/repository/object_storage/paths.py",
            '''
            """Normaliza chaves e prefixos para providers de object storage."""


            def resolve_object_key(key: str, base_prefix: str | None = None) -> str:
                """Resolve uma chave de objeto aplicando o prefixo base."""

                normalized_key = key.lstrip("/")
                if not normalized_key.strip("/"):
                    raise ValueError("A chave do objeto nao pode ser vazia.")

                normalized_base = (base_prefix or "").strip("/")
                if not normalized_base:
                    return normalized_key

                return f"{normalized_base}/{normalized_key}"


            def resolve_folder_prefix(prefix: str, base_prefix: str | None = None) -> str:
                """Resolve um prefixo de pasta virtual aplicando o prefixo base."""

                normalized_prefix = prefix.strip("/")
                normalized_base = (base_prefix or "").strip("/")
                parts = [part for part in (normalized_base, normalized_prefix) if part]
                resolved = "/".join(parts)
                if not resolved:
                    return ""

                return f"{resolved}/"


            def remove_base_prefix(key: str, base_prefix: str | None = None) -> str:
                """Remove o prefixo base de uma chave fisica retornada pelo provider."""

                normalized_base = (base_prefix or "").strip("/")
                if not normalized_base:
                    return key

                base = f"{normalized_base}/"
                if key.startswith(base):
                    return key[len(base) :]

                return key
            ''',
        ),
        FileTemplate(
            "src/repository/object_storage/interface.py",
            '''
            """Define contrato comum para repositories de object storage."""

            from __future__ import annotations

            from collections.abc import Mapping
            from typing import Protocol

            from src.repository.object_storage.models import (
                ObjectStorageAccessPermission,
                ObjectStorageItem,
                ObjectStorageMetadata,
            )


            class ObjectStorageRepository(Protocol):
                """Contrato tecnico assincrono para object storage."""

                async def upload_object(
                    self,
                    key: str,
                    content: bytes,
                    *,
                    content_type: str | None = None,
                    metadata: Mapping[str, str] | None = None,
                    overwrite: bool = True,
                ) -> ObjectStorageMetadata:
                    """Envia um objeto para o provider configurado.

                    Parameters
                    ----------
                    key : str
                        Chave tecnica do objeto.
                    content : bytes
                        Conteudo bruto a ser armazenado.
                    content_type : str | None
                        Tipo de conteudo opcional.
                    metadata : Mapping[str, str] | None
                        Metadados tecnicos opcionais.
                    overwrite : bool
                        Indica se um objeto existente pode ser sobrescrito.

                    Returns
                    -------
                    ObjectStorageMetadata
                        Metadados tecnicos do objeto enviado.
                    """

                async def download_object(self, key: str) -> bytes:
                    """Baixa o conteudo bruto de um objeto.

                    Parameters
                    ----------
                    key : str
                        Chave tecnica do objeto.

                    Returns
                    -------
                    bytes
                        Conteudo bruto armazenado.
                    """

                async def object_exists(self, key: str) -> bool:
                    """Indica se um objeto existe no provider.

                    Parameters
                    ----------
                    key : str
                        Chave tecnica do objeto.

                    Returns
                    -------
                    bool
                        `True` quando o objeto existir.
                    """

                async def get_object_metadata(self, key: str) -> ObjectStorageMetadata:
                    """Busca metadados tecnicos de um objeto.

                    Parameters
                    ----------
                    key : str
                        Chave tecnica do objeto.

                    Returns
                    -------
                    ObjectStorageMetadata
                        Metadados tecnicos do objeto.
                    """

                async def list_objects(
                    self,
                    prefix: str = "",
                    *,
                    limit: int | None = None,
                ) -> list[ObjectStorageItem]:
                    """Lista objetos por prefixo tecnico.

                    Parameters
                    ----------
                    prefix : str
                        Prefixo usado para filtrar objetos.
                    limit : int | None
                        Quantidade maxima de itens retornados.

                    Returns
                    -------
                    list[ObjectStorageItem]
                        Objetos encontrados.
                    """

                async def delete_object(self, key: str) -> None:
                    """Remove um objeto do provider.

                    Parameters
                    ----------
                    key : str
                        Chave tecnica do objeto.
                    """

                async def create_folder(self, prefix: str) -> None:
                    """Cria uma pasta virtual por meio de marcador de prefixo.

                    Parameters
                    ----------
                    prefix : str
                        Prefixo da pasta virtual.
                    """

                async def delete_folder(self, prefix: str) -> int:
                    """Remove objetos abaixo de uma pasta virtual.

                    Parameters
                    ----------
                    prefix : str
                        Prefixo da pasta virtual.

                    Returns
                    -------
                    int
                        Quantidade de objetos removidos.
                    """

                async def create_access_url(
                    self,
                    key: str,
                    *,
                    permission: ObjectStorageAccessPermission = "read",
                    expires_in_seconds: int | None = None,
                    content_type: str | None = None,
                ) -> str:
                    """Cria uma URL assinada para acesso temporario ao objeto.

                    Parameters
                    ----------
                    key : str
                        Chave tecnica do objeto.
                    permission : ObjectStorageAccessPermission
                        Permissao concedida pela URL.
                    expires_in_seconds : int | None
                        Duracao em segundos. Quando omitida, usa o default configurado.
                    content_type : str | None
                        Tipo de conteudo esperado para URLs de escrita.

                    Returns
                    -------
                    str
                        URL assinada pelo provider.
                    """
            ''',
        ),
        FileTemplate(
            "src/repository/object_storage/azure_blob.py",
            '''
            """Implementa object storage usando Azure Blob."""

            from __future__ import annotations

            import logging
            from collections.abc import Awaitable, Callable, Mapping
            from datetime import UTC, datetime, timedelta
            from functools import wraps
            from typing import Any, TypeVar, cast

            from azure.core.exceptions import (
                AzureError,
                ClientAuthenticationError,
                ResourceExistsError,
                ResourceNotFoundError,
                ServiceRequestError,
                ServiceResponseError,
            )
            from azure.storage.blob import BlobSasPermissions, ContentSettings, generate_blob_sas
            from opentelemetry import trace
            from opentelemetry.trace import Status, StatusCode

            from src.observability.correlation import get_current_correlation_id
            from src.repository.object_storage.exceptions import (
                ObjectStorageConfigurationError,
                ObjectStorageConflictError,
                ObjectStorageNotFoundError,
                ObjectStoragePermissionError,
                ObjectStorageTransientError,
            )
            from src.repository.object_storage.models import (
                ObjectStorageAccessPermission,
                ObjectStorageItem,
                ObjectStorageMetadata,
            )
            from src.repository.object_storage.paths import (
                remove_base_prefix,
                resolve_folder_prefix,
                resolve_object_key,
            )

            OperationFunc = TypeVar("OperationFunc", bound=Callable[..., Awaitable[Any]])
            logger = logging.getLogger("app.repository.object_storage.azure_blob")
            tracer = trace.get_tracer("app.repository.object_storage.azure_blob")


            def _traced_operation(operation: str) -> Callable[[OperationFunc], OperationFunc]:
                """Instrumenta uma operacao tecnica de object storage.

                Parameters
                ----------
                operation : str
                    Nome estavel da operacao executada pelo repository.

                Returns
                -------
                Callable[[OperationFunc], OperationFunc]
                    Decorator que adiciona span e log seguro de falha.
                """

                def decorator(func: OperationFunc) -> OperationFunc:
                    @wraps(func)
                    async def wrapper(*args: Any, **kwargs: Any) -> Any:
                        with tracer.start_as_current_span(
                            f"object_storage.repository.{operation}",
                        ) as span:
                            span.set_attribute("app.layer", "repository")
                            span.set_attribute("app.provider", "azure_blob")
                            span.set_attribute("app.operation", operation)
                            correlation_id = get_current_correlation_id()
                            if correlation_id is not None:
                                span.set_attribute("app.correlation_id", correlation_id)
                            try:
                                logger.info(
                                    "Operacao de object storage iniciada.",
                                    extra={
                                        "event": "object_storage.operation_started",
                                        "layer": "repository",
                                        "provider": "azure_blob",
                                        "operation": operation,
                                        "correlation_id": correlation_id,
                                    },
                                )
                                result = await func(*args, **kwargs)
                                span.set_attribute("app.result", "success")
                                logger.info(
                                    "Operacao de object storage concluida.",
                                    extra={
                                        "event": "object_storage.operation_succeeded",
                                        "layer": "repository",
                                        "provider": "azure_blob",
                                        "operation": operation,
                                        "correlation_id": correlation_id,
                                    },
                                )
                                return result
                            except Exception as error:
                                span.record_exception(error)
                                span.set_status(Status(StatusCode.ERROR, type(error).__name__))
                                span.set_attribute("app.result", "failed")
                                logger.error(
                                    "Falha em operacao de object storage.",
                                    extra={
                                        "event": "object_storage.operation_failed",
                                        "layer": "repository",
                                        "provider": "azure_blob",
                                        "operation": operation,
                                        "error_type": type(error).__name__,
                                        "correlation_id": correlation_id,
                                    },
                                )
                                raise

                    return cast(OperationFunc, wrapper)

                return decorator


            class AzureBlobStorageRepository:
                """Executa operacoes tecnicas de object storage no Azure Blob.

                Parameters
                ----------
                blob_service_client : Any
                    Client assincrono `BlobServiceClient` configurado pela camada de configs.
                container_name : str
                    Nome do container usado pela aplicacao.
                base_prefix : str | None
                    Prefixo base aplicado a todas as chaves.
                account_name : str | None
                    Nome da conta Azure usado para gerar SAS URL.
                account_key : str | None
                    Chave da conta Azure usada para gerar SAS URL.
                default_url_expires_seconds : int
                    Duracao padrao de URLs assinadas.
                max_url_expires_seconds : int
                    Duracao maxima permitida para URLs assinadas.
                """

                def __init__(
                    self,
                    blob_service_client: Any,
                    *,
                    container_name: str,
                    base_prefix: str | None = None,
                    account_name: str | None = None,
                    account_key: str | None = None,
                    default_url_expires_seconds: int = 3_600,
                    max_url_expires_seconds: int = 86_400,
                ) -> None:
                    self._client = blob_service_client
                    self._container_name = container_name
                    self._base_prefix = base_prefix
                    self._account_name = account_name
                    self._account_key = account_key
                    self._default_url_expires_seconds = default_url_expires_seconds
                    self._max_url_expires_seconds = max_url_expires_seconds

                @_traced_operation("upload_object")
                async def upload_object(
                    self,
                    key: str,
                    content: bytes,
                    *,
                    content_type: str | None = None,
                    metadata: Mapping[str, str] | None = None,
                    overwrite: bool = True,
                ) -> ObjectStorageMetadata:
                    """Envia um objeto para o Azure Blob."""

                    object_key = resolve_object_key(key=key, base_prefix=self._base_prefix)
                    blob_client = self._client.get_blob_client(
                        container=self._container_name,
                        blob=object_key,
                    )
                    content_settings = (
                        ContentSettings(content_type=content_type) if content_type else None
                    )

                    try:
                        await blob_client.upload_blob(
                            data=content,
                            overwrite=overwrite,
                            content_settings=content_settings,
                            metadata=dict(metadata or {}),
                        )
                        return await self.get_object_metadata(key=key)
                    except ResourceExistsError as exc:
                        raise ObjectStorageConflictError(
                            "Objeto ja existe no Azure Blob.",
                        ) from exc
                    except ClientAuthenticationError as exc:
                        raise ObjectStoragePermissionError(
                            "Permissao negada pelo Azure Blob.",
                        ) from exc
                    except (ServiceRequestError, ServiceResponseError) as exc:
                        raise ObjectStorageTransientError(
                            "Falha transiente ao enviar objeto para Azure Blob.",
                        ) from exc
                    except AzureError as exc:
                        raise ObjectStorageTransientError(
                            "Falha tecnica ao enviar objeto para Azure Blob.",
                        ) from exc

                @_traced_operation("download_object")
                async def download_object(self, key: str) -> bytes:
                    """Baixa o conteudo bruto de um objeto no Azure Blob."""

                    object_key = resolve_object_key(key=key, base_prefix=self._base_prefix)
                    blob_client = self._client.get_blob_client(
                        container=self._container_name,
                        blob=object_key,
                    )

                    try:
                        stream = await blob_client.download_blob()
                        return await stream.readall()
                    except ResourceNotFoundError as exc:
                        raise ObjectStorageNotFoundError(
                            "Objeto nao encontrado no Azure Blob.",
                        ) from exc
                    except ClientAuthenticationError as exc:
                        raise ObjectStoragePermissionError(
                            "Permissao negada pelo Azure Blob.",
                        ) from exc
                    except (ServiceRequestError, ServiceResponseError) as exc:
                        raise ObjectStorageTransientError(
                            "Falha transiente ao baixar objeto do Azure Blob.",
                        ) from exc
                    except AzureError as exc:
                        raise ObjectStorageTransientError(
                            "Falha tecnica ao baixar objeto do Azure Blob.",
                        ) from exc

                @_traced_operation("object_exists")
                async def object_exists(self, key: str) -> bool:
                    """Indica se um objeto existe no Azure Blob."""

                    object_key = resolve_object_key(key=key, base_prefix=self._base_prefix)
                    blob_client = self._client.get_blob_client(
                        container=self._container_name,
                        blob=object_key,
                    )

                    try:
                        return await blob_client.exists()
                    except ClientAuthenticationError as exc:
                        raise ObjectStoragePermissionError(
                            "Permissao negada pelo Azure Blob.",
                        ) from exc
                    except AzureError as exc:
                        raise ObjectStorageTransientError(
                            "Falha tecnica ao verificar objeto no Azure Blob.",
                        ) from exc

                @_traced_operation("get_object_metadata")
                async def get_object_metadata(self, key: str) -> ObjectStorageMetadata:
                    """Busca metadados tecnicos de um objeto no Azure Blob."""

                    object_key = resolve_object_key(key=key, base_prefix=self._base_prefix)
                    blob_client = self._client.get_blob_client(
                        container=self._container_name,
                        blob=object_key,
                    )

                    try:
                        properties = await blob_client.get_blob_properties()
                    except ResourceNotFoundError as exc:
                        raise ObjectStorageNotFoundError(
                            "Objeto nao encontrado no Azure Blob.",
                        ) from exc
                    except ClientAuthenticationError as exc:
                        raise ObjectStoragePermissionError(
                            "Permissao negada pelo Azure Blob.",
                        ) from exc
                    except AzureError as exc:
                        raise ObjectStorageTransientError(
                            "Falha tecnica ao buscar metadados no Azure Blob.",
                        ) from exc

                    content_settings = getattr(properties, "content_settings", None)
                    return ObjectStorageMetadata(
                        key=key,
                        size=int(getattr(properties, "size", 0) or 0),
                        content_type=getattr(content_settings, "content_type", None),
                        etag=getattr(properties, "etag", None),
                        last_modified=getattr(properties, "last_modified", None),
                        metadata=dict(getattr(properties, "metadata", {}) or {}),
                    )

                @_traced_operation("list_objects")
                async def list_objects(
                    self,
                    prefix: str = "",
                    *,
                    limit: int | None = None,
                ) -> list[ObjectStorageItem]:
                    """Lista objetos por prefixo tecnico no Azure Blob."""

                    resolved_prefix = resolve_folder_prefix(
                        prefix=prefix,
                        base_prefix=self._base_prefix,
                    )
                    container_client = self._client.get_container_client(self._container_name)
                    items: list[ObjectStorageItem] = []

                    try:
                        async for blob in container_client.list_blobs(
                            name_starts_with=resolved_prefix,
                        ):
                            items.append(
                                ObjectStorageItem(
                                    key=remove_base_prefix(
                                        key=str(blob.name),
                                        base_prefix=self._base_prefix,
                                    ),
                                    size=int(getattr(blob, "size", 0) or 0),
                                    etag=getattr(blob, "etag", None),
                                    last_modified=getattr(blob, "last_modified", None),
                                ),
                            )
                            if limit is not None and len(items) >= limit:
                                break
                    except ClientAuthenticationError as exc:
                        raise ObjectStoragePermissionError(
                            "Permissao negada pelo Azure Blob.",
                        ) from exc
                    except AzureError as exc:
                        raise ObjectStorageTransientError(
                            "Falha tecnica ao listar objetos no Azure Blob.",
                        ) from exc

                    return items

                @_traced_operation("delete_object")
                async def delete_object(self, key: str) -> None:
                    """Remove um objeto do Azure Blob."""

                    object_key = resolve_object_key(key=key, base_prefix=self._base_prefix)
                    blob_client = self._client.get_blob_client(
                        container=self._container_name,
                        blob=object_key,
                    )

                    try:
                        await blob_client.delete_blob()
                    except ResourceNotFoundError:
                        return
                    except ClientAuthenticationError as exc:
                        raise ObjectStoragePermissionError(
                            "Permissao negada pelo Azure Blob.",
                        ) from exc
                    except AzureError as exc:
                        raise ObjectStorageTransientError(
                            "Falha tecnica ao remover objeto do Azure Blob.",
                        ) from exc

                @_traced_operation("create_folder")
                async def create_folder(self, prefix: str) -> None:
                    """Cria uma pasta virtual no Azure Blob."""

                    folder_key = prefix.strip("/")
                    if not folder_key:
                        raise ValueError("O prefixo da pasta nao pode ser vazio.")

                    await self.upload_object(key=f"{folder_key}/", content=b"", overwrite=True)

                @_traced_operation("delete_folder")
                async def delete_folder(self, prefix: str) -> int:
                    """Remove objetos abaixo de uma pasta virtual no Azure Blob."""

                    objects = await self.list_objects(prefix=prefix)
                    for item in objects:
                        await self.delete_object(key=item.key)

                    return len(objects)

                @_traced_operation("create_access_url")
                async def create_access_url(
                    self,
                    key: str,
                    *,
                    permission: ObjectStorageAccessPermission = "read",
                    expires_in_seconds: int | None = None,
                    content_type: str | None = None,
                ) -> str:
                    """Cria uma SAS URL temporaria para um blob."""

                    del content_type

                    if not self._account_key:
                        raise ObjectStorageConfigurationError(
                            "Configure OBJECT_STORAGE__AZURE_ACCOUNT_KEY para gerar SAS URL.",
                        )

                    object_key = resolve_object_key(key=key, base_prefix=self._base_prefix)
                    blob_client = self._client.get_blob_client(
                        container=self._container_name,
                        blob=object_key,
                    )
                    account_name = self._account_name or getattr(blob_client, "account_name", None)
                    if not account_name:
                        raise ObjectStorageConfigurationError(
                            "Configure OBJECT_STORAGE__AZURE_ACCOUNT_NAME para gerar SAS URL.",
                        )

                    ttl = self._resolve_url_ttl(expires_in_seconds=expires_in_seconds)
                    starts_at = datetime.now(UTC)
                    expires_at = starts_at + timedelta(seconds=ttl)
                    sas_token = generate_blob_sas(
                        account_name=account_name,
                        container_name=self._container_name,
                        blob_name=object_key,
                        account_key=self._account_key,
                        permission=BlobSasPermissions(
                            read=permission == "read",
                            write=permission == "write",
                            create=permission == "write",
                        ),
                        start=starts_at,
                        expiry=expires_at,
                    )
                    return f"{blob_client.url}?{sas_token}"

                def _resolve_url_ttl(self, expires_in_seconds: int | None) -> int:
                    """Resolve a duracao efetiva de uma URL assinada."""

                    requested_ttl = expires_in_seconds or self._default_url_expires_seconds
                    if requested_ttl <= 0:
                        raise ValueError("A expiracao da URL deve ser positiva.")

                    return min(requested_ttl, self._max_url_expires_seconds)
            ''',
        ),
        FileTemplate(
            "src/repository/object_storage/aws_s3.py",
            '''
            """Implementa object storage usando AWS S3."""

            from __future__ import annotations

            import logging
            from collections.abc import Awaitable, Callable, Mapping
            from functools import wraps
            from typing import Any, TypeVar, cast

            from botocore.exceptions import ClientError, EndpointConnectionError
            from opentelemetry import trace
            from opentelemetry.trace import Status, StatusCode

            from src.observability.correlation import get_current_correlation_id
            from src.repository.object_storage.exceptions import (
                ObjectStorageConflictError,
                ObjectStorageNotFoundError,
                ObjectStoragePermissionError,
                ObjectStorageTransientError,
            )
            from src.repository.object_storage.models import (
                ObjectStorageAccessPermission,
                ObjectStorageItem,
                ObjectStorageMetadata,
            )
            from src.repository.object_storage.paths import (
                remove_base_prefix,
                resolve_folder_prefix,
                resolve_object_key,
            )

            OperationFunc = TypeVar("OperationFunc", bound=Callable[..., Awaitable[Any]])
            logger = logging.getLogger("app.repository.object_storage.aws_s3")
            tracer = trace.get_tracer("app.repository.object_storage.aws_s3")


            def _traced_operation(operation: str) -> Callable[[OperationFunc], OperationFunc]:
                """Instrumenta uma operacao tecnica de object storage.

                Parameters
                ----------
                operation : str
                    Nome estavel da operacao executada pelo repository.

                Returns
                -------
                Callable[[OperationFunc], OperationFunc]
                    Decorator que adiciona span e log seguro de falha.
                """

                def decorator(func: OperationFunc) -> OperationFunc:
                    @wraps(func)
                    async def wrapper(*args: Any, **kwargs: Any) -> Any:
                        with tracer.start_as_current_span(
                            f"object_storage.repository.{operation}",
                        ) as span:
                            span.set_attribute("app.layer", "repository")
                            span.set_attribute("app.provider", "aws_s3")
                            span.set_attribute("app.operation", operation)
                            correlation_id = get_current_correlation_id()
                            if correlation_id is not None:
                                span.set_attribute("app.correlation_id", correlation_id)
                            try:
                                logger.info(
                                    "Operacao de object storage iniciada.",
                                    extra={
                                        "event": "object_storage.operation_started",
                                        "layer": "repository",
                                        "provider": "aws_s3",
                                        "operation": operation,
                                        "correlation_id": correlation_id,
                                    },
                                )
                                result = await func(*args, **kwargs)
                                span.set_attribute("app.result", "success")
                                logger.info(
                                    "Operacao de object storage concluida.",
                                    extra={
                                        "event": "object_storage.operation_succeeded",
                                        "layer": "repository",
                                        "provider": "aws_s3",
                                        "operation": operation,
                                        "correlation_id": correlation_id,
                                    },
                                )
                                return result
                            except Exception as error:
                                span.record_exception(error)
                                span.set_status(Status(StatusCode.ERROR, type(error).__name__))
                                span.set_attribute("app.result", "failed")
                                logger.error(
                                    "Falha em operacao de object storage.",
                                    extra={
                                        "event": "object_storage.operation_failed",
                                        "layer": "repository",
                                        "provider": "aws_s3",
                                        "operation": operation,
                                        "error_type": type(error).__name__,
                                        "correlation_id": correlation_id,
                                    },
                                )
                                raise

                    return cast(OperationFunc, wrapper)

                return decorator


            class AwsS3ObjectStorageRepository:
                """Executa operacoes tecnicas de object storage no AWS S3.

                Parameters
                ----------
                s3_client : Any
                    Client assincrono S3 configurado pela camada de configs.
                bucket_name : str
                    Nome do bucket usado pela aplicacao.
                base_prefix : str | None
                    Prefixo base aplicado a todas as chaves.
                default_url_expires_seconds : int
                    Duracao padrao de URLs assinadas.
                max_url_expires_seconds : int
                    Duracao maxima permitida para URLs assinadas.
                """

                def __init__(
                    self,
                    s3_client: Any,
                    *,
                    bucket_name: str,
                    base_prefix: str | None = None,
                    default_url_expires_seconds: int = 3_600,
                    max_url_expires_seconds: int = 86_400,
                ) -> None:
                    self._client = s3_client
                    self._bucket_name = bucket_name
                    self._base_prefix = base_prefix
                    self._default_url_expires_seconds = default_url_expires_seconds
                    self._max_url_expires_seconds = max_url_expires_seconds

                @_traced_operation("upload_object")
                async def upload_object(
                    self,
                    key: str,
                    content: bytes,
                    *,
                    content_type: str | None = None,
                    metadata: Mapping[str, str] | None = None,
                    overwrite: bool = True,
                ) -> ObjectStorageMetadata:
                    """Envia um objeto para o AWS S3."""

                    object_key = resolve_object_key(key=key, base_prefix=self._base_prefix)
                    if not overwrite and await self.object_exists(key=key):
                        raise ObjectStorageConflictError("Objeto ja existe no AWS S3.")

                    params: dict[str, Any] = {
                        "Bucket": self._bucket_name,
                        "Key": object_key,
                        "Body": content,
                        "Metadata": dict(metadata or {}),
                    }
                    if content_type:
                        params["ContentType"] = content_type

                    try:
                        await self._client.put_object(**params)
                        return await self.get_object_metadata(key=key)
                    except ClientError as exc:
                        self._raise_client_error(
                            exc=exc,
                            transient_message="Falha tecnica ao enviar objeto para AWS S3.",
                        )
                    except EndpointConnectionError as exc:
                        raise ObjectStorageTransientError(
                            "Falha de conexao ao enviar objeto para AWS S3.",
                        ) from exc

                @_traced_operation("download_object")
                async def download_object(self, key: str) -> bytes:
                    """Baixa o conteudo bruto de um objeto no AWS S3."""

                    object_key = resolve_object_key(key=key, base_prefix=self._base_prefix)

                    try:
                        response = await self._client.get_object(
                            Bucket=self._bucket_name,
                            Key=object_key,
                        )
                        async with response["Body"] as stream:
                            return await stream.read()
                    except ClientError as exc:
                        self._raise_client_error(
                            exc=exc,
                            not_found_message="Objeto nao encontrado no AWS S3.",
                            transient_message="Falha tecnica ao baixar objeto do AWS S3.",
                        )
                    except EndpointConnectionError as exc:
                        raise ObjectStorageTransientError(
                            "Falha de conexao ao baixar objeto do AWS S3.",
                        ) from exc

                @_traced_operation("object_exists")
                async def object_exists(self, key: str) -> bool:
                    """Indica se um objeto existe no AWS S3."""

                    try:
                        await self.get_object_metadata(key=key)
                    except ObjectStorageNotFoundError:
                        return False

                    return True

                @_traced_operation("get_object_metadata")
                async def get_object_metadata(self, key: str) -> ObjectStorageMetadata:
                    """Busca metadados tecnicos de um objeto no AWS S3."""

                    object_key = resolve_object_key(key=key, base_prefix=self._base_prefix)

                    try:
                        response = await self._client.head_object(
                            Bucket=self._bucket_name,
                            Key=object_key,
                        )
                    except ClientError as exc:
                        self._raise_client_error(
                            exc=exc,
                            not_found_message="Objeto nao encontrado no AWS S3.",
                            transient_message="Falha tecnica ao buscar metadados no AWS S3.",
                        )
                    except EndpointConnectionError as exc:
                        raise ObjectStorageTransientError(
                            "Falha de conexao ao buscar metadados no AWS S3.",
                        ) from exc

                    return ObjectStorageMetadata(
                        key=key,
                        size=int(response.get("ContentLength", 0) or 0),
                        content_type=response.get("ContentType"),
                        etag=response.get("ETag"),
                        last_modified=response.get("LastModified"),
                        metadata=dict(response.get("Metadata", {}) or {}),
                    )

                @_traced_operation("list_objects")
                async def list_objects(
                    self,
                    prefix: str = "",
                    *,
                    limit: int | None = None,
                ) -> list[ObjectStorageItem]:
                    """Lista objetos por prefixo tecnico no AWS S3."""

                    resolved_prefix = resolve_folder_prefix(
                        prefix=prefix,
                        base_prefix=self._base_prefix,
                    )
                    items: list[ObjectStorageItem] = []
                    continuation_token: str | None = None

                    try:
                        while True:
                            page_size = min(limit - len(items), 1000) if limit else 1000
                            params: dict[str, Any] = {
                                "Bucket": self._bucket_name,
                                "Prefix": resolved_prefix,
                                "MaxKeys": page_size,
                            }
                            if continuation_token:
                                params["ContinuationToken"] = continuation_token

                            response = await self._client.list_objects_v2(**params)
                            for item in response.get("Contents", []):
                                items.append(
                                    ObjectStorageItem(
                                        key=remove_base_prefix(
                                            key=str(item["Key"]),
                                            base_prefix=self._base_prefix,
                                        ),
                                        size=int(item.get("Size", 0) or 0),
                                        etag=item.get("ETag"),
                                        last_modified=item.get("LastModified"),
                                    ),
                                )

                            if limit is not None and len(items) >= limit:
                                return items
                            if not response.get("IsTruncated"):
                                return items

                            continuation_token = response.get("NextContinuationToken")
                    except ClientError as exc:
                        self._raise_client_error(
                            exc=exc,
                            transient_message="Falha tecnica ao listar objetos no AWS S3.",
                        )
                    except EndpointConnectionError as exc:
                        raise ObjectStorageTransientError(
                            "Falha de conexao ao listar objetos no AWS S3.",
                        ) from exc

                @_traced_operation("delete_object")
                async def delete_object(self, key: str) -> None:
                    """Remove um objeto do AWS S3."""

                    object_key = resolve_object_key(key=key, base_prefix=self._base_prefix)

                    try:
                        await self._client.delete_object(Bucket=self._bucket_name, Key=object_key)
                    except ClientError as exc:
                        self._raise_client_error(
                            exc=exc,
                            transient_message="Falha tecnica ao remover objeto do AWS S3.",
                        )
                    except EndpointConnectionError as exc:
                        raise ObjectStorageTransientError(
                            "Falha de conexao ao remover objeto do AWS S3.",
                        ) from exc

                @_traced_operation("create_folder")
                async def create_folder(self, prefix: str) -> None:
                    """Cria uma pasta virtual no AWS S3."""

                    folder_key = prefix.strip("/")
                    if not folder_key:
                        raise ValueError("O prefixo da pasta nao pode ser vazio.")

                    await self.upload_object(key=f"{folder_key}/", content=b"", overwrite=True)

                @_traced_operation("delete_folder")
                async def delete_folder(self, prefix: str) -> int:
                    """Remove objetos abaixo de uma pasta virtual no AWS S3."""

                    objects = await self.list_objects(prefix=prefix)
                    if not objects:
                        return 0

                    for start in range(0, len(objects), 1000):
                        chunk = objects[start : start + 1000]
                        await self._client.delete_objects(
                            Bucket=self._bucket_name,
                            Delete={
                                "Objects": [{"Key": item.key} for item in chunk],
                                "Quiet": True,
                            },
                        )

                    return len(objects)

                @_traced_operation("create_access_url")
                async def create_access_url(
                    self,
                    key: str,
                    *,
                    permission: ObjectStorageAccessPermission = "read",
                    expires_in_seconds: int | None = None,
                    content_type: str | None = None,
                ) -> str:
                    """Cria uma presigned URL temporaria para um objeto S3."""

                    object_key = resolve_object_key(key=key, base_prefix=self._base_prefix)
                    ttl = self._resolve_url_ttl(expires_in_seconds=expires_in_seconds)
                    client_method = "get_object" if permission == "read" else "put_object"
                    params: dict[str, Any] = {
                        "Bucket": self._bucket_name,
                        "Key": object_key,
                    }
                    if permission == "write" and content_type:
                        params["ContentType"] = content_type

                    return await self._client.generate_presigned_url(
                        ClientMethod=client_method,
                        Params=params,
                        ExpiresIn=ttl,
                        HttpMethod="GET" if permission == "read" else "PUT",
                    )

                def _resolve_url_ttl(self, expires_in_seconds: int | None) -> int:
                    """Resolve a duracao efetiva de uma URL assinada."""

                    requested_ttl = expires_in_seconds or self._default_url_expires_seconds
                    if requested_ttl <= 0:
                        raise ValueError("A expiracao da URL deve ser positiva.")

                    return min(requested_ttl, self._max_url_expires_seconds)

                def _raise_client_error(
                    self,
                    *,
                    exc: ClientError,
                    not_found_message: str = "Objeto nao encontrado no AWS S3.",
                    transient_message: str,
                ) -> None:
                    """Traduz erro do botocore para excecao tecnica conhecida."""

                    error_code = str(exc.response.get("Error", {}).get("Code", ""))
                    if error_code in {"404", "NoSuchKey", "NotFound"}:
                        raise ObjectStorageNotFoundError(not_found_message) from exc
                    if error_code in {"401", "403", "AccessDenied", "InvalidAccessKeyId"}:
                        raise ObjectStoragePermissionError(
                            "Permissao negada pelo AWS S3.",
                        ) from exc
                    if error_code in {"BucketAlreadyExists", "BucketAlreadyOwnedByYou"}:
                        raise ObjectStorageConflictError(
                            "Conflito tecnico no AWS S3.",
                        ) from exc

                    raise ObjectStorageTransientError(transient_message) from exc
            ''',
        ),
        FileTemplate(
            "src/repository/object_storage/factory.py",
            '''
            """Cria repositories de object storage a partir de settings e clients."""

            from __future__ import annotations

            from typing import Any

            from src.configs.settings import Settings
            from src.repository.object_storage.exceptions import (
                ObjectStorageConfigurationError,
            )
            from src.repository.object_storage.interface import ObjectStorageRepository


            def build_object_storage_repository(
                *,
                client: Any,
                settings: Settings,
            ) -> ObjectStorageRepository:
                """Cria repository de object storage para o provider configurado.

                Parameters
                ----------
                client : Any
                    Client assincrono criado pela camada de configs.
                settings : Settings
                    Configuracoes finais da aplicacao.

                Returns
                -------
                ObjectStorageRepository
                    Repository tecnico do provider configurado.
                """

                storage_settings = settings.object_storage
                if storage_settings.provider == "azure_blob":
                    if not storage_settings.container_name:
                        raise ObjectStorageConfigurationError(
                            "Configure OBJECT_STORAGE__CONTAINER_NAME para usar Azure Blob.",
                        )

                    from src.repository.object_storage.azure_blob import (
                        AzureBlobStorageRepository,
                    )

                    return AzureBlobStorageRepository(
                        client,
                        container_name=storage_settings.container_name,
                        base_prefix=storage_settings.base_prefix,
                        account_name=storage_settings.azure_account_name,
                        account_key=storage_settings.azure_account_key,
                        default_url_expires_seconds=storage_settings.url_expires_seconds,
                        max_url_expires_seconds=storage_settings.max_url_expires_seconds,
                    )

                if not storage_settings.bucket_name:
                    raise ObjectStorageConfigurationError(
                        "Configure OBJECT_STORAGE__BUCKET_NAME para usar AWS S3.",
                    )

                from src.repository.object_storage.aws_s3 import AwsS3ObjectStorageRepository

                return AwsS3ObjectStorageRepository(
                    client,
                    bucket_name=storage_settings.bucket_name,
                    base_prefix=storage_settings.base_prefix,
                    default_url_expires_seconds=storage_settings.url_expires_seconds,
                    max_url_expires_seconds=storage_settings.max_url_expires_seconds,
                )
            ''',
        ),
        FileTemplate(
            "src/routes/__init__.py",
            '"""Rotas HTTP da aplicacao."""\n',
        ),
        FileTemplate(
            "src/security/__init__.py",
            '"""Autenticacao, autorizacao e dependencies de seguranca."""\n',
        ),
        FileTemplate(
            "src/security/azure_ad.py",
            '''
            """Valida access tokens emitidos pelo Azure AD/Microsoft Entra ID."""

            from __future__ import annotations

            import json
            import logging
            import time
            from typing import Any

            import httpx
            import jwt
            from jwt import InvalidTokenError

            from src.configs.azure_ad import (
                resolve_azure_ad_issuer,
                resolve_azure_ad_metadata_url,
            )
            from src.configs.settings import Settings
            from src.services.auth.exceptions import AuthenticationFailedError

            logger = logging.getLogger("app.security.azure_ad")
            _openid_config: dict[str, Any] | None = None
            _openid_config_expires_at: float = 0.0
            _jwks: dict[str, Any] | None = None
            _jwks_expires_at: float = 0.0
            _CACHE_TTL_SECONDS = 3600


            async def _get_openid_config(
                *,
                client: httpx.AsyncClient,
                settings: Settings,
            ) -> dict[str, Any]:
                """Busca e cacheia metadados OIDC do tenant Azure AD."""

                global _openid_config, _openid_config_expires_at

                now = time.monotonic()
                if _openid_config is not None and now < _openid_config_expires_at:
                    return _openid_config

                response = await client.get(resolve_azure_ad_metadata_url(settings=settings))
                response.raise_for_status()
                _openid_config = response.json()
                _openid_config_expires_at = now + _CACHE_TTL_SECONDS
                return _openid_config


            async def _get_jwks(*, client: httpx.AsyncClient, settings: Settings) -> dict[str, Any]:
                """Busca e cacheia JWKS usado para validar assinatura dos tokens."""

                global _jwks, _jwks_expires_at

                now = time.monotonic()
                if _jwks is not None and now < _jwks_expires_at:
                    return _jwks

                if settings.auth.jwks_url:
                    jwks_url = settings.auth.jwks_url
                else:
                    openid_config = await _get_openid_config(client=client, settings=settings)
                    jwks_url = openid_config.get("jwks_uri")

                if not isinstance(jwks_url, str):
                    raise AuthenticationFailedError("JWKS URI ausente nos metadados Azure AD.")

                response = await client.get(jwks_url)
                response.raise_for_status()
                _jwks = response.json()
                _jwks_expires_at = now + _CACHE_TTL_SECONDS
                return _jwks


            def _select_jwk(token: str, jwks: dict[str, Any]) -> dict[str, Any]:
                """Seleciona a chave publica compatível com o `kid` do token."""

                try:
                    header = jwt.get_unverified_header(token)
                except InvalidTokenError as exc:
                    raise AuthenticationFailedError("Header JWT invalido.") from exc

                kid = header.get("kid")
                algorithm = header.get("alg")
                if algorithm not in jwks.get("allowed_algorithms", []):
                    # A checagem definitiva de algoritmo ocorre no jwt.decode.
                    pass

                for key in jwks.get("keys", []):
                    if key.get("kid") == kid:
                        return key

                raise AuthenticationFailedError("Chave publica do token nao encontrada.")


            async def decode_and_validate_access_token(
                *,
                token: str,
                client: httpx.AsyncClient,
                settings: Settings,
            ) -> dict[str, Any]:
                """Valida access token Azure AD e retorna claims confiaveis.

                Parameters
                ----------
                token : str
                    Bearer token recebido pela API.
                client : httpx.AsyncClient
                    Client HTTP usado para buscar metadata/JWKS.
                settings : Settings
                    Configuracoes finais da aplicacao.

                Returns
                -------
                dict[str, Any]
                    Claims validadas do token.

                Raises
                ------
                AuthenticationFailedError
                    Quando assinatura, issuer, audience, expiracao ou claims forem invalidas.
                """

                if not settings.auth.enabled:
                    raise AuthenticationFailedError("Autenticacao Azure AD esta desabilitada.")

                jwks = await _get_jwks(client=client, settings=settings)
                jwk = _select_jwk(
                    token=token,
                    jwks={**jwks, "allowed_algorithms": settings.auth.allowed_algorithms},
                )
                public_key = jwt.algorithms.RSAAlgorithm.from_jwk(json.dumps(jwk))

                try:
                    claims = jwt.decode(
                        token,
                        key=public_key,
                        algorithms=settings.auth.allowed_algorithms,
                        audience=settings.auth.audience,
                        issuer=resolve_azure_ad_issuer(settings=settings),
                        options={"require": ["exp", "nbf", "iss", "aud"]},
                    )
                except InvalidTokenError as exc:
                    logger.warning(
                        "Token Azure AD rejeitado.",
                        extra={
                            "event": "auth.token_rejected",
                            "layer": "security",
                            "error_type": type(exc).__name__,
                        },
                    )
                    raise AuthenticationFailedError("Token invalido.") from exc

                return claims
            ''',
        ),
        FileTemplate(
            "src/security/permissions.py",
            '''
            """Helpers puros para autorizacao por scopes, roles e grupos."""

            from collections.abc import Iterable

            from src.models.auth.user import UserContext
            from src.services.auth.exceptions import AuthorizationDeniedError


            def _as_required_set(values: Iterable[str] | None) -> frozenset[str]:
                """Normaliza colecoes opcionais de requisitos."""

                return frozenset(value for value in values or () if value)


            def _user_group_values(user: UserContext) -> frozenset[str]:
                """Retorna grupos comparaveis por ID ou display name."""

                return user.group_ids | user.group_names


            def _ensure_any(
                *, available: frozenset[str], required: frozenset[str], reason: str
            ) -> None:
                """Exige ao menos um valor requerido quando a colecao foi informada."""

                if required and available.isdisjoint(required):
                    raise AuthorizationDeniedError(reason)


            def _ensure_all(
                *, available: frozenset[str], required: frozenset[str], reason: str
            ) -> None:
                """Exige todos os valores requeridos quando a colecao foi informada."""

                if required and not required.issubset(available):
                    raise AuthorizationDeniedError(reason)


            def ensure_user_permissions(
                user: UserContext,
                *,
                any_scopes: Iterable[str] | None = None,
                all_scopes: Iterable[str] | None = None,
                any_roles: Iterable[str] | None = None,
                all_roles: Iterable[str] | None = None,
                required_roles: Iterable[str] | None = None,
                any_groups: Iterable[str] | None = None,
                all_groups: Iterable[str] | None = None,
                required_groups: Iterable[str] | None = None,
            ) -> None:
                """Valida autorizacao do usuario por OR/AND em scopes, roles e grupos."""

                groups = _user_group_values(user=user)
                _ensure_any(
                    available=user.scopes,
                    required=_as_required_set(any_scopes),
                    reason="Usuario sem nenhum dos scopes exigidos.",
                )
                _ensure_all(
                    available=user.scopes,
                    required=_as_required_set(all_scopes),
                    reason="Usuario sem todos os scopes exigidos.",
                )
                _ensure_any(
                    available=user.roles,
                    required=_as_required_set(any_roles),
                    reason="Usuario sem nenhuma das roles exigidas.",
                )
                _ensure_all(
                    available=user.roles,
                    required=_as_required_set(all_roles) | _as_required_set(required_roles),
                    reason="Usuario sem todas as roles exigidas.",
                )
                _ensure_any(
                    available=groups,
                    required=_as_required_set(any_groups),
                    reason="Usuario sem nenhum dos grupos exigidos.",
                )
                _ensure_all(
                    available=groups,
                    required=_as_required_set(all_groups) | _as_required_set(required_groups),
                    reason="Usuario sem todos os grupos exigidos.",
                )
            ''',
        ),
        FileTemplate(
            "src/security/dependencies.py",
            '''
            """Dependencies FastAPI para autenticacao e autorizacao."""

            from collections.abc import Callable, Iterable
            from typing import Annotated

            from fastapi import Depends, Request
            from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

            from src.configs.httpx_client import get_httpx_client
            from src.configs.settings import Settings, get_settings
            from src.models.auth.user import UserContext
            from src.repository.microsoft_graph.client import MicrosoftGraphRepository
            from src.security.azure_ad import decode_and_validate_access_token
            from src.security.permissions import ensure_user_permissions
            from src.services.auth.exceptions import (
                AuthenticationFailedError,
            )
            from src.services.auth.user_context_service import UserContextService
            from src.services.microsoft_graph.user_enrichment_service import (
                MicrosoftGraphUserEnrichmentService,
            )

            bearer_scheme = HTTPBearer(auto_error=False)


            async def get_current_user(
                request: Request,
                credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
                settings: Annotated[Settings, Depends(get_settings)],
            ) -> UserContext:
                """Autentica o bearer token e retorna o usuario atual.

                Parameters
                ----------
                request : Request
                    Requisicao HTTP usada para obter correlation id.
                credentials : HTTPAuthorizationCredentials | None
                    Credenciais Bearer extraidas do header Authorization.
                settings : Settings
                    Configuracoes finais da aplicacao.
                Returns
                -------
                UserContext
                    Usuario autenticado, possivelmente enriquecido via Graph.
                """

                if credentials is None or credentials.scheme.lower() != "bearer":
                    raise AuthenticationFailedError("Token ausente.")

                http_client = await get_httpx_client(settings=settings)
                claims = await decode_and_validate_access_token(
                    token=credentials.credentials,
                    client=http_client,
                    settings=settings,
                )
                correlation_id = getattr(request.state, "correlation_id", None)
                user = UserContextService().build_from_claims(
                    claims=claims,
                    settings=settings,
                    correlation_id=correlation_id,
                )
                graph_repository = MicrosoftGraphRepository(
                    client=http_client,
                    settings=settings,
                )
                return await MicrosoftGraphUserEnrichmentService(
                    repository=graph_repository,
                    settings=settings,
                ).enrich(user=user)


            def require_user(
                *,
                any_scopes: Iterable[str] | None = None,
                all_scopes: Iterable[str] | None = None,
                any_roles: Iterable[str] | None = None,
                all_roles: Iterable[str] | None = None,
                required_roles: Iterable[str] | None = None,
                any_groups: Iterable[str] | None = None,
                all_groups: Iterable[str] | None = None,
                required_groups: Iterable[str] | None = None,
            ) -> Callable[..., object]:
                """Cria dependency que autentica usuario e valida permissao declarativa."""

                async def dependency(
                    user: Annotated[UserContext, Depends(get_current_user)],
                ) -> UserContext:
                    ensure_user_permissions(
                        user,
                        any_scopes=any_scopes,
                        all_scopes=all_scopes,
                        any_roles=any_roles,
                        all_roles=all_roles,
                        required_roles=required_roles,
                        any_groups=any_groups,
                        all_groups=all_groups,
                        required_groups=required_groups,
                    )
                    return user

                return dependency


            def require_any_scope(*scopes: str) -> Callable[..., object]:
                """Exige ao menos um dos scopes informados."""

                return require_user(any_scopes=scopes)


            def require_all_scopes(*scopes: str) -> Callable[..., object]:
                """Exige todos os scopes informados."""

                return require_user(all_scopes=scopes)


            def require_any_role(*roles: str) -> Callable[..., object]:
                """Exige ao menos uma das roles informadas."""

                return require_user(any_roles=roles)


            def require_all_roles(*roles: str) -> Callable[..., object]:
                """Exige todas as roles informadas."""

                return require_user(all_roles=roles)


            def require_any_group(*groups: str) -> Callable[..., object]:
                """Exige ao menos um dos grupos informados por ID ou display name."""

                return require_user(any_groups=groups)


            def require_all_groups(*groups: str) -> Callable[..., object]:
                """Exige todos os grupos informados por ID ou display name."""

                return require_user(all_groups=groups)
            ''',
        ),
        FileTemplate(
            "src/routes/exception_handlers.py",
            '''
            """Converte excecoes conhecidas no contrato publico de erro da API."""

            from __future__ import annotations

            import logging

            from fastapi import FastAPI, HTTPException, Request, status
            from fastapi.exceptions import RequestValidationError
            from fastapi.responses import JSONResponse

            from src.models.errors.error_response import ErrorResponse, ErrorResponseItem
            from src.services.auth.exceptions import (
                AuthenticationFailedError,
                AuthorizationDeniedError,
            )

            logger = logging.getLogger("app.exception_handlers")


            def _error_response(
                *,
                status_code: int,
                title: str,
                message: str,
            ) -> JSONResponse:
                """Monta resposta HTTP no envelope padrao de erros.

                Parameters
                ----------
                status_code : int
                    Codigo HTTP retornado ao cliente.
                title : str
                    Identificador estavel do erro em `UPPER_SNAKE_CASE`.
                message : str
                    Mensagem segura exibida ao consumidor da API.

                Returns
                -------
                JSONResponse
                    Resposta serializada no contrato publico de erro.
                """

                payload = ErrorResponse(
                    errors=[
                        ErrorResponseItem(
                            code=status_code,
                            title=title,
                            message=message,
                        ),
                    ],
                )
                return JSONResponse(
                    status_code=status_code,
                    content=payload.model_dump(mode="json"),
                )


            def _request_correlation_id(request: Request) -> str | None:
                """Retorna correlation id da requisicao quando disponivel."""

                return getattr(request.state, "correlation_id", None)


            async def authentication_failed_handler(
                request: Request,
                exc: AuthenticationFailedError,
            ) -> JSONResponse:
                """Converte falha de autenticacao em resposta HTTP 401 segura."""

                logger.info(
                    "Requisicao recusada por autenticacao invalida.",
                    extra={
                        "event": "http.auth.unauthorized",
                        "layer": "handler",
                        "error_type": type(exc).__name__,
                        "correlation_id": _request_correlation_id(request),
                    },
                )
                response = _error_response(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    title="UNAUTHORIZED",
                    message="Credenciais invalidas ou ausentes.",
                )
                response.headers["WWW-Authenticate"] = "Bearer"
                return response


            async def authorization_denied_handler(
                request: Request,
                exc: AuthorizationDeniedError,
            ) -> JSONResponse:
                """Converte negacao de autorizacao em resposta HTTP 403 segura."""

                logger.info(
                    "Requisicao recusada por permissao insuficiente.",
                    extra={
                        "event": "http.auth.forbidden",
                        "layer": "handler",
                        "error_type": type(exc).__name__,
                        "correlation_id": _request_correlation_id(request),
                    },
                )
                return _error_response(
                    status_code=status.HTTP_403_FORBIDDEN,
                    title="FORBIDDEN",
                    message="Permissao insuficiente para a operacao solicitada.",
                )


            async def request_validation_error_handler(
                request: Request,
                exc: RequestValidationError,
            ) -> JSONResponse:
                """Converte erros de validacao do FastAPI no contrato publico."""

                logger.info(
                    "Requisicao recusada por dados invalidos.",
                    extra={
                        "event": "http.validation.failed",
                        "layer": "handler",
                        "error_count": len(exc.errors()),
                        "correlation_id": _request_correlation_id(request),
                    },
                )
                return _error_response(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    title="VALIDATION_ERROR",
                    message="A requisicao possui campos invalidos.",
                )


            async def http_exception_handler(
                request: Request,
                exc: HTTPException,
            ) -> JSONResponse:
                """Normaliza HTTPException residual para o envelope padrao."""

                title_by_status = {
                    status.HTTP_401_UNAUTHORIZED: "UNAUTHORIZED",
                    status.HTTP_403_FORBIDDEN: "FORBIDDEN",
                    status.HTTP_404_NOT_FOUND: "RESOURCE_NOT_FOUND",
                    status.HTTP_409_CONFLICT: "CONFLICT",
                    status.HTTP_422_UNPROCESSABLE_ENTITY: "VALIDATION_ERROR",
                }
                title = title_by_status.get(exc.status_code, "HTTP_ERROR")
                message = (
                    exc.detail
                    if isinstance(exc.detail, str) and exc.detail
                    else "Nao foi possivel concluir a operacao solicitada."
                )

                if exc.status_code >= status.HTTP_500_INTERNAL_SERVER_ERROR:
                    logger.error(
                        "Requisicao encerrada com HTTPException de servidor.",
                        extra={
                            "event": "http.exception.server",
                            "layer": "handler",
                            "status_code": exc.status_code,
                            "title": title,
                            "correlation_id": _request_correlation_id(request),
                        },
                    )
                else:
                    logger.info(
                        "Requisicao encerrada com HTTPException de cliente.",
                        extra={
                            "event": "http.exception.client",
                            "layer": "handler",
                            "status_code": exc.status_code,
                            "title": title,
                            "correlation_id": _request_correlation_id(request),
                        },
                    )
                return _error_response(
                    status_code=exc.status_code,
                    title=title,
                    message=message,
                )


            async def unhandled_exception_handler(
                request: Request,
                exc: Exception,
            ) -> JSONResponse:
                """Converte falhas inesperadas em resposta HTTP 500 segura."""

                logger.exception(
                    "Falha inesperada ao processar requisicao.",
                    extra={
                        "event": "http.internal_error",
                        "layer": "handler",
                        "error_type": type(exc).__name__,
                        "correlation_id": _request_correlation_id(request),
                    },
                )
                return _error_response(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    title="INTERNAL_ERROR",
                    message="Falha interna ao processar a requisicao.",
                )


            def register_exception_handlers(app: FastAPI) -> None:
                """Registra handlers globais que separam log de console e erro HTTP.

                Parameters
                ----------
                app : FastAPI
                    Aplicacao que recebera os handlers globais.
                """

                app.add_exception_handler(
                    AuthenticationFailedError,
                    authentication_failed_handler,
                )
                app.add_exception_handler(
                    AuthorizationDeniedError,
                    authorization_denied_handler,
                )
                app.add_exception_handler(
                    RequestValidationError,
                    request_validation_error_handler,
                )
                app.add_exception_handler(HTTPException, http_exception_handler)
                app.add_exception_handler(Exception, unhandled_exception_handler)
            ''',
        ),
        FileTemplate(
            "src/routes/health/__init__.py",
            '"""Router de health check."""\n',
        ),
        FileTemplate(
            "src/routes/health/health.py",
            '''
            """Expoe endpoint publico de health check."""

            import logging

            from fastapi import APIRouter, Request, status
            from opentelemetry import trace

            from src.models.health.response.health_response import HealthResponse

            router = APIRouter(tags=["health"])
            logger = logging.getLogger("app.routes.health")
            tracer = trace.get_tracer("app.routes.health")


            @router.get(
                "/health",
                response_model=HealthResponse,
                status_code=status.HTTP_200_OK,
                summary="Verifica a saude da aplicacao.",
                description="Retorna status operacional minimo para probes de infraestrutura.",
                responses={200: {"description": "Aplicacao saudavel."}},
            )
            async def get_health(request: Request) -> HealthResponse:
                """Retorna a disponibilidade publica minima da aplicacao.

                Este endpoint existe para probes de infraestrutura e diagnostico operacional
                basico. Ele nao executa regras de negocio nem valida dependencias externas
                profundas; a intencao e responder rapidamente se o processo HTTP esta ativo.
                Por ser um endpoint operacional isolado, ele nao usa envelope Open Finance.

                Parameters
                ----------
                request : Request
                    Requisicao HTTP usada para obter correlation id e contexto de tracing.

                Returns
                -------
                HealthResponse
                    Status operacional publico da aplicacao.
                """

                correlation_id = getattr(request.state, "correlation_id", None)
                with tracer.start_as_current_span("health.endpoint.get_health") as span:
                    span.set_attribute("app.layer", "endpoint")
                    span.set_attribute("app.operation", "get_health")
                    if correlation_id is not None:
                        span.set_attribute("app.correlation_id", correlation_id)

                    logger.info(
                        "Health check recebido.",
                        extra={
                            "event": "health.request_received",
                            "layer": "endpoint",
                            "correlation_id": correlation_id,
                        },
                    )
                    span.set_attribute("app.result", "ok")
                    logger.info(
                        "Health check respondido com sucesso.",
                        extra={
                            "event": "health.request_succeeded",
                            "layer": "endpoint",
                            "status": "ok",
                            "correlation_id": correlation_id,
                        },
                    )
                    return HealthResponse(status="ok")
            ''',
        ),
        FileTemplate(
            "src/services/__init__.py",
            '"""Services de dominio da aplicacao."""\n',
        ),
        FileTemplate(
            "src/services/auth/__init__.py",
            '"""Services de autenticacao e autorizacao."""\n',
        ),
        FileTemplate(
            "src/services/auth/exceptions.py",
            '''
            """Excecoes internas de autenticacao e autorizacao."""


            class AuthenticationFailedError(Exception):
                """Indica falha de autenticacao do usuario."""


            class AuthorizationDeniedError(Exception):
                """Indica que o usuario autenticado nao possui permissao suficiente."""
            ''',
        ),
        FileTemplate(
            "src/services/auth/user_context_service.py",
            '''
            """Monta UserContext a partir de claims validadas."""

            from typing import Any

            from src.configs.settings import Settings
            from src.models.auth.user import UserContext
            from src.services.auth.exceptions import AuthenticationFailedError


            def _split_scopes(value: object) -> frozenset[str]:
                """Converte claim `scp` em conjunto de scopes."""

                if not isinstance(value, str):
                    return frozenset()

                return frozenset(item for item in value.split(" ") if item)


            def _as_string_set(value: object) -> frozenset[str]:
                """Converte lista de claims em conjunto de strings."""

                if not isinstance(value, list):
                    return frozenset()

                return frozenset(item for item in value if isinstance(item, str))


            def _has_group_overage(claims: dict[str, Any]) -> bool:
                """Detecta sinalizacao de overage de grupos no token Azure AD."""

                claim_names = claims.get("_claim_names")
                return claims.get("hasgroups") is True or (
                    isinstance(claim_names, dict) and "groups" in claim_names
                )


            class UserContextService:
                """Monta o usuario autenticado a partir de claims confiaveis."""

                def build_from_claims(
                    self,
                    *,
                    claims: dict[str, Any],
                    settings: Settings,
                    correlation_id: str | None,
                ) -> UserContext:
                    """Cria UserContext base a partir das claims do token.

                    Parameters
                    ----------
                    claims : dict[str, Any]
                        Claims ja validadas quanto a assinatura, issuer, audience e expiracao.
                    settings : Settings
                        Configuracoes finais da aplicacao.
                    correlation_id : str | None
                        Correlation id da requisicao atual.

                    Returns
                    -------
                    UserContext
                        Contexto autenticado usado entre camadas.

                    Raises
                    ------
                    AuthenticationFailedError
                        Quando as claims obrigatorias de identidade estiverem ausentes.
                    """

                    oid = claims.get("oid")
                    tenant_id = claims.get("tid")
                    if not isinstance(oid, str) or not isinstance(tenant_id, str):
                        raise AuthenticationFailedError(
                            "Token sem claims obrigatorias `oid` e `tid`."
                        )

                    if settings.auth.tenant_id and tenant_id != settings.auth.tenant_id:
                        raise AuthenticationFailedError("Token emitido por tenant inesperado.")

                    token_groups = _as_string_set(claims.get("groups"))
                    return UserContext(
                        user_id=f"{tenant_id}:{oid}",
                        oid=oid,
                        tenant_id=tenant_id,
                        scopes=_split_scopes(claims.get("scp")),
                        roles=_as_string_set(claims.get("roles")),
                        group_ids=token_groups,
                        group_names=frozenset(),
                        groups_overage=_has_group_overage(claims=claims),
                        display_name=claims.get("name")
                        if isinstance(claims.get("name"), str)
                        else None,
                        mail=(
                            claims.get("preferred_username")
                            if isinstance(claims.get("preferred_username"), str)
                            else None
                        ),
                        enrichment_enabled=settings.auth.graph_enrichment_enabled,
                        correlation_id=correlation_id,
                    )
            ''',
        ),
        FileTemplate(
            "src/services/microsoft_graph/__init__.py",
            '"""Services para orquestracao de dados do Microsoft Graph."""\n',
        ),
        FileTemplate(
            "src/services/microsoft_graph/user_enrichment_service.py",
            '''
            """Enriquece UserContext com propriedades opcionais do Microsoft Graph."""

            import logging

            from opentelemetry import trace
            from opentelemetry.trace import Status, StatusCode

            from src.configs.settings import Settings
            from src.models.auth.user import UserContext, UserManager
            from src.repository.microsoft_graph.client import MicrosoftGraphRepository

            logger = logging.getLogger("app.services.microsoft_graph.user_enrichment")
            tracer = trace.get_tracer("app.services.microsoft_graph.user_enrichment")


            class MicrosoftGraphUserEnrichmentService:
                """Orquestra enriquecimento opcional do usuario autenticado."""

                def __init__(
                    self, repository: MicrosoftGraphRepository, settings: Settings
                ) -> None:
                    self._repository = repository
                    self._settings = settings

                async def enrich(self, user: UserContext) -> UserContext:
                    """Enriquece o contexto do usuario sem bloquear o fluxo em caso de falha.

                    Parameters
                    ----------
                    user : UserContext
                        Contexto autenticado base montado a partir do token.

                    Returns
                    -------
                    UserContext
                        Contexto original ou enriquecido com dados do Microsoft Graph.
                    """

                    if not self._settings.auth.graph_enrichment_enabled:
                        return user

                    with tracer.start_as_current_span(
                        "microsoft_graph.service.enrich_user"
                    ) as span:
                        span.set_attribute("app.layer", "service")
                        span.set_attribute("app.operation", "enrich_user")
                        span.set_attribute("app.tenant_id", user.tenant_id)
                        span.set_attribute("app.user_oid", user.oid)
                        if user.correlation_id is not None:
                            span.set_attribute("app.correlation_id", user.correlation_id)

                        try:
                            profile = await self._repository.get_user_profile(user_oid=user.oid)
                            manager = None
                            if self._settings.auth.graph_include_manager:
                                manager_entity = await self._repository.get_user_manager(
                                    user_oid=user.oid
                                )
                                if manager_entity is not None:
                                    manager = UserManager(
                                        id=manager_entity.id,
                                        display_name=manager_entity.display_name,
                                        mail=manager_entity.mail,
                                    )

                            group_ids = set(user.group_ids)
                            group_names = set(user.group_names)
                            if self._settings.auth.graph_include_groups:
                                for group in await self._repository.list_user_groups(
                                    user_oid=user.oid
                                ):
                                    group_ids.add(group.id)
                                    group_names.add(group.display_name)

                            photo_available = user.photo_available
                            if self._settings.auth.graph_include_photo:
                                photo_available = await self._repository.has_user_photo(
                                    user_oid=user.oid
                                )

                            span.set_attribute("app.result", "enriched")
                            return user.model_copy(
                                update={
                                    "display_name": profile.display_name or user.display_name,
                                    "mail": profile.mail or user.mail,
                                    "user_principal_name": profile.user_principal_name,
                                    "department": profile.department,
                                    "job_title": profile.job_title,
                                    "office_location": profile.office_location,
                                    "mobile_phone": profile.mobile_phone,
                                    "business_phones": profile.business_phones,
                                    "manager": manager,
                                    "photo_available": photo_available,
                                    "group_ids": frozenset(group_ids),
                                    "group_names": frozenset(group_names),
                                    "enrichment_enabled": True,
                                    "enrichment_succeeded": True,
                                    "enrichment_error_type": None,
                                }
                            )
                        # O enriquecimento opcional deve preservar a identidade já validada.
                        except Exception as error:  # noqa: BLE001
                            span.record_exception(error)
                            span.set_status(Status(StatusCode.ERROR, type(error).__name__))
                            span.set_attribute("app.result", "fallback")
                            logger.warning(
                                "Enriquecimento do usuario via Microsoft Graph falhou.",
                                extra={
                                    "event": "auth.user_enrichment_failed",
                                    "layer": "service",
                                    "provider": "microsoft_graph",
                                    "operation": "enrich_user",
                                    "tenant_id": user.tenant_id,
                                    "user_oid": user.oid,
                                    "error_type": type(error).__name__,
                                    "correlation_id": user.correlation_id,
                                },
                            )
                            return user.model_copy(
                                update={
                                    "enrichment_enabled": True,
                                    "enrichment_succeeded": False,
                                    "enrichment_error_type": type(error).__name__,
                                }
                            )
            ''',
        ),
        FileTemplate(
            "tests/integration/test_health.py",
            '''
            """Contratos locais, sem credenciais ou serviços remotos."""

            import pytest
            from fastapi.testclient import TestClient


            @pytest.mark.integration
            @pytest.mark.regression
            def test_health(monkeypatch):
                """Exercita startup, rota pública e shutdown."""
                for prefix in ("TELEMETRY", "MONGO", "SQL_DATABASE", "OBJECT_STORAGE", "AUTH"):
                    monkeypatch.setenv(f"{prefix}__ENABLED", "false")
                from src.main import app

                with TestClient(app) as client:
                    response = client.get("/api-internal/$api_version/health")
                    assert response.status_code == 200
                    assert response.json() == {"status": "ok"}
            ''',
        ),
        FileTemplate(
            "tests/unit/test_response_context.py",
            '''
            """Contexto de resposta sem servidor ou banco de dados."""

            import asyncio

            import pytest
            from fastapi import Request
            from pydantic import TypeAdapter


            @pytest.mark.unit
            def test_response_context():
                """Valida o tipo, a paginação e a serialização do contexto."""
                from src.models.utils.response_context import (
                    ResponseContext,
                    build_response_context,
                )

                request = Request(
                    {
                        "type": "http",
                        "path": "/items",
                        "headers": [(b"host", b"testserver")],
                        "query_string": b"",
                    }
                )
                context = asyncio.run(
                    build_response_context(request=request, total_records=5, page=1, page_size=2)
                )
                assert isinstance(context, ResponseContext)
                assert context.meta.total_pages == 3
                assert "page=2" in str(context.links.next)
                adapter = TypeAdapter(ResponseContext)
                assert adapter.validate_json(adapter.dump_json(context)) == context
            ''',
        ),
        FileTemplate(
            "scripts/load_health.py",
            '''
            """Ensaio curto contra o health local. Não segue redirecionamentos."""

            import json
            import math
            import time
            from concurrent.futures import ThreadPoolExecutor
            from http.client import HTTPConnection, HTTPException


            def probe(_):
                """Mede uma requisição local e valida o contrato HTTP."""
                client = HTTPConnection("127.0.0.1", 8000, timeout=2)
                start = time.perf_counter()
                try:
                    client.request("GET", "/api-internal/$api_version/health")
                    response = client.getresponse()
                    body = json.loads(response.read(4097))
                    ok = response.status == 200 and body == {"status": "ok"}
                except (HTTPException, OSError, ValueError):
                    ok = False
                finally:
                    client.close()
                return ok, (time.perf_counter() - start) * 1000


            def main():
                """Envia 20 requisições com até duas simultâneas."""
                with ThreadPoolExecutor(max_workers=2) as pool:
                    results = list(pool.map(probe, range(20)))
                failures = sum(not ok for ok, _ in results)
                times = sorted(ms for _, ms in results)
                p95 = times[math.ceil(0.95 * len(times)) - 1]
                print(f"total={len(times)} falhas={failures} p95_ms={p95:.2f}")
                return int(failures > 0)


            if __name__ == "__main__":
                raise SystemExit(main())
            ''',
        ),
        FileTemplate(
            "tests/conftest.py",
            '''
            """Ambiente hermético: nenhum teste depende de .env, rede ou serviço externo."""

            import os

            import pytest

            for name in ("TELEMETRY", "MONGO", "SQL_DATABASE", "OBJECT_STORAGE", "AUTH"):
                os.environ[f"{name}__ENABLED"] = "false"


            @pytest.fixture(autouse=True)
            def fresh_settings():
                """Impede que as settings em cache de um teste vazem para o próximo."""
                from src.configs.settings import get_settings

                get_settings.cache_clear()
                yield
                get_settings.cache_clear()
            ''',
        ),
        FileTemplate(
            "tests/integration/test_http_contract.py",
            '''
            """Envelope de erros, autorização e cabeçalhos observados por um cliente HTTP."""

            from typing import Annotated

            import pytest
            from fastapi import Depends, HTTPException
            from fastapi.testclient import TestClient

            from src.main import create_app
            from src.models.auth.user import UserContext
            from src.security.dependencies import get_current_user, require_any_role

            pytestmark = pytest.mark.integration

            AdminUser = Annotated[UserContext, Depends(require_any_role("admin"))]


            @pytest.fixture
            def app():
                """Aplicação real com rotas descartáveis que provocam cada falha."""
                application = create_app()

                @application.get("/probe/admin")
                async def admin(user: AdminUser) -> dict:
                    return {"user": user.user_id}

                @application.get("/probe/number/{value}")
                async def number(value: int) -> int:
                    return value

                @application.get("/probe/missing")
                async def missing() -> None:
                    raise HTTPException(404, "Pedido ausente.")

                @application.get("/probe/crash")
                async def crash() -> None:
                    raise RuntimeError("detalhe-interno")

                return application


            def client(app, roles=None):
                if roles is not None:
                    user = UserContext(user_id="t:o", oid="o", tenant_id="t", roles=roles)
                    app.dependency_overrides[get_current_user] = lambda: user
                return TestClient(app, raise_server_exceptions=False)


            @pytest.mark.parametrize(
                ("path", "roles", "status", "title"),
                [
                    ("/probe/admin", None, 401, "UNAUTHORIZED"),
                    ("/probe/admin", frozenset(), 403, "FORBIDDEN"),
                    ("/probe/number/x", None, 422, "VALIDATION_ERROR"),
                    ("/probe/missing", None, 404, "RESOURCE_NOT_FOUND"),
                    ("/probe/crash", None, 500, "INTERNAL_ERROR"),
                ],
            )
            def test_error_envelope(app, path, roles, status, title):
                response = client(app, roles).get(path)
                assert response.status_code == status
                [error] = response.json()["errors"]
                assert (error["code"], error["title"]) == (status, title)
                assert "detalhe-interno" not in response.text


            def test_authorized_user(app):
                response = client(app, frozenset({"admin"})).get("/probe/admin")
                assert response.json() == {"user": "t:o"}


            def test_correlation_and_version_headers(app):
                http = client(app)
                sent = http.get("/api-internal/$api_version/health", headers={"X-Correlation-Id": "abc"})
                assert sent.headers["X-Correlation-Id"] == "abc"
                assert sent.headers["X-API-Version"] == "$api_version"
                first, second = (http.get("/probe/missing") for _ in range(2))
                assert first.headers["X-Correlation-Id"] != second.headers["X-Correlation-Id"]


            @pytest.mark.parametrize(
                ("origin", "allowed"),
                [("https://app.test", True), ("https://atacante.test", False)],
            )
            def test_cors_preflight(monkeypatch, origin, allowed):
                monkeypatch.setenv("CORS__ENABLED", "true")
                monkeypatch.setenv("CORS__ALLOW_ORIGINS", "https://app.test")
                from src.configs.settings import get_settings

                get_settings.cache_clear()
                response = TestClient(create_app()).options(
                    "/api-internal/$api_version/health",
                    headers={"Origin": origin, "Access-Control-Request-Method": "GET"},
                )
                assert (response.headers.get("access-control-allow-origin") == origin) is allowed
            ''',
        ),
        FileTemplate(
            "tests/unit/test_access_token.py",
            '''
            """Validação do access token com chaves geradas no próprio teste."""

            import asyncio
            import json
            import time

            import httpx
            import jwt
            import pytest
            from cryptography.hazmat.primitives.asymmetric import rsa

            from src.configs.settings import Settings
            from src.security import azure_ad
            from src.services.auth.exceptions import AuthenticationFailedError
            from src.services.auth.user_context_service import UserContextService

            pytestmark = pytest.mark.unit

            ISSUER = "https://login.microsoftonline.com/tenant-1/v2.0"
            KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
            SETTINGS = Settings(
                auth={"enabled": True, "tenant_id": "tenant-1", "audience": "api://piloto"}
            )


            @pytest.fixture(autouse=True)
            def empty_key_cache(monkeypatch):
                monkeypatch.setattr(azure_ad, "_openid_config", None)
                monkeypatch.setattr(azure_ad, "_jwks", None)


            def provider(request):
                if request.url.path.endswith("openid-configuration"):
                    return httpx.Response(200, json={"jwks_uri": "https://keys.test/jwks"})
                jwk = json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(KEY.public_key()))
                return httpx.Response(200, json={"keys": [{**jwk, "kid": "k1"}]})


            def token(key=KEY, kid="k1", algorithm="RS256", **changes):
                now = int(time.time())
                claims = {
                    "iss": ISSUER,
                    "aud": "api://piloto",
                    "exp": now + 300,
                    "nbf": now - 10,
                    "oid": "user-1",
                    "tid": "tenant-1",
                    **changes,
                }
                return jwt.encode(claims, key, algorithm=algorithm, headers={"kid": kid})


            def validate(value, settings=SETTINGS):
                async def run():
                    transport = httpx.MockTransport(provider)
                    async with httpx.AsyncClient(transport=transport) as client:
                        return await azure_ad.decode_and_validate_access_token(
                            token=value, client=client, settings=settings
                        )

                return asyncio.run(run())


            def test_valid_token():
                assert validate(token())["oid"] == "user-1"


            @pytest.mark.parametrize(
                "changes",
                [
                    {"aud": "api://outra"},
                    {"iss": "https://atacante.test"},
                    {"exp": 1},
                    {"kid": "desconhecido"},
                    {"key": rsa.generate_private_key(public_exponent=65537, key_size=2048)},
                    {"key": "segredo-compartilhado-com-32-bytes!", "algorithm": "HS256"},
                ],
                ids=["audience", "issuer", "expirado", "kid", "assinatura", "algoritmo"],
            )
            def test_rejected_token(changes):
                with pytest.raises(AuthenticationFailedError):
                    validate(token(**changes))


            def test_malformed_token():
                with pytest.raises(AuthenticationFailedError):
                    validate("nao-e-um-jwt")


            def test_disabled_authentication_rejects_everything():
                with pytest.raises(AuthenticationFailedError):
                    validate(token(), settings=Settings())


            def test_user_from_claims():
                user = UserContextService().build_from_claims(
                    claims={
                        "oid": "user-1",
                        "tid": "tenant-1",
                        "scp": "a b",
                        "roles": ["admin"],
                        "hasgroups": True,
                    },
                    settings=SETTINGS,
                    correlation_id="c-1",
                )
                assert user.user_id == "tenant-1:user-1"
                assert user.scopes == {"a", "b"}
                assert user.roles == {"admin"}
                assert user.groups_overage is True


            @pytest.mark.parametrize(
                "claims", [{"oid": "user-1"}, {"oid": "user-1", "tid": "outro-tenant"}]
            )
            def test_user_without_expected_tenant(claims):
                with pytest.raises(AuthenticationFailedError):
                    UserContextService().build_from_claims(
                        claims=claims, settings=SETTINGS, correlation_id=None
                    )
            ''',
        ),
        FileTemplate(
            "tests/unit/test_log_redaction.py",
            '''
            """Campos sensíveis enviados em extra não chegam à saída de log."""

            import logging

            import pytest

            from src.observability.logging.logging import JsonLogFormatter, ReadableLogFormatter

            pytestmark = pytest.mark.unit


            @pytest.mark.parametrize("formatter", [JsonLogFormatter(), ReadableLogFormatter()])
            def test_sensitive_extra_fields_are_dropped(formatter):
                record = logging.makeLogRecord(
                    {
                        "msg": "Pedido criado.",
                        "event": "order.created",
                        "order_id": "o-1",
                        "Authorization": "vazou-1",
                        "password": "vazou-2",
                        "access_token": "vazou-3",
                        "client_secret": "vazou-4",
                        "graph_client_secret": "vazou-5",
                        "azure_account_key": "vazou-6",
                        "aws_access_key_id": "vazou-7",
                        "token_count": 42,
                    }
                )
                line = formatter.format(record)
                assert "o-1" in line and "order.created" in line
                assert "vazou" not in line
                assert "42" in line
            ''',
        ),
        FileTemplate(
            "tests/unit/test_object_storage_paths.py",
            '''
            """Prefixos de object storage."""

            import pytest

            from src.repository.object_storage.paths import (
                remove_base_prefix,
                resolve_folder_prefix,
                resolve_object_key,
            )

            pytestmark = pytest.mark.unit


            def test_prefixes():
                assert resolve_object_key("/a.txt", "/base/") == "base/a.txt"
                assert resolve_object_key("a.txt") == "a.txt"
                assert resolve_folder_prefix("docs", "base") == "base/docs/"
                assert resolve_folder_prefix("", None) == ""
                assert remove_base_prefix("base/a.txt", "base") == "a.txt"
                assert remove_base_prefix("outra/a.txt", "base") == "outra/a.txt"


            @pytest.mark.parametrize("key", ["", "/", "///"])
            def test_empty_key(key):
                with pytest.raises(ValueError):
                    resolve_object_key(key, "base")
            ''',
        ),
        FileTemplate(
            "tests/unit/test_permissions.py",
            '''
            """Regras de autorização por scope, role e grupo."""

            import pytest

            from src.models.auth.user import UserContext
            from src.security.permissions import ensure_user_permissions
            from src.services.auth.exceptions import AuthorizationDeniedError

            pytestmark = pytest.mark.unit

            USER = UserContext(
                user_id="t:o",
                oid="o",
                tenant_id="t",
                scopes=frozenset({"orders.read"}),
                roles=frozenset({"reader"}),
                group_ids=frozenset({"g-1"}),
                group_names=frozenset({"Financeiro"}),
            )


            @pytest.mark.parametrize(
                "requirement",
                [
                    {},
                    {"any_scopes": ["orders.read", "orders.write"]},
                    {"all_roles": ["reader"]},
                    {"any_groups": ["Financeiro"]},
                    {"all_groups": ["g-1", "Financeiro"]},
                ],
            )
            def test_allows(requirement):
                ensure_user_permissions(USER, **requirement)


            @pytest.mark.parametrize(
                "requirement",
                [
                    {"any_scopes": ["orders.write"]},
                    {"all_scopes": ["orders.read", "orders.write"]},
                    {"any_roles": ["admin"]},
                    {"required_roles": ["reader", "admin"]},
                    {"any_groups": ["g-2"]},
                    {"required_groups": ["g-2"]},
                ],
            )
            def test_denies(requirement):
                with pytest.raises(AuthorizationDeniedError):
                    ensure_user_permissions(USER, **requirement)
            ''',
        ),
        FileTemplate(
            "tests/unit/test_settings.py",
            '''
            """Configurações inseguras ou incompletas falham no carregamento."""

            import pytest
            from pydantic import ValidationError

            from src.configs.settings import load_settings

            pytestmark = pytest.mark.unit


            @pytest.mark.parametrize(
                "environment",
                [
                    {"CORS__ALLOW_ORIGINS": "*"},
                    {"AUTH__ENABLED": "true"},
                    {"AUTH__GRAPH_ENRICHMENT_ENABLED": "true"},
                ],
                ids=["cors-curinga-com-credenciais", "auth-sem-tenant", "graph-sem-credenciais"],
            )
            def test_invalid_configuration(monkeypatch, tmp_path, environment):
                for name, value in environment.items():
                    monkeypatch.setenv(name, value)
                with pytest.raises(ValidationError):
                    load_settings(env_path=tmp_path / "ausente.env")


            def test_environment_overrides_env_file(monkeypatch, tmp_path):
                env_file = tmp_path / ".env"
                env_file.write_text("APP__NAME=arquivo", encoding="utf-8")
                monkeypatch.delenv("APP__NAME", raising=False)
                assert load_settings(env_path=env_file).app.name == "arquivo"
                monkeypatch.setenv("APP__NAME", "ambiente")
                monkeypatch.setenv("CORS__ALLOW_ORIGINS", "https://a.test, https://b.test")
                settings = load_settings(env_path=env_file)
                assert settings.app.name == "ambiente"
                assert settings.cors.allow_origins == ["https://a.test", "https://b.test"]
            ''',
        ),
        FileTemplate(
            "tests/unit/test_settings_output.py",
            '''
            """A impressão das settings no terminal não expõe credenciais."""

            import pytest

            from src.configs.settings import Settings, print_settings_variables

            pytestmark = [pytest.mark.unit, pytest.mark.regression]


            def test_secrets_are_masked(capsys):
                settings = Settings(
                    auth={"graph_client_secret": "vazou-1"},
                    mongo={"url": "mongodb://user:vazou-2@db.test:27017/app"},
                    sql_database={"url": "postgresql://user:vazou@3@db.test/app?password=vazou-4"},
                    object_storage={"azure_account_key": "vazou-5"},
                    telemetry={"otlp_headers": "Authorization=vazou-6"},
                )
                print_settings_variables(settings=settings, use_colors=False)
                output = capsys.readouterr().out
                assert "vazou" not in output
                assert "AUTH__GRAPH_CLIENT_SECRET=***" in output
                assert "mongodb://***@db.test:27017/app" in output
            ''',
        ),
        FileTemplate(
            "tests/__init__.py",
            '"""Suite de testes da aplicacao."""\n',
        ),
    ]


def checked_path(path: Path, *, directory: bool = False) -> Path:
    """Valida cada componente antes de criar diretórios ou seguir redirecionamentos."""
    path = path.absolute()
    current = Path(path.anchor)
    for name in path.parts[1:]:
        if name == "..":
            # Os ancestrais anteriores já foram verificados sem seguir links.
            current = current.parent
            continue
        key = name.rstrip(" .").casefold()
        if (
            not key
            or key in {".github", ".git", ".githooks"}
            or ":" in name
            or re.fullmatch(r"[^.]*~\d+(?:\..*)?", name)
        ):
            raise ValueError(f"recusa: caminho protegido ou ambíguo: {path}")
        if current.is_dir() and any(
            child.name != name and child.name.rstrip(" .").casefold() == key
            for child in current.iterdir()
        ):
            raise ValueError(f"recusa: colisão de nomes: {name}")
        current /= name
        try:
            info = current.lstat()
        except FileNotFoundError:
            continue
        if (
            stat.S_ISLNK(info.st_mode)
            or getattr(info, "st_file_attributes", 0)
            & stat.FILE_ATTRIBUTE_REPARSE_POINT
        ):
            raise ValueError(f"recusa: redirecionamento: {current}")
        if current != path or directory:
            if not stat.S_ISDIR(info.st_mode):
                raise ValueError(f"conflito: diretório esperado: {current}")
        elif not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError(f"recusa: arquivo especial ou compartilhado: {current}")
    return current


def write_files(
    config: BootstrapConfig,
    templates: list[FileTemplate],
) -> list[Path]:
    """Planeja o lote completo e publica cada arquivo sem expor conteúdo parcial."""
    root = checked_path(config.target_path, directory=True)
    pending = {}
    seen = set()
    for template in templates:
        name = template.relative_path
        relative = Path(name)
        if (
            relative.anchor
            or ".." in relative.parts
            or relative.as_posix().casefold() in seen
        ):
            raise ValueError(f"recusa: destino duplicado ou inválido: {name}")
        seen.add(relative.as_posix().casefold())
        destination = checked_path(root / relative)
        exists = destination.exists()
        if exists and not config.force:
            print(f"skip   {name}")
            continue
        action = "replace" if exists else "write"
        print(f"{'would ' if config.dry_run else ''}{action}  {name}")
        pending[destination] = (template.render(config), exists)

    if config.dry_run:
        return list(pending)
    for destination, (content, replace) in pending.items():
        checked_path(destination)
        destination.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as file:
            temporary = Path(file.name)
        try:
            temporary.write_text(content, encoding="utf-8")
            if replace:
                os.replace(temporary, destination)
            else:
                os.link(temporary, destination)
        finally:
            temporary.unlink(missing_ok=True)
    return list(pending)


def parse_args() -> argparse.Namespace:
    """Interpreta argumentos de linha de comando do bootstrap."""

    parser = argparse.ArgumentParser(
        description="Gera a estrutura inicial de uma aplicacao FastAPI.",
    )
    parser.add_argument(
        "--name",
        default=None,
        help="Nome publico da aplicacao. Padrao: nome do diretorio alvo.",
    )
    parser.add_argument(
        "--domain",
        default=None,
        help="Dominio funcional principal da aplicacao. Padrao: nome do projeto.",
    )
    parser.add_argument(
        "--api-version",
        default="v1",
        help="Versao inicial da API no formato v1, v2 ou numero inteiro.",
    )
    parser.add_argument(
        "--target",
        default=".",
        help="Diretorio onde a estrutura sera criada.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Sobrescreve arquivos existentes.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Mostra arquivos que seriam criados sem escrever no disco.",
    )
    return parser.parse_args()


def main() -> None:
    """Executa o bootstrap a partir dos argumentos de linha de comando."""

    args = parse_args()
    target_path = checked_path(Path(args.target), directory=True)
    project_name = _normalize_name(args.name or target_path.name)
    project_domain = _normalize_name(args.domain or project_name)
    api_version = _normalize_api_version(args.api_version)

    config = BootstrapConfig(
        target_path=target_path,
        project_name=project_name,
        project_domain=project_domain,
        api_version=api_version,
        force=args.force,
        dry_run=args.dry_run,
    )
    written_files = write_files(config, build_file_templates())

    action = "simulados" if config.dry_run else "criados"
    print(f"\n{len(written_files)} arquivos {action} em {config.target_path}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        raise SystemExit(f"recusa: {error}") from error
