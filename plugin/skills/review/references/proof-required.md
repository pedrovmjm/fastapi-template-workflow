# Achado precisa de prova

Revisão sem prova vira opinião, e opinião em volume esconde o defeito real.

## Níveis

| Nível | O que tem | Como relatar |
|---|---|---|
| Provado | teste que falha, script que reproduz ou saída de comando | achado |
| Não provado | caminho lido no código e cenário concreto | achado marcado "não provado" |
| Suspeita | sensação, sem cenário | não relate; investigue ou descarte |

## Como provar

| Suspeita | Prova |
|---|---|
| Vazamento entre tenants | requisição autenticada no tenant A lendo recurso do B, esperando 404 |
| Token ou segredo no log | capturar o log da chamada e procurar o valor |
| Cache sem validade | alterar a fonte, avançar o relógio e ler de novo |
| Cobrança duplicada em retry | transporte falso que estoura timeout e conta as chamadas |
| Erro interno exposto | forçar a exceção e inspecionar o corpo da resposta |
| Regressão em outro consumidor | teste do segundo chamador, antes e depois |

Escreva a prova fora do código de produção e não a inclua no diff sem pedido.

## Formato do achado

```markdown
**[bloqueante | importante | menor] Título em uma frase**
- Local: `arquivo:linha`
- Cenário: quem faz o quê e o que acontece
- Prova: comando e saída, ou "não provado: <motivo>"
- Correção sugerida: a menor que resolve
```

## Severidade

- **Bloqueante:** acesso indevido, perda ou duplicação de dado, segredo exposto, contrato quebrado.
- **Importante:** falha em caminho plausível, sem teste para risco novo.
- **Menor:** clareza e manutenção. Estilo que o lint pega não entra.

## Antes de entregar

1. Junte achados com a mesma causa raiz.
2. Releia cada local citado.
3. Separe o que o diff introduziu do que já existia.
4. Se não achou nada, diga o que verificou e o que não conseguiu verificar.
