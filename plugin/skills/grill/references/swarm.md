# Investigação em paralelo (swarm)

Várias perguntas de fato independentes, um subagente para cada, ao mesmo tempo. Serve para chegar à
rodada de perguntas já com evidência. Subagentes do swarm **só leem**.

## Quando usar

Use quando há três ou mais perguntas de fato que não dependem uma da outra, ou quando a busca é
grande o bastante para encher o contexto principal. Para uma ou duas buscas pontuais, leia você mesmo:
o subagente começa do zero e custa mais.

## Detectar

Procure na sua lista de ferramentas uma de delegação: `Agent` (Claude Code), `spawn_agent` (Codex),
`agent` ou `runSubagent` (Copilot). Sem ela, ou se a primeira chamada falhar, faça as mesmas perguntas
em sequência e diga que foi sequencial.

## Dividir o problema

Para "adicione Redis para acelerar a listagem":

| Subagente | Pergunta |
|---|---|
| Medição | Onde está registrado que a listagem é lenta, e quanto demora? |
| Consulta | Que queries a listagem faz e há índice para elas? |
| Implantação | Quantos workers e instâncias rodam, e já existe cache ou Redis? |
| Consumidores | Quem lê essa listagem e tolera dado desatualizado? |

Cada pergunta tem uma resposta verificável. "Analise o módulo" não é pergunta.

## Instrução para cada subagente

O subagente não vê a conversa. Envie tudo:

```markdown
Pergunta: <uma só>
Contexto: <objetivo do usuário em duas frases; pastas relevantes>
Restrições: somente leitura; não altere arquivos, não instale nada, não acesse rede.
Responda com:
- Resposta, em até cinco linhas
- Evidência: arquivo:linha ou comando e saída
- Confiança: provado, inferido ou não encontrado
- O que procurou e não achou
```

## Juntar as respostas

1. Descarte afirmação sem evidência, ou marque como inferida.
2. Respostas que se contradizem: abra você o arquivo citado e decida. Não faça média.
3. "Não encontrei" é resultado. Pode virar pergunta ao usuário ou tarefa de medição.
4. Entregue um quadro curto antes da rodada de perguntas:

| Pergunta | Achado | Evidência | Efeito na decisão |
|---|---|---|---|
| A listagem é lenta? | Não há medição | nada em logs ou specs | medir antes de propor Redis |

## Limites

No máximo seis subagentes por vez. Não repita a busca que já delegou. O swarm não decide nada:
quem decide é o usuário, na [entrevista](interview.md).
