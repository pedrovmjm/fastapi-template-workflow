# engineering-workflow

Plugin com 14 skills de engenharia para projetos Python com FastAPI.

## Uso

```
claude --plugin-dir ./plugin
```

No Claude Code, as skills aparecem como `engineering-workflow:<nome>` e são ativadas pela descrição ou
pelo nome. O pacote segue o formato [Agent Plugins](https://agent-plugins.org/), ainda **não testado**
em Codex, Copilot e Devin.

## Como o trabalho flui

```
pedido ─ workflow ─┬─ direto: corrigir, provar, revisar
                   ├─ especificado: spec → aprovação → implement → review → ship
                   └─ ambíguo: grill → spec → ...
```

- **grill:** levanta fatos, em paralelo quando há subagentes, e pergunta em rodadas com recomendação.
- **spec:** requisitos, tarefas e a prova de cada uma, antes do código.
- **implement:** implementador, revisor e testador por tarefa, trocando um arquivo de handoff.
- **review:** achado precisa de prova; nada é publicado sem pedido.
- **ship:** commit, push e PR com autorização separada.

## Skills de domínio

| Skill | Assunto |
|---|---|
| `fastapi` | camadas, rotas, contratos, erros, services, repositories, configuração, middlewares, docstrings |
| `database` | SQL, NoSQL, migrations |
| `integrations` | clients HTTP, retry, webhooks |
| `security` | autenticação, autorização, OWASP, segredos |
| `testing` | estratégia e escrita de testes |
| `observability` | logs e traces |
| `caching` | cache em memória |
| `llm-agents` | agentes dentro da aplicação |

Cada `SKILL.md` tem as regras e uma tabela "quando abrir cada referência". O detalhe fica em
`references/`.

## Hooks do assistente

`hooks/guard.py` recusa escrita em `.github`, `.git` e `.env`, recusa `--no-verify` e force push, pede
confirmação para commit, push e PR e roda o Ruff no Python editado.

- Só há configuração para Claude Code.
- Precisa de `python3` no PATH. Sem ele, os hooks **não agem** e nada é bloqueado.
- É proteção contra acidente, não barreira de segurança: um comando indireto passa.

## Hooks do Git

No repositório onde quiser usar, com Git Bash, Linux ou macOS:

```
bash <caminho-do-plugin>/git-hooks/install
git config workflow.check "python -m pytest -q"
git config --add workflow.protected .github
```

O instalador não sobrescreve hooks existentes nem age se `core.hooksPath` estiver configurado. Para
remover, apague os quatro arquivos copiados para `.git/hooks`.

## Créditos

As rodadas de perguntas da skill `grill` são adaptadas do [grilling](https://github.com/mattpocock/skills)
(MIT, © 2026 Matt Pocock).
