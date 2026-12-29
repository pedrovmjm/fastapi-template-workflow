# Entrevista em rodadas

O objetivo é chegar a um entendimento que os dois assinariam, gastando o mínimo de perguntas.

## Fato ou decisão

| É fato: o agente descobre | É decisão: o usuário responde |
|---|---|
| Como o código faz hoje | Como deve passar a fazer |
| Quem consome um contrato | Se o contrato pode quebrar |
| Quanto demora, quantas vezes falha | Quanto atraso ou erro o negócio aceita |
| O que o teste cobre | O que precisa ser garantido |
| Se já existe algo parecido | Se vale reaproveitar ou substituir |

Se a resposta está no repositório, no histórico ou numa medição, não pergunte.

## Árvore de decisões

Antes da primeira rodada, liste as decisões e de quais cada uma depende. Exemplo para
"quero reservar estoque":

```
D1 quando reservar (pedido ou pagamento)
├── D2 por quanto tempo a reserva vale        (só faz sentido se D1 = pedido)
│   └── D3 o que acontece quando expira
D4 o que fazer sem estoque (recusar ou enfileirar)
```

A primeira rodada leva D1 e D4. D2 e D3 esperam D1.

## Formato de uma pergunta

> **Q1. Quando o estoque é reservado?**
> Opções: no pedido ou no pagamento.
> Fato: hoje `orders/service.py:42` grava o pedido sem tocar no estoque, e não há expiração em lugar nenhum.
> Recomendo: no pagamento, porque evita criar um processo de expiração.
> Custo da recomendação: dois clientes podem pagar pelo último item.

Toda pergunta tem número, opções, o fato que a sustenta, a recomendação e o que se perde com ela.
Até cinco por rodada.

## Entre rodadas

1. Repita cada resposta em uma frase, com a consequência que ela traz.
2. Marque as decisões que a resposta abriu ou eliminou.
3. Se a resposta contradiz um fato ou outra resposta, mostre a contradição e pergunte de novo.
4. Resposta vaga ("tanto faz") vira proposta concreta a confirmar.

Silêncio não é aceite. Não adote a recomendação sem resposta.

## Encerramento

Encerre quando nenhuma decisão aberta mudar o desenho. Entregue o resumo e peça confirmação:

```markdown
## Entendimento
- Objetivo:
- Decisões: D1 ... (com o motivo)
- Fora de escopo:
- Aceite:
- Em aberto, sem efeito no desenho:
```

## Antes de passar para a especificação

- [ ] O problema e o resultado esperado cabem em duas frases.
- [ ] Cada requisito tem um critério de aceite que alguém consegue observar.
- [ ] Autorização está definida por ação, recurso e tenant, quando houver dado de usuário.
- [ ] Falhas têm comportamento decidido: o que o cliente recebe e o que fica registrado.
- [ ] Havendo cache, o atraso aceitável foi respondido pelo usuário.
- [ ] Nada de estrutura inventada: caminhos citados existem ou são decisão explícita.
