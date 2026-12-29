# Aprender com correções

Quando o usuário corrigir algo que vale para o futuro, escolha o destino mais forte possível:

1. **Controle:** lint, teste, script ou hook que impede o erro.
2. **Projeto:** `AGENTS.md`, `CLAUDE.md` ou `.specs/codebase/CONVENTIONS.md`, quando a regra é deste projeto.
3. **Plugin:** a referência da skill dona do assunto, quando vale para qualquer projeto.
4. **Só a tarefa:** quando é preferência pontual.

Não altere o plugin instalado sem o usuário pedir. Regra ambígua ou conflitante é pergunta.

## Fluxo de Decisão

1. **Extrair feedback**
   - Identifique frases do usuário que expressem correção, restrição, preferência ou padrão.
   - Reescreva cada item como uma regra objetiva e verificável.

2. **Classificar escopo**
   - `Global`: vale para qualquer tarefa do repositório.
   - `Skill-specific`: vale para uma skill ou família de skills.
   - `Reference-specific`: vale para uma fase, template, checklist ou documento auxiliar.
   - `Task-local`: vale apenas para a solicitação atual.

3. **Localizar destino**
   - Procure a regra onde o assunto mora, conforme [ownership](../SKILL.md).

4. **Escolher ação**
   - Complemente o arquivo existente em vez de criar outro.
   - Se conflitar com um padrão existente, apresente a decisão antes de editar.

5. **Aplicar e validar**
   - Faça a menor edição suficiente.
   - Remova redundâncias criadas pela edição.
   - Revise se a nova regra ficou acionável, sem depender da memória da conversa.

## Critérios de Reutilização

Uma regra deve virar padrão quando pelo menos um destes critérios for verdadeiro:

- corrige um erro que pode se repetir;
- define preferência explícita do usuário para trabalhos futuros;
- reduz ambiguidade em uma skill existente;
- altera a forma correta de gerar código, docs, specs, testes ou revisão;
- deve ser aplicada por outros agentes ou sessões.

Mantenha como decisão local quando:

- depende de um arquivo, bug ou feature específico;
- é uma exceção temporária;
- contradiz uma regra mais forte sem intenção clara de substituição;
- não tem formulação verificável.

## Checklist

- [ ] Feedback da conversa foi convertido em regra objetiva.
- [ ] A regra foi comparada com skills e referências existentes.
- [ ] O destino escolhido é o mais específico possível.
- [ ] Não há duplicação desnecessária entre skill, referência e documentação.
- [ ] A edição preserva idioma, tom e estrutura do arquivo.
- [ ] A resposta final informa quais arquivos foram atualizados e por quê.
