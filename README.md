# FastAPI Template Workflow

Este repositório tem duas partes independentes:

| Parte | O que é | Onde |
|---|---|---|
| Gerador | cria uma API FastAPI com testes | `bootstrap.py` |
| Plugin | skills de engenharia para assistentes de IA | [`plugin/`](plugin/README.md) |

O gerador não instala o plugin, e o plugin não depende do gerador.

## Criar uma API

Use Python 3.10 ou superior. Simule e depois gere:

```bash
python bootstrap.py --name pedidos --target ../pedidos --dry-run
python bootstrap.py --name pedidos --target ../pedidos
```

O gerador preserva arquivos existentes. Use `--force` para sobrescrever e `--help` para ver as opções.

## Rodar e testar a API criada

```bash
cd ../pedidos
python -m venv .venv
```

Ative com `.venv\Scripts\Activate.ps1` no PowerShell ou `source .venv/bin/activate` no Linux e macOS.

```bash
python -m pip install ".[dev]"
python -m pytest -q
python start.py
```

`GET /api-internal/v1/health` retorna `200` e `{"status":"ok"}`. Configure pelo `.env`, a partir do
`.env.example`.

A API já vem com autenticação Azure AD, permissões por scope, role e grupo, envelope de erros,
correlation id, versionamento por caminho, CORS, logs estruturados e telemetria. Os testes cobrem
token, permissões, erros, cabeçalhos, CORS, configuração e ocultação de segredos. Storage, Microsoft
Graph e telemetria ainda têm pouca cobertura.

## Usar o plugin

```bash
claude --plugin-dir ./plugin
```

Detalhes em [plugin/README.md](plugin/README.md).
