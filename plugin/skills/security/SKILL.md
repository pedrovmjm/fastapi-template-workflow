---
name: security
description: "Autenticação, autorização por ação, recurso e tenant, OWASP Web, API e LLM, segredos e abuso. Use em endpoint autenticado, dado sensível, upload, integração ou fluxo com LLM."
---
# Security

- Autorize ação, recurso e tenant, não só a identidade.
- Segredo não aparece em log, resposta, erro ou terminal.

## Quando abrir cada referência

Abra só o que a tarefa pede. Não carregue tudo.

| Quando | Leia |
|---|---|
| Começo de qualquer revisão de segurança. | [overview](references/overview.md) |
| Vai autenticar ou autorizar: ação, recurso, tenant e Azure AD. | [auth-fastapi](references/auth-fastapi.md) |
| Vai revisar uma rota ou integração contra riscos conhecidos. | [owasp-web-api](references/owasp-web-api.md) |
| O fluxo envolve modelo, prompt ou ferramenta de agente. | [owasp-llm-genai](references/owasp-llm-genai.md) |
| Há segredo, dado pessoal, custo ou possibilidade de abuso. | [data-protection-and-abuse](references/data-protection-and-abuse.md) |
